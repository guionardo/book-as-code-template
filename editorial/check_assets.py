"""Reject image references whose local assets are absent from a staged book."""
import argparse
import re
from pathlib import Path

IMAGE = re.compile(r"^image::([^\[]+)", re.MULTILINE)

parser = argparse.ArgumentParser()
parser.add_argument("--document", type=Path, required=True)
args = parser.parse_args()
missing = []
pending = [args.document]
seen = set()
root_text = args.document.read_text(encoding="utf-8")
imagesdir_match = re.search(r"^:imagesdir:\s*(\S+)", root_text, re.MULTILINE)
imagesdir = imagesdir_match.group(1) if imagesdir_match else ""
while pending:
    document = pending.pop()
    if document in seen or not document.is_file():
        continue
    seen.add(document)
    text = document.read_text(encoding="utf-8")
    pending.extend(document.parent / target for target in re.findall(r"^include::([^\[]+)", text, re.MULTILINE))
    for target in IMAGE.findall(text):
        asset = (args.document.parent / imagesdir / target).resolve() if imagesdir else (document.parent / target).resolve()
        if not asset.is_file():
            missing.append(f"{document}:{target}")
if missing:
    raise SystemExit("missing assets:\n" + "\n".join(missing))
print("asset validation: PASS")
