import tempfile
import unittest
from pathlib import Path

from wordfreq.core import WordTally, iter_tokens, tally_files


class IterTokensTest(unittest.TestCase):
    def test_lowercases_by_default(self):
        self.assertEqual(list(iter_tokens("Alpha beta")), ["alpha", "beta"])

    def test_keeps_case_when_asked(self):
        self.assertEqual(list(iter_tokens("Alpha beta", 1, False)), ["Alpha", "beta"])

    def test_min_length_filters_short_tokens(self):
        self.assertEqual(list(iter_tokens("a bb ccc", 2)), ["bb", "ccc"])

    def test_punctuation_separates_tokens(self):
        self.assertEqual(list(iter_tokens("one,two;three")), ["one", "two", "three"])

    def test_apostrophes_stay_inside_tokens(self):
        self.assertEqual(list(iter_tokens("don't stop")), ["don't", "stop"])


class WordTallyTest(unittest.TestCase):
    def test_counts_repeats(self):
        tally = WordTally()
        tally.update(["a", "b", "a"])
        self.assertEqual(tally.counts, {"a": 2, "b": 1})
        self.assertEqual(tally.total(), 3)
        self.assertEqual(tally.unique(), 2)

    def test_ties_follow_first_appearance(self):
        tally = WordTally()
        tally.update(["zebra", "apple", "apple", "zebra"])
        self.assertEqual(tally.top(5), [("zebra", 2), ("apple", 2)])

    def test_limit_truncates_the_tail(self):
        tally = WordTally()
        tally.update(["a", "b", "c"])
        self.assertEqual([word for word, _ in tally.top(2)], ["a", "b"])

    def test_none_limit_returns_everything(self):
        tally = WordTally()
        tally.update(["a", "b"])
        self.assertEqual(len(tally.top(None)), 2)


class TallyFilesTest(unittest.TestCase):
    def test_reads_files_in_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = Path(tmp) / "one.txt"
            second = Path(tmp) / "two.txt"
            first.write_text("red green", encoding="utf-8")
            second.write_text("green blue", encoding="utf-8")
            tally = tally_files([first, second])
        self.assertEqual(tally.top(1), [("green", 2)])

    def test_undecodable_bytes_are_replaced(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "raw.txt"
            path.write_bytes(b"caf\xff word")
            tally = tally_files([path])
        self.assertEqual(tally.counts["word"], 1)
