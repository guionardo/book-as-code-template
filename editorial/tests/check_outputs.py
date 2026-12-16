"""Check that a small set of semantic content survives every output format."""
import sys
import subprocess
from pathlib import Path
from zipfile import ZipFile

expected = ("Structure", "book as code")

def content(path: Path) -> str:
    if path.suffix == ".pdf":
        return subprocess.run(["pdftotext", "-raw", str(path), "-"], check=True, capture_output=True, text=True).stdout
    if path.suffix == ".epub":
        with ZipFile(path) as archive:
            return "\n".join(archive.read(name).decode("utf-8", "ignore") for name in archive.namelist() if name.endswith((".xhtml", ".html")))
    return path.read_text(encoding="utf-8")

for value in sys.argv[1:]:
    path = Path(value)
    rendered = content(path)
    missing = [item for item in expected if item not in rendered]
    if missing:
        raise SystemExit(f"{path}: missing cross-format content: {', '.join(missing)}")
print("Cross-format content invariants: PASS")
