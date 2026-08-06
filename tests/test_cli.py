import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from wordfreq.cli import main


class CliTest(unittest.TestCase):
    def setUp(self):
        self._tmp = TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        self.sample = self.root / "notes.txt"
        self.sample.write_text("alpha beta beta gamma gamma gamma", encoding="utf-8")

    def run_cli(self, *argv):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = main(list(argv))
        return code, buffer.getvalue()

    def test_table_output(self):
        code, output = self.run_cli(str(self.sample), "--top", "2")
        self.assertEqual(code, 0)
        lines = output.strip().splitlines()
        self.assertEqual(len(lines), 3)
        self.assertIn("gamma", lines[0])
        self.assertIn("beta", lines[1])

    def test_json_output(self):
        code, output = self.run_cli(str(self.sample), "--json")
        self.assertEqual(code, 0)
        payload = json.loads(output)
        self.assertEqual(payload["total_tokens"], 6)
        self.assertEqual(payload["unique_words"], 3)
        self.assertEqual(payload["words"][0], {"word": "gamma", "count": 3})

    def test_missing_file_exits_one(self):
        code, _ = self.run_cli(str(self.root / "absent.txt"))
        self.assertEqual(code, 1)

    def test_min_length_drops_short_tokens(self):
        code, output = self.run_cli(str(self.sample), "--min-length", "5", "--json")
        self.assertEqual(code, 0)
        payload = json.loads(output)
        self.assertEqual([item["word"] for item in payload["words"]], ["gamma", "alpha"])

    def test_negative_top_is_rejected(self):
        with self.assertRaises(SystemExit) as caught:
            main([str(self.sample), "--top", "-1"])
        self.assertEqual(caught.exception.code, 2)
