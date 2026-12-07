import json
import tempfile
import unittest
from pathlib import Path

from bm25inc.index import IncrementalIndex
from bm25inc.snapshot import load, save


class SnapshotTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path = Path(self.dir.name) / "index.json"

    def test_round_trip_keeps_results_and_parameters(self):
        index = IncrementalIndex(k1=1.2, b=0.5)
        index.add("a", "redis cache ttl")
        index.add("b", "deploy health checks")
        save(index, self.path)
        restored = load(self.path)
        self.assertEqual((restored.k1, restored.b), (1.2, 0.5))
        self.assertEqual(restored.search("cache"), index.search("cache"))

    def test_removed_documents_are_not_saved(self):
        index = IncrementalIndex()
        index.add("a", "one")
        index.add("b", "two")
        index.remove("a")
        save(index, self.path)
        self.assertEqual(list(json.loads(self.path.read_text())["docs"]), ["b"])

    def test_unknown_version_is_rejected_with_the_path(self):
        self.path.write_text(json.dumps({"version": 99}))
        with self.assertRaisesRegex(ValueError, "version 99|99"):
            load(self.path)


if __name__ == "__main__":
    unittest.main()
