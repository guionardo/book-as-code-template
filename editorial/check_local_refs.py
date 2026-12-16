"""Resolve local HTML src/href references from the promoted artifact."""
import argparse
import html
import re
from pathlib import Path
from urllib.parse import urldefrag, urlsplit

parser = argparse.ArgumentParser()
parser.add_argument("--document", type=Path, required=True)
args = parser.parse_args()
document = args.document.resolve()
text = html.unescape(document.read_text(encoding="utf-8"))
references = re.findall(r"\b(?:src|href)=[\"']([^\"']+)[\"']", text, re.IGNORECASE)
missing = []
for reference in references:
    parsed = urlsplit(urldefrag(reference)[0])
    if parsed.scheme or parsed.netloc or not parsed.path:
        continue
    target = (document.parent / parsed.path).resolve()
    if not target.is_file():
        missing.append(f"{reference} -> {target}")
if missing:
    raise SystemExit("missing promoted HTML references:\n" + "\n".join(missing))
print(f"HTML local references: PASS ({len(references)} references inspected)")
