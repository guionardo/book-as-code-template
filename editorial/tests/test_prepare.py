import tempfile
import unittest
from pathlib import Path
import subprocess

from editorial.prepare import main


class PrepareTests(unittest.TestCase):
    def test_stages_files_and_rejects_unknown_backend(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            source = root / "book"
            source.mkdir()
            (source / "book.adoc").write_text("= Book", encoding="utf-8")
            destination = root / "stage"
            import sys
            old = sys.argv
            try:
                sys.argv = ["prepare.py", str(source), str(destination), "html"]
                main()
            finally:
                sys.argv = old
            self.assertEqual((destination / "book.adoc").read_text(), "= Book")
            sys.argv = ["prepare.py", str(source), str(destination), "unknown"]
            with self.assertRaises(SystemExit):
                main()

    def test_missing_asset_is_rejected_at_render_boundary(self):
        fixture = Path(__file__).with_name("fixture-missing-asset.adoc")
        result = subprocess.run(
            ["python3", "editorial/check_assets.py", "--document", str(fixture)],
            cwd=fixture.parents[2], capture_output=True, text=True, check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("does-not-exist.svg", result.stderr)

    def test_staging_rejects_source_destination_overlap(self):
        with tempfile.TemporaryDirectory() as raw:
            source = Path(raw) / "book"
            source.mkdir()
            (source / "book.adoc").write_text("= Book", encoding="utf-8")
            import sys
            old = sys.argv
            try:
                sys.argv = ["prepare.py", str(source), str(source / "stage"), "html"]
                with self.assertRaises(SystemExit):
                    main()
            finally:
                sys.argv = old


if __name__ == "__main__":
    unittest.main()
