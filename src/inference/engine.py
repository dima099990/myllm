import torch
import torch.nn.functional as F
from typing import Optional, List, Generator
import time


class InferenceEngine:
    def __init__(self, model, tokenizer, device: str = "cuda" if torch.cuda.is_available() else "cpu"):
        self.model = model.to(device)
        self.model.eval()
        self.tokenizer = tokenizer
        self.device = device

    @torch.no_grad()
    def generate(
        self,
        prompt: str,
        max_new_tokens: int = 512,
        temperature: float = 0.8,
        top_k: int = 40,
        top_p: float = 0.9,
        stop_tokens: Optional[List[str]] = None
    ) -> str:
        tokens = self.tokenizer.encode(prompt)
        input_ids = torch.tensor([tokens], dtype=torch.long, device=self.device)

        for _ in range(max_new_tokens):
            logits, _ = self.model(input_ids)
            logits = logits[:, -1, :] / temperature

            if top_k is not None:
                v, _ = torch.topk(logits, min(top_k, logits.size(-1)))
                logits[logits < v[:, [-1]]] = float('-inf')

            if top_p < 1.0:
                sorted_logits, sorted_indices = torch.sort(logits, descending=True)
                cumulative_probs = torch.cumsum(F.softmax(sorted_logits, dim=-1), dim=-1)
                sorted_indices_to_remove = cumulative_probs > top_p
                sorted_indices_to_remove[..., 1:] = sorted_indices_to_remove[..., :-1].clone()
                sorted_indices_to_remove[..., 0] = 0
                indices_to_remove = sorted_indices[sorted_indices_to_remove]
                logits[indices_to_remove] = float('-inf')

            probs = F.softmax(logits, dim=-1)
            idx_next = torch.multinomial(probs, num_samples=1)

            if stop_tokens:
                decoded = self.tokenizer.decode(idx_next[0].tolist())
                if any(stop in decoded for stop in stop_tokens):
                    break

            input_ids = torch.cat([input_ids, idx_next], dim=1)

        output_tokens = input_ids[0].tolist()
        return self.tokenizer.decode(output_tokens)

    @torch.no_grad()
    def generate_stream(
        self,
        prompt: str,
        max_new_tokens: int = 512,
        temperature: float = 0.8,
        top_k: int = 40,
        top_p: float = 0.9,
        stop_tokens: Optional[List[str]] = None
    ) -> Generator[str, None, None]:
        tokens = self.tokenizer.encode(prompt)
        input_ids = torch.tensor([tokens], dtype=torch.long, device=self.device)

        generated_tokens = []
        for _ in range(max_new_tokens):
            logits, _ = self.model(input_ids)
            logits = logits[:, -1, :] / temperature

            if top_k is not None:
                v, _ = torch.topk(logits, min(top_k, logits.size(-1)))
                logits[logits < v[:, [-1]]] = float('-inf')

            if top_p < 1.0:
                sorted_logits, sorted_indices = torch.sort(logits, descending=True)
                cumulative_probs = torch.cumsum(F.softmax(sorted_logits, dim=-1), dim=-1)
                sorted_indices_to_remove = cumulative_probs > top_p
                sorted_indices_to_remove[..., 1:] = sorted_indices_to_remove[..., :-1].clone()
                sorted_indices_to_remove[..., 0] = 0
                indices_to_remove = sorted_indices[sorted_indices_to_remove]
                logits[indices_to_remove] = float('-inf')

            probs = F.softmax(logits, dim=-1)
            idx_next = torch.multinomial(probs, num_samples=1)

            generated_tokens.append(idx_next[0].item())
            decoded = self.tokenizer.decode(generated_tokens)
            yield decoded

            if stop_tokens:
                current_text = self.tokenizer.decode(idx_next[0].tolist())
                if any(stop in current_text for stop in stop_tokens):
                    break

            input_ids = torch.cat([input_ids, idx_next], dim=1)

    def benchmark(self, prompt: str, max_new_tokens: int = 100, num_runs: int = 5) -> dict:
        times = []
        token_counts = []

        for _ in range(num_runs):
            start = time.time()
            tokens = self.tokenizer.encode(prompt)
            input_ids = torch.tensor([tokens], dtype=torch.long, device=self.device)

            generated = 0
            for _ in range(max_new_tokens):
                logits, _ = self.model(input_ids)
                logits = logits[:, -1, :] / 0.8
                probs = F.softmax(logits, dim=-1)
                idx_next = torch.multinomial(probs, num_samples=1)
                input_ids = torch.cat([input_ids, idx_next], dim=1)
                generated += 1

            elapsed = time.time() - start
            times.append(elapsed)
            token_counts.append(generated)

        avg_time = sum(times) / len(times)
        avg_tokens = sum(token_counts) / len(token_counts)

        return {
            "avg_time": avg_time,
            "avg_tokens_per_second": avg_tokens / avg_time,
            "avg_tokens_generated": avg_tokens
        }
