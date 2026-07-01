import json
import os
from typing import List, Dict, Optional
from collections import Counter, defaultdict


class BPETokenizer:
    def __init__(self):
        self.vocab: Dict[str, int] = {}
        self.inverse_vocab: Dict[int, str] = {}
        self.merges: List[tuple] = []

    def train(self, texts: List[str], vocab_size: int = 32000):
        word_freqs = Counter()
        for text in texts:
            words = text.split()
            for word in words:
                chars = list(word) + ["</w>"]
                word_freqs[tuple(chars)] += 1

        vocab = set()
        for word in word_freqs:
            for char in word:
                vocab.add(char)

        num_merges = vocab_size - len(vocab)
        for i in range(num_merges):
            pairs = self._get_pair_stats(word_freqs)
            if not pairs:
                break

            best_pair = max(pairs, key=pairs.get)
            self.merges.append(best_pair)

            word_freqs = self._merge_pair(best_pair, word_freqs)

            new_token = best_pair[0] + best_pair[1]
            vocab.add(new_token)

        self.vocab = {token: idx for idx, token in enumerate(sorted(vocab))}
        self.inverse_vocab = {idx: token for token, idx in self.vocab.items()}

    def _get_pair_stats(self, word_freqs: Counter) -> Dict[tuple, int]:
        pairs = Counter()
        for word, freq in word_freqs.items():
            for i in range(len(word) - 1):
                pairs[(word[i], word[i + 1])] += freq
        return pairs

    def _merge_pair(self, pair: tuple, word_freqs: Counter) -> Counter:
        new_word_freqs = Counter()
        bigram = pair[0] + pair[1]

        for word, freq in word_freqs.items():
            new_word = []
            i = 0
            while i < len(word):
                if i < len(word) - 1 and word[i] == pair[0] and word[i + 1] == pair[1]:
                    new_word.append(bigram)
                    i += 2
                else:
                    new_word.append(word[i])
                    i += 1
            new_word_freqs[tuple(new_word)] += freq

        return new_word_freqs

    def encode(self, text: str) -> List[int]:
        tokens = []
        words = text.split()

        for word in words:
            chars = list(word) + ["</w>"]

            while len(chars) > 1:
                pairs = [(chars[i], chars[i + 1]) for i in range(len(chars) - 1)]

                mergeable = [(i, pair) for i, pair in enumerate(pairs) if pair in self.merges]

                if not mergeable:
                    break

                merge_idx = min(mergeable, key=lambda x: self.merges.index(x[1]))
                i, pair = merge_idx

                new_token = pair[0] + pair[1]
                chars = chars[:i] + [new_token] + chars[i + 2:]

            for char in chars:
                if char in self.vocab:
                    tokens.append(self.vocab[char])

        return tokens

    def decode(self, token_ids: List[int]) -> str:
        tokens = [self.inverse_vocab.get(id, "") for id in token_ids]
        text = "".join(tokens)
        text = text.replace("</w>", " ").strip()
        return text

    def save(self, path: str):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        data = {
            "vocab": self.vocab,
            "merges": [list(m) for m in self.merges]
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load(self, path: str):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.vocab = data["vocab"]
        self.inverse_vocab = {int(idx): token for token, idx in self.vocab.items()}
        self.merges = [tuple(m) for m in data["merges"]]

    @property
    def vocab_size(self) -> int:
        return len(self.vocab)
