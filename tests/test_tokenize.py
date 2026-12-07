import unittest

from bm25inc.tokenize import tokenize


class TokenizeTest(unittest.TestCase):
    def test_lowercases_and_splits_on_punctuation(self):
        self.assertEqual(tokenize("Hello, World-2!"), ["hello", "world", "2"])

    def test_empty_and_symbol_only_text_have_no_tokens(self):
        self.assertEqual(tokenize(""), [])
        self.assertEqual(tokenize("?! --"), [])


if __name__ == "__main__":
    unittest.main()
