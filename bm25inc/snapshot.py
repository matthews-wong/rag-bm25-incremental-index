"""Save and load an index as JSON, so it survives a restart."""

import json
from pathlib import Path

from .index import IncrementalIndex

FORMAT_VERSION = 1


def save(index: IncrementalIndex, path: Path) -> None:
    payload = {
        "version": FORMAT_VERSION,
        "k1": index.k1,
        "b": index.b,
        "docs": index.documents(),
    }
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def load(path: Path) -> IncrementalIndex:
    payload = json.loads(path.read_text(encoding="utf-8"))
    version = payload.get("version")
    if version != FORMAT_VERSION:
        raise ValueError(f"{path}: unsupported snapshot version {version!r}, expected {FORMAT_VERSION}")
    index = IncrementalIndex(payload["k1"], payload["b"])
    for doc_id, text in payload["docs"].items():
        index.add(doc_id, text)
    return index
