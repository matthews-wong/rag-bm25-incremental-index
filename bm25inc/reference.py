"""Rebuild-from-scratch BM25, used to check the incremental index."""

from .index import DEFAULT_B, DEFAULT_K1, IncrementalIndex


def rebuild(docs: dict[str, str], k1: float = DEFAULT_K1, b: float = DEFAULT_B) -> IncrementalIndex:
    index = IncrementalIndex(k1, b)
    for doc_id in sorted(docs):
        index.add(doc_id, docs[doc_id])
    return index
