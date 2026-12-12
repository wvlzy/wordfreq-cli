import unittest

from wordfreq.core import iter_tokens


class FilterTest(unittest.TestCase):
    def test_min_length_keeps_exact_boundary(self):
        self.assertEqual(list(iter_tokens("ab abc", 2)), ["ab", "abc"])

    def test_case_sensitive_keeps_both_spellings(self):
        self.assertEqual(list(iter_tokens("SSH ssh", 1, False)), ["SSH", "ssh"])

    def test_case_folding_merges_spellings(self):
        self.assertEqual(list(iter_tokens("SSH ssh")), ["ssh", "ssh"])

    def test_zero_min_length_is_the_same_as_one(self):
        self.assertEqual(list(iter_tokens("a bb", 0)), ["a", "bb"])
