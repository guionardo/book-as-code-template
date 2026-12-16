"""Stage a book directory for one output backend without changing source files."""
import shutil
import sys
from pathlib import Path

def main():
    source = Path(sys.argv[1])
    destination = Path(sys.argv[2])
    backend = sys.argv[3]
    if backend not in {"html", "pdf", "epub"}:
        raise SystemExit("usage: prepare.py SOURCE DESTINATION html|pdf|epub")
    if not source.is_dir():
        raise SystemExit(f"book source directory not found: {source}")
    destination.mkdir(parents=True, exist_ok=True)
    for item in source.rglob("*"):
        target = destination / item.relative_to(source)
        if item.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        elif item.is_file():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)

if __name__ == "__main__":
    main()
