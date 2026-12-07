"""Churn check: apply a stream of updates and compare against a rebuild.

Runs on a synthetic corpus built from a fixed seed, so the numbers below are
about that fixture only.
"""

import random
import sys
import time

from bm25inc.index import IncrementalIndex
from bm25inc.reference import rebuild

SEED = 7
DOCS = 400
UPDATES = 400
QUERIES = 50
VOCAB = [f"w{i}" for i in range(300)]


def text(rng: random.Random) -> str:
    return " ".join(rng.choice(VOCAB) for _ in range(rng.randint(20, 60)))


def main() -> int:
    rng = random.Random(SEED)
    docs = {f"d{i}": text(rng) for i in range(DOCS)}
    index = IncrementalIndex()
    for doc_id, body in docs.items():
        index.add(doc_id, body)

    started = time.perf_counter()
    for _ in range(UPDATES):
        doc_id = f"d{rng.randrange(DOCS + 50)}"
        if doc_id in docs and rng.random() < 0.5:
            index.remove(doc_id)
            del docs[doc_id]
        else:
            docs[doc_id] = text(rng)
            index.add(doc_id, docs[doc_id])
    incremental_s = time.perf_counter() - started

    started = time.perf_counter()
    fresh = rebuild(docs)
    rebuild_s = time.perf_counter() - started

    mismatches = 0
    for _ in range(QUERIES):
        query = " ".join(rng.sample(VOCAB, 3))
        if index.search(query, 20) != fresh.search(query, 20):
            mismatches += 1
    print(f"fixture: {DOCS} docs, {UPDATES} updates, {QUERIES} queries, seed {SEED}")
    print(f"incremental: {UPDATES} updates in {incremental_s * 1000:.1f} ms")
    print(f"full rebuild: 1 rebuild of {len(docs)} docs in {rebuild_s * 1000:.1f} ms")
    print(f"{'ok  ' if mismatches == 0 else 'FAIL'} {mismatches} of {QUERIES} queries differ from a rebuild")
    return 1 if mismatches else 0


if __name__ == "__main__":
    sys.exit(main())
