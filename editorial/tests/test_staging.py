import subprocess
import tempfile
import unittest
from pathlib import Path


class CheckStagingTests(unittest.TestCase):
    def test_included_chapter_change_rebuilds_check_stage(self):
        root = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory() as raw:
            source = Path(raw) / "book"
            source.mkdir()
            entry = source / "book.adoc"
            chapter = source / "chapter.adoc"
            entry.write_text("= Test\ninclude::chapter.adoc[]\n", encoding="utf-8")
            chapter.write_text("first", encoding="utf-8")
            output = Path(raw) / "dist"
            command = ["make", "check", f"BOOK={entry}", f"OUT={output}"]
            first = subprocess.run(command, cwd=root, capture_output=True, text=True, check=False)
            self.assertEqual(first.returncode, 0, first.stderr)
            chapter.write_text("second", encoding="utf-8")
            second = subprocess.run(command, cwd=root, capture_output=True, text=True, check=False)
            self.assertEqual(second.returncode, 0, second.stderr)
            self.assertEqual((output / ".stage-check/chapter.adoc").read_text(), "second")


if __name__ == "__main__":
    unittest.main()
