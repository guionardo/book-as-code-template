"""Fingerprint source files, selected configuration, and renderer identities."""
from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path

EXCLUDED_NAMES = {".DS_Store"}
EXCLUDED_SUFFIXES = {".pyc"}


def _included(path: Path) -> bool:
    return path.is_file() and path.name not in EXCLUDED_NAMES and path.suffix not in EXCLUDED_SUFFIXES


def input_paths(root: Path, book: Path | None = None) -> list[Path]:
    selected = (root / book).resolve() if book and not book.is_absolute() else (book or root / "book/en-US/book.adoc")
    roots = {selected.parent, root / "editorial"}
    paths = [root / relative for relative in ("Gemfile", "Gemfile.lock", "Makefile") if _included(root / relative)]
    for directory in roots:
        if directory.exists():
            paths.extend(path for path in directory.rglob("*") if _included(path))
    return sorted(set(paths), key=lambda path: path.relative_to(root).as_posix() if path.is_relative_to(root) else path.as_posix())


def fingerprint(root: Path, book: Path | None = None, configuration: dict[str, str] | None = None) -> str:
    lines = ["[configuration]"]
    for key, value in sorted((configuration or {}).items()):
        lines.append(f"{key}={value}")
    lines.extend(("[inputs]",))
    for path in input_paths(root, book):
        relative = path.relative_to(root).as_posix() if path.is_relative_to(root) else path.as_posix()
        lines.append(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {relative}")
    return "\n".join(lines) + "\n"


def write_if_changed(root: Path, output: Path, book: Path | None = None, configuration: dict[str, str] | None = None) -> bool:
    content = fingerprint(root, book, configuration)
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(f".{output.name}.tmp-{os.getpid()}")
    temporary.write_text(content, encoding="utf-8")
    if output.exists() and output.read_bytes() == temporary.read_bytes():
        temporary.unlink()
        return False
    temporary.replace(output)
    return True


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--book", type=Path, required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--author", required=True)
    parser.add_argument("--book-lang", required=True)
    parser.add_argument("--features", required=True)
    parser.add_argument("--page-format", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    configuration = {
        "book": str(args.book),
        "title": args.title,
        "author": args.author,
        "book-lang": args.book_lang,
        "features": args.features,
        "page-format": args.page_format,
        "renderer-args": "asciidoctor-diagram/asciidoctor-mathematical; EPUB math=png; HTML/PDF math=svg",
        "toolchain": (args.root / "Gemfile.lock").read_text(encoding="utf-8"),
    }
    write_if_changed(args.root.resolve(), args.output, args.book, configuration)


if __name__ == "__main__":
    main()
