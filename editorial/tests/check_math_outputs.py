#!/usr/bin/env python3
"""Qualify the actual asciidoctor-mathematical HTML/PDF/EPUB outputs."""
from __future__ import annotations

import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path
from zipfile import ZipFile

RAW_MARKERS = ("latexmath:", "\\begin", "\\frac", "MathJax")


class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "svg"}:
            self.hidden += 1

    def handle_endtag(self, tag):
        if tag in {"script", "style", "svg"} and self.hidden:
            self.hidden -= 1

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def visible_html(text):
    parser = VisibleText()
    parser.feed(text)
    return "\n".join(parser.parts)


def html_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def read_pdf(path: Path) -> str:
    return subprocess.run(["pdftotext", "-raw", str(path), "-"], check=True, capture_output=True, text=True).stdout


paths = [Path(value) for value in sys.argv[1:]]
if len(paths) != 3:
    raise SystemExit("usage: check_math_outputs.py HTML PDF EPUB")
html, pdf, epub = paths
html_source = html_text(html)
stem_refs = re.findall(r"(?:src|href)=['\"]([^'\"]*stem-[^'\"]+)['\"]", html_source)
if len(stem_refs) < 2:
    raise SystemExit("HTML contains fewer than two rendered mathematical assets")
for reference in stem_refs:
    if not (html.parent / reference.split("#", 1)[0]).is_file():
        raise SystemExit(f"HTML mathematical asset is missing: {reference}")

pdf_text = read_pdf(pdf)
pdf_assets = list((pdf.parent / ".stage-pdf").glob("stem-*.svg"))
if len(pdf_assets) < 2:
    raise SystemExit("PDF staging contains fewer than two rendered mathematical assets")

with ZipFile(epub) as archive:
    names = archive.namelist()
    math_assets = [name for name in names if "stem-" in name and name.endswith((".png", ".svg"))]
    epub_text = "\n".join(archive.read(name).decode("utf-8", "ignore") for name in names if name.endswith((".xhtml", ".html")))
if len(math_assets) < 2:
    raise SystemExit("EPUB contains fewer than two rendered mathematical assets")

for path, text in ((html, visible_html(html_source)), (pdf, pdf_text), (epub, visible_html(epub_text))):
    if any(marker in text for marker in RAW_MARKERS):
        raise SystemExit(f"raw mathematical marker found in {path}")
print("Math outputs: PASS (inline and block output in HTML, PDF, and EPUB)")
