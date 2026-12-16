"""Check that an EPUB is structurally readable and contains no duplicate entries."""
import sys
from zipfile import ZipFile

path = sys.argv[1]
with ZipFile(path) as archive:
    names = archive.namelist()
    if len(names) != len(set(names)):
        raise SystemExit("duplicate EPUB entries")
    if not any(name.endswith((".xhtml", ".html")) for name in names):
        raise SystemExit("EPUB contains no reading document")
print("EPUB structural style: PASS")
