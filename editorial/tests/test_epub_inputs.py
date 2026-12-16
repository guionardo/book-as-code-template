import tempfile
import unittest
from pathlib import Path

from editorial.epub_inputs import fingerprint, input_paths, write_if_changed


ROOT = Path(__file__).resolve().parents[2]


class EpubInputFingerprintTests(unittest.TestCase):
    def test_content_change_changes_fingerprint(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            source = root / "book/en-US/chapters/01.adoc"
            source.parent.mkdir(parents=True)
            source.write_text("one", encoding="utf-8")
            first = fingerprint(root)
            source.write_text("two", encoding="utf-8")
            self.assertNotEqual(first, fingerprint(root))

    def test_addition_and_removal_change_fingerprint(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            directory = root / "book/en-US/assets"
            directory.mkdir(parents=True)
            first = fingerprint(root)
            resource = directory / "new.svg"
            resource.write_text("svg", encoding="utf-8")
            second = fingerprint(root)
            self.assertNotEqual(first, second)
            resource.unlink()
            self.assertEqual(first, fingerprint(root))

    def test_write_is_stable_when_inputs_are_unchanged(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "Makefile").write_text("flags", encoding="utf-8")
            output = root / "dist/.epub-inputs.sha256"
            self.assertTrue(write_if_changed(root, output))
            timestamp = output.stat().st_mtime_ns
            self.assertFalse(write_if_changed(root, output))
            self.assertEqual(timestamp, output.stat().st_mtime_ns)
            self.assertEqual([root / "Makefile"], input_paths(root))

    def test_irrelevant_metadata_does_not_invalidate_fingerprint(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "Makefile").write_text("flags", encoding="utf-8")
            first = fingerprint(root)
            (root / ".DS_Store").write_bytes(b"irrelevant")
            (root / "ignored.pyc").write_bytes(b"irrelevant")
            self.assertEqual(first, fingerprint(root))

    def test_epub_recipe_stages_before_replacing_last_valid_artifact(self):
        recipe = (ROOT / "Makefile").read_text(encoding="utf-8")
        self.assertIn("cp $(OUT)/.stage-epub/book.epub $(OUT)/.book.epub", recipe)
        self.assertIn("mv $(OUT)/.book.epub $@", recipe)
        self.assertLess(recipe.index("unzip -tq $(OUT)/.book.epub"), recipe.index("mv $(OUT)/.book.epub $@"))
