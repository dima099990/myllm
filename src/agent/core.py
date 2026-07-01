import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path


class SmartNote:
    def __init__(self, content: str, category: str, importance: int = 1):
        self.content = content
        self.category = category
        self.importance = importance
        self.timestamp = datetime.now().isoformat()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "content": self.content,
            "category": self.category,
            "importance": self.importance,
            "timestamp": self.timestamp
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SmartNote":
        return cls(
            content=data["content"],
            category=data["category"],
            importance=data.get("importance", 1)
        )


class MemorySystem:
    def __init__(self, memory_dir: str = ".myllm/memory"):
        self.memory_dir = memory_dir
        os.makedirs(memory_dir, exist_ok=True)
        self.notes_file = os.path.join(memory_dir, "notes.json")
        self.context_file = os.path.join(memory_dir, "context.json")
        self.notes: List[SmartNote] = []
        self.context: Dict[str, Any] = {}
        self._load()

    def _load(self):
        if os.path.exists(self.notes_file):
            with open(self.notes_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.notes = [SmartNote.from_dict(n) for n in data]

        if os.path.exists(self.context_file):
            with open(self.context_file, "r", encoding="utf-8") as f:
                self.context = json.load(f)

    def _save(self):
        with open(self.notes_file, "w", encoding="utf-8") as f:
            json.dump([n.to_dict() for n in self.notes], f, ensure_ascii=False, indent=2)

        with open(self.context_file, "w", encoding="utf-8") as f:
            json.dump(self.context, f, ensure_ascii=False, indent=2)

    def add_note(self, content: str, category: str = "general", importance: int = 1):
        note = SmartNote(content, category, importance)
        self.notes.append(note)
        self._save()

    def get_notes(self, category: Optional[str] = None, min_importance: int = 1) -> List[SmartNote]:
        notes = [n for n in self.notes if n.importance >= min_importance]
        if category:
            notes = [n for n in notes if n.category == category]
        return sorted(notes, key=lambda x: (-x.importance, x.timestamp))

    def set_context(self, key: str, value: Any):
        self.context[key] = value
        self._save()

    def get_context(self, key: str, default: Any = None) -> Any:
        return self.context.get(key, default)

    def get_summary(self) -> str:
        summary_parts = []

        if self.context:
            summary_parts.append("Project context:")
            for key, value in self.context.items():
                summary_parts.append(f"  - {key}: {value}")

        important_notes = self.get_notes(min_importance=2)
        if important_notes:
            summary_parts.append("\nImportant notes:")
            for note in important_notes[:10]:
                summary_parts.append(f"  - [{note.category}] {note.content}")

        return "\n".join(summary_parts) if summary_parts else "No context available."


class ContextWindow:
    def __init__(self, max_tokens: int = 1000000):
        self.max_tokens = max_tokens
        self.windows: List[Dict[str, Any]] = []
        self.current_window: List[Dict[str, Any]] = []
        self.window_summaries: List[str] = []

    def add_message(self, role: str, content: str):
        self.current_window.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })

    def get_messages(self) -> List[Dict[str, Any]]:
        messages = []
        for summary in self.window_summaries:
            messages.append({"role": "system", "content": f"Previous context: {summary}"})
        messages.extend(self.current_window)
        return messages

    def estimate_tokens(self) -> int:
        total = 0
        for msg in self.current_window:
            total += len(msg["content"].split()) * 1.3
        for summary in self.window_summaries:
            total += len(summary.split()) * 1.3
        return int(total)

    def needs_reset(self) -> bool:
        return self.estimate_tokens() > self.max_tokens * 0.9

    def reset_with_summary(self) -> str:
        summary = self._create_summary()
        self.window_summaries.append(summary)
        self.windows.append(self.current_window)
        self.current_window = []
        return summary

    def _create_summary(self) -> str:
        if not self.current_window:
            return "No messages to summarize."

        summary_parts = []
        user_messages = [m for m in self.current_window if m["role"] == "user"]
        assistant_messages = [m for m in self.current_window if m["role"] == "assistant"]

        if user_messages:
            summary_parts.append(f"User requested: {user_messages[0]['content'][:200]}")

        if assistant_messages:
            actions = []
            for msg in assistant_messages:
                if "file" in msg["content"].lower():
                    actions.append("file operations")
                if "git" in msg["content"].lower():
                    actions.append("git operations")
                if "error" in msg["content"].lower():
                    actions.append("error handling")
            if actions:
                summary_parts.append(f"Actions taken: {', '.join(set(actions))}")

        return " | ".join(summary_parts) if summary_parts else "Conversation completed."


class Agent:
    def __init__(self, model_engine, tool_registry: "ToolRegistry", memory: MemorySystem):
        self.model = model_engine
        self.tools = tool_registry
        self.memory = memory
        self.context_window = ContextWindow()
        self.conversation_history: List[Dict[str, str]] = []
        self.pending_permission: Optional[str] = None

    def process_message(self, user_message: str) -> str:
        self.context_window.add_message("user", user_message)

        if self.context_window.needs_reset():
            summary = self.context_window.reset_with_summary()
            self.memory.add_note(summary, "session_summary", importance=2)

        prompt = self._build_prompt(user_message)
        response = self.model.generate(prompt)

        self.context_window.add_message("assistant", response)
        self.conversation_history.append({"role": "user", "content": user_message})
        self.conversation_history.append({"role": "assistant", "content": response})

        if self._needs_permission(response):
            return self._request_permission(response)

        tool_results = self._execute_tools(response)
        if tool_results:
            response += "\n\n" + self._format_tool_results(tool_results)

        self._extract_and_save_notes(response)

        return response

    def process_message_stream(self, user_message: str):
        self.context_window.add_message("user", user_message)

        if self.context_window.needs_reset():
            summary = self.context_window.reset_with_summary()
            self.memory.add_note(summary, "session_summary", importance=2)

        prompt = self._build_prompt(user_message)

        for chunk in self.model.generate_stream(prompt):
            yield chunk

        full_response = self.model.generate(prompt)
        self.context_window.add_message("assistant", full_response)

        tool_results = self._execute_tools(full_response)
        if tool_results:
            yield "\n\n" + self._format_tool_results(tool_results)

        self._extract_and_save_notes(full_response)

    def _build_prompt(self, user_message: str) -> str:
        system_prompt = self._get_system_prompt()
        context = self.memory.get_summary()

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "system", "content": f"Context:\n{context}"},
        ]

        messages.extend(self.context_window.get_messages()[-20:])

        prompt = ""
        for msg in messages:
            prompt += f"<|{msg['role']}|>\n{msg['content']}\n"

        return prompt

    def _get_system_prompt(self) -> str:
        tools_desc = "\n".join([
            f"- {t['name']}: {t['description']}"
            for t in self.tools.list_tools()
        ])

        return f"""You are a helpful AI assistant that can:
- Read, write, and edit files
- Execute git commands
- Search the web
- Run shell commands

Available tools:
{tools_desc}

When you need to use a tool, respond with:
<tool_call>
{"name": "tool_name", "arguments": {"key": "value"}}
</tool_call>

Always explain what you're doing step by step.
If you encounter an error, suggest 2-3 possible solutions."""

    def _needs_permission(self, response: str) -> bool:
        dangerous_patterns = ["rm -rf", "git push", "git force", "delete"]
        return any(pattern in response.lower() for pattern in dangerous_patterns)

    def _request_permission(self, response: str) -> str:
        return f"⚠️ Permission required for this action:\n\n{response}\n\nDo you want to proceed? (yes/no)"

    def _execute_tools(self, response: str) -> List[Dict[str, Any]]:
        results = []
        import re
        tool_calls = re.findall(r'<tool_call>(.*?)</tool_call>', response, re.DOTALL)

        for tool_call in tool_calls:
            try:
                call_data = json.loads(tool_call)
                tool_name = call_data.get("name")
                arguments = call_data.get("arguments", {})
                result = self.tools.execute(tool_name, **arguments)
                results.append({"tool": tool_name, "result": result})
            except json.JSONDecodeError:
                results.append({"tool": "parse_error", "result": {"error": "Invalid tool call format"}})

        return results

    def _format_tool_results(self, results: List[Dict[str, Any]]) -> str:
        formatted = ["Tool execution results:"]
        for result in results:
            tool_name = result["tool"]
            tool_result = result["result"]
            if tool_result.get("success"):
                output = tool_result.get("output", tool_result.get("content", "Done"))
                formatted.append(f"✓ {tool_name}: {output[:500]}")
            else:
                formatted.append(f"✗ {tool_name}: {tool_result.get('error', 'Unknown error')}")
        return "\n".join(formatted)

    def _extract_and_save_notes(self, response: str):
        import re
        note_patterns = [
            r"Note: (.+)",
            r"Important: (.+)",
            r"Remember: (.+)"
        ]
        for pattern in note_patterns:
            matches = re.findall(pattern, response, re.IGNORECASE)
            for match in matches:
                self.memory.add_note(match, "extracted", importance=2)
