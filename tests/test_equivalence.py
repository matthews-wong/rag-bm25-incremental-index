import random
import unittest

from bm25inc.index import IncrementalIndex
from bm25inc.reference import rebuild

VOCAB = "cache redis ttl deploy rollout health alert budget burn rate queue retry".split()
SEED = 20261207
STEPS = 300


def random_text(rng: random.Random) -> str:
    return " ".join(rng.choice(VOCAB) for _ in range(rng.randint(0, 12)))


class EquivalenceTest(unittest.TestCase):
    def test_incremental_scores_match_a_full_rebuild(self):
        rng = random.Random(SEED)
        index = IncrementalIndex()
        docs: dict[str, str] = {}
        for step in range(STEPS):
            doc_id = f"d{rng.randint(0, 25)}"
            if doc_id in docs and rng.random() < 0.4:
                index.remove(doc_id)
                del docs[doc_id]
            else:
                docs[doc_id] = random_text(rng)
                index.add(doc_id, docs[doc_id])
            query = " ".join(rng.sample(VOCAB, 2))
            expected = rebuild(docs).search(query, k=50)
            actual = index.search(query, k=50)
            self.assertEqual([d for d, _ in actual], [d for d, _ in expected], f"step {step}")
            for (_, a), (_, e) in zip(actual, expected):
                self.assertAlmostEqual(a, e, places=9, msg=f"step {step}")


if __name__ == "__main__":
    unittest.main()
