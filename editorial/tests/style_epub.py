"""Check generic EPUB structure without depending on book branding."""
from io import BytesIO
from pathlib import Path, PurePosixPath
import sys
from zipfile import ZipFile

path = Path(sys.argv[1])
temp = path.with_suffix(".tmp")
with ZipFile(path) as archive:
    names = archive.namelist()
    if len(names) != len(set(names)):
        raise ValueError("duplicate EPUB entries")
    if not any(name.endswith((".xhtml", ".html")) for name in names):
        raise ValueError("EPUB contains no reading document")
print("EPUB structural style: PASS")
