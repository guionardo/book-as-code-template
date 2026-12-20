import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


class ContextTests(unittest.TestCase):
    def test_template_context_passes(self):
        result = subprocess.run(["python3", "editorial/context_check.py", "--root", "."], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_initialized_context_and_safety_contract(self):
        with tempfile.TemporaryDirectory() as raw:
            destination = Path(raw) / "book"
            init = subprocess.run(
                ["make", "init-book", f"INIT_DIR={destination}", "INIT_NON_INTERACTIVE=1", "INIT_TITLE=Test Book", "INIT_AUTHOR=Test Author"],
                cwd=ROOT, capture_output=True, text=True, check=False,
            )
            self.assertEqual(init.returncode, 0, init.stderr)
            check = subprocess.run(["python3", "editorial/context_check.py", "--root", str(destination), "--initialized"], capture_output=True, text=True)
            self.assertEqual(check.returncode, 0, check.stderr)
            self.assertFalse((destination / "docs/context/template-maintenance.adoc").exists())
            manuscript = destination / "book/en-US/book.adoc"
            original = manuscript.read_text(encoding="utf-8")
            second = subprocess.run(
                ["make", "init-book", f"INIT_DIR={destination}", "INIT_NON_INTERACTIVE=1"],
                cwd=ROOT, capture_output=True, text=True, check=False,
            )
            self.assertNotEqual(second.returncode, 0)
            self.assertEqual(original, manuscript.read_text(encoding="utf-8"))

    def test_dry_run_writes_nothing(self):
        with tempfile.TemporaryDirectory() as raw:
            destination = Path(raw) / "book"
            result = subprocess.run(
                ["make", "init-book", f"INIT_DIR={destination}", "INIT_NON_INTERACTIVE=1", "DRY_RUN=1"],
                cwd=ROOT, capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(destination.exists())

    def test_invalid_manuscript_path_is_rejected(self):
        with tempfile.TemporaryDirectory() as raw:
            result = subprocess.run(
                ["make", "init-book", f"INIT_DIR={Path(raw) / 'book'}", "INIT_NON_INTERACTIVE=1", "INIT_MANUSCRIPT=../book.adoc"],
                cwd=ROOT, capture_output=True, text=True, check=False,
            )
            self.assertNotEqual(result.returncode, 0)
