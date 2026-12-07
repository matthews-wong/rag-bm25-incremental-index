import unittest

from bm25inc.index import IncrementalIndex


def build() -> IncrementalIndex:
    index = IncrementalIndex()
    index.add("cache", "redis cache eviction policy and ttl")
    index.add("deploy", "rolling deploy with health checks")
    index.add("alerts", "alert on error budget burn rate")
    return index


class IndexTest(unittest.TestCase):
    def test_best_match_ranks_first(self):
        self.assertEqual(build().search("cache eviction")[0][0], "cache")

    def test_unmatched_query_returns_nothing(self):
        self.assertEqual(build().search("kubernetes"), [])

    def test_empty_index_and_non_positive_k(self):
        self.assertEqual(IncrementalIndex().search("anything"), [])
        self.assertEqual(build().search("cache", k=0), [])

    def test_removed_document_is_no_longer_returned(self):
        index = build()
        index.remove("cache")
        self.assertNotIn("cache", index)
        self.assertEqual(index.search("redis cache"), [])

    def test_remove_unknown_id_names_the_id(self):
        with self.assertRaisesRegex(KeyError, "ghost"):
            build().remove("ghost")

    def test_add_with_existing_id_replaces_the_text(self):
        index = build()
        index.add("cache", "memcached slab allocator")
        self.assertEqual(len(index), 3)
        self.assertEqual(index.search("redis"), [])
        self.assertEqual(index.search("memcached")[0][0], "cache")

    def test_ties_break_by_document_id(self):
        index = IncrementalIndex()
        index.add("b", "same words")
        index.add("a", "same words")
        self.assertEqual([d for d, _ in index.search("same")], ["a", "b"])

    def test_invalid_parameters_are_rejected(self):
        with self.assertRaises(ValueError):
            IncrementalIndex(b=1.5)


if __name__ == "__main__":
    unittest.main()
