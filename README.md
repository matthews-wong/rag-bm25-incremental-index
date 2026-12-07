# rag-bm25-incremental-index

A BM25 index you can update one document at a time. Adding, replacing or
removing a document adjusts the postings and corpus statistics in place, and
the scores stay identical to an index rebuilt from scratch. Stdlib Python, no
dependencies.

## Usage

```python
from pathlib import Path

from bm25inc.index import IncrementalIndex
from bm25inc.snapshot import load, save

index = IncrementalIndex()
index.add("runbook-1", "redis cache eviction policy and ttl")
index.add("runbook-2", "rolling deploy with health checks")
index.add("runbook-1", "redis cache eviction, updated")  # same id replaces
index.remove("runbook-2")

print(index.search("cache eviction", k=3))  # [(doc_id, score), ...]

save(index, Path("index.json"))
index = load(Path("index.json"))
```

## Design notes

- **Live statistics, scored at query time.** The index stores postings,
  document lengths and the total length. IDF and average length are derived
  per query, so an update never has to touch other documents.
- **Same scores as a rebuild.** IDF is `log(1 + (N - df + 0.5) / (df + 0.5))`.
  Query terms are scored in sorted order so float sums do not depend on the
  hash seed.
- **Removal is proportional to the document.** Each document remembers its
  terms; removing it edits only those postings.
- **Snapshots replay `add()`.** A snapshot holds the source text and the
  parameters, so there is one code path that builds state. It costs a
  re-tokenise on load.
- **Not thread-safe.** Wrap updates in a lock if several threads write.

## Validate

```
make validate
```

Runs the unit tests, including a seeded 300-step random add/replace/remove
test against a rebuild, and `scripts/check.py`. The script applies 400 updates
to a synthetic 400-document corpus (seed 7) and compares 50 queries with an
index rebuilt from the surviving documents. All 50 matched in the last run.
Timings it prints are for that fixture on one machine.
