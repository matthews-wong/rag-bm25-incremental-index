"""BM25 index that is updated in place, one document at a time."""

import math
from collections import Counter

from .tokenize import tokenize

DEFAULT_K1 = 1.5
DEFAULT_B = 0.75


class IncrementalIndex:
    """Postings and corpus statistics kept current on every add and remove.

    Scores are computed from the live statistics at query time, so they match
    an index built from scratch over the same documents. IDF is the
    non-negative form log(1 + (N - df + 0.5) / (df + 0.5)).
    """

    def __init__(self, k1: float = DEFAULT_K1, b: float = DEFAULT_B) -> None:
        if k1 < 0 or not 0 <= b <= 1:
            raise ValueError(f"need k1 >= 0 and 0 <= b <= 1, got k1={k1}, b={b}")
        self.k1 = k1
        self.b = b
        self._postings: dict[str, dict[str, int]] = {}
        self._texts: dict[str, str] = {}
        self._terms: dict[str, list[str]] = {}
        self._lengths: dict[str, int] = {}
        self._total_length = 0

    def __len__(self) -> int:
        return len(self._lengths)

    def __contains__(self, doc_id: str) -> bool:
        return doc_id in self._lengths

    def add(self, doc_id: str, text: str) -> None:
        """Insert a document, replacing any earlier text under the same id."""
        if doc_id in self._lengths:
            self.remove(doc_id)
        tokens = tokenize(text)
        counts = Counter(tokens)
        for term, tf in counts.items():
            self._postings.setdefault(term, {})[doc_id] = tf
        self._terms[doc_id] = list(counts)
        self._texts[doc_id] = text
        self._lengths[doc_id] = len(tokens)
        self._total_length += len(tokens)

    def remove(self, doc_id: str) -> None:
        if doc_id not in self._lengths:
            raise KeyError(f"unknown document id {doc_id!r}")
        del self._texts[doc_id]
        for term in self._terms.pop(doc_id):
            del self._postings[term][doc_id]
            if not self._postings[term]:
                del self._postings[term]
        self._total_length -= self._lengths.pop(doc_id)

    def documents(self) -> dict[str, str]:
        return dict(self._texts)

    def search(self, query: str, k: int = 10) -> list[tuple[str, float]]:
        n = len(self._lengths)
        if n == 0 or k <= 0:
            return []
        avg_len = self._total_length / n
        scores: dict[str, float] = {}
        for term in sorted(set(tokenize(query))):
            docs = self._postings.get(term)
            if not docs:
                continue
            idf = math.log(1 + (n - len(docs) + 0.5) / (len(docs) + 0.5))
            for doc_id, tf in docs.items():
                norm = 1 - self.b + self.b * self._lengths[doc_id] / avg_len if avg_len else 1
                scores[doc_id] = scores.get(doc_id, 0.0) + idf * tf * (self.k1 + 1) / (
                    tf + self.k1 * norm
                )
        ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
        return ranked[:k]
