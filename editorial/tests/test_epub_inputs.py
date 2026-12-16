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
            first = fingerprint(root, Path("book/en-US/book.adoc"), {"title": "One"})
            source.write_text("two", encoding="utf-8")
            self.assertNotEqual(first, fingerprint(root, Path("book/en-US/book.adoc"), {"title": "One"}))

    def test_addition_and_removal_change_fingerprint(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            directory = root / "book/en-US/assets"
            directory.mkdir(parents=True)
            first = fingerprint(root, Path("book/en-US/book.adoc"), {"title": "One"})
            resource = directory / "new.svg"
            resource.write_text("svg", encoding="utf-8")
            second = fingerprint(root, Path("book/en-US/book.adoc"), {"title": "One"})
            self.assertNotEqual(first, second)
            resource.unlink()
            self.assertEqual(first, fingerprint(root, Path("book/en-US/book.adoc"), {"title": "One"}))

    def test_configuration_and_manuscript_selection_change_fingerprint(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            for name in ("one", "two"):
                directory = root / "books" / name
                directory.mkdir(parents=True)
                (directory / "book.adoc").write_text(f"= {name}", encoding="utf-8")
            one = fingerprint(root, Path("books/one/book.adoc"), {"title": "One", "features": "math"})
            two = fingerprint(root, Path("books/two/book.adoc"), {"title": "Two", "features": "diagrams"})
            self.assertNotEqual(one, two)

    def test_included_chapter_change_changes_fingerprint(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            directory = root / "books"
            directory.mkdir()
            entry = directory / "book.adoc"
            chapter = directory / "chapter.adoc"
            entry.write_text("include::chapter.adoc[]", encoding="utf-8")
            chapter.write_text("one", encoding="utf-8")
            first = fingerprint(root, Path("books/book.adoc"), {})
            chapter.write_text("two", encoding="utf-8")
            self.assertNotEqual(first, fingerprint(root, Path("books/book.adoc"), {}))

    def test_write_is_stable_when_inputs_are_unchanged(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "Makefile").write_text("flags", encoding="utf-8")
            output = root / "dist/.epub-inputs.sha256"
            configuration = {"title": "A", "features": "math"}
            self.assertTrue(write_if_changed(root, output, Path("book/en-US/book.adoc"), configuration))
            timestamp = output.stat().st_mtime_ns
            self.assertFalse(write_if_changed(root, output, Path("book/en-US/book.adoc"), configuration))
            self.assertEqual(timestamp, output.stat().st_mtime_ns)
            self.assertIn(root / "Makefile", input_paths(root, Path("book/en-US/book.adoc")))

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
        self.assertLess(recipe.index("$(EPUBCHECK) $(OUT)/.book.epub"), recipe.index("mv $(OUT)/.book.epub $@"))
