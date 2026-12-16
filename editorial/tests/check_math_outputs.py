#!/usr/bin/env python3
"""Check that the math fixture produced offline rendered assets."""

from __future__ import annotations

import sys
import zipfile
import re
from html.parser import HTMLParser
from pathlib import Path


RAW_MARKERS = ("latexmath:", r"\begin{aligned}", r"\frac", "MathJax")


def read_output(path: Path) -> str:
    if path.suffix == ".epub":
        with zipfile.ZipFile(path) as archive:
            return "\n".join(
                archive.read(name).decode("utf-8", errors="ignore")
                for name in archive.namelist()
                if name.endswith((".xhtml", ".html", ".svg"))
            )
    if path.suffix == ".pdf":
        import subprocess

        return subprocess.run(
            ["pdftotext", "-raw", str(path), "-"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout
    return path.read_text(encoding="utf-8")


class _VisibleText(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.hidden_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"annotation", "script", "style"}:
            self.hidden_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag in {"annotation", "script", "style"} and self.hidden_depth:
            self.hidden_depth -= 1

    def handle_data(self, data: str) -> None:
        if not self.hidden_depth:
            self.parts.append(data)

    @property
    def text(self) -> str:
        return "\n".join(self.parts)


def visible_text(path: Path, content: str) -> str:
    """Inspect rendered text, excluding accessibility attributes such as SVG alt."""
    if path.suffix not in {".html", ".epub"}:
        return content
    parser = _VisibleText()
    parser.feed(content)
    return parser.text


def main(argv: list[str]) -> int:
    paths = [Path(value) for value in argv[1:]]
    if len(paths) != 3:
        raise SystemExit("usage: check_math_outputs.py HTML PDF EPUB")
    for path in paths:
        content = read_output(path)
        if any(marker in visible_text(path, content) for marker in RAW_MARKERS):
            raise SystemExit(f"raw math marker found in {path}")
    html = read_output(paths[0])
    if "katex-static" not in html or "<math" not in html:
        raise SystemExit("HTML output contains no static KaTeX HTML/MathML")
    html_path = paths[0]
    for asset in ("assets/katex/katex.min.css",):
        if not (html_path.parent / asset).is_file():
            raise SystemExit(f"HTML math asset is missing: {asset}")
    css = (html_path.parent / "assets/katex/katex.min.css").read_text(encoding="utf-8")
    for referenced in re.findall(r"url\((?:['\"])?([^)'\"]+)", css):
        if not (html_path.parent / "assets/katex" / referenced).is_file():
            raise SystemExit(f"KaTeX CSS asset is missing: {referenced}")
    print("Math outputs: PASS (offline KaTeX HTML/MathML, static assets, and no raw STEM markers)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
