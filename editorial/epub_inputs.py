"""Create a deterministic fingerprint of inputs used to build the EPUB."""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path

EXCLUDED_NAMES = {".DS_Store"}
EXCLUDED_SUFFIXES = {".pyc"}
INPUT_ROOTS = (
    "book",
    "editorial",
)
INPUT_FILES = ("Makefile", "Gemfile", "Gemfile.lock")


def _included(path: Path) -> bool:
    return path.is_file() and path.name not in EXCLUDED_NAMES and path.suffix not in EXCLUDED_SUFFIXES


def input_paths(root: Path) -> list[Path]:
    paths = [root / relative for relative in INPUT_FILES if _included(root / relative)]
    for relative_root in INPUT_ROOTS:
        directory = root / relative_root
        if directory.exists():
            paths.extend(path for path in directory.rglob("*") if _included(path))
    return sorted(set(paths), key=lambda path: path.relative_to(root).as_posix())


def fingerprint(root: Path) -> str:
    lines = []
    for path in input_paths(root):
        relative = path.relative_to(root).as_posix()
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        lines.append(f"{digest}  {relative}")
    return "\n".join(lines) + ("\n" if lines else "")


def write_if_changed(root: Path, output: Path) -> bool:
    content = fingerprint(root)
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
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    write_if_changed(args.root.resolve(), args.output)


if __name__ == "__main__":
    main()
