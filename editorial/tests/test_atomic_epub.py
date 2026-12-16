import subprocess
import tempfile
import unittest
from pathlib import Path


class AtomicEpubTests(unittest.TestCase):
    def test_failed_epubcheck_preserves_previous_artifact(self):
        root = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory() as raw:
            output = Path(raw) / "output"
            output.mkdir()
            artifact = output / "book.epub"
            artifact.write_bytes(b"previous-valid-artifact")
            result = subprocess.run(
                ["make", "-B", "epub", f"OUT={output}", "EPUBCHECK=false"],
                cwd=root, capture_output=True, text=True, check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(artifact.read_bytes(), b"previous-valid-artifact")


if __name__ == "__main__":
    unittest.main()
