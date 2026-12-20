#!/usr/bin/env python3
"""Create a safe, self-contained book-authoring repository."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path


COPY_PATHS = (".devcontainer", ".github", ".agents/skills", "editorial", "Gemfile", "Gemfile.lock", "LICENSE", "Makefile")
CONTEXT_PATHS = ("docs/context", "docs/agent-adapters")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path.cwd())
    parser.add_argument("--destination", type=Path, required=True)
    parser.add_argument("--title", default="My Book")
    parser.add_argument("--author", default="Book author")
    parser.add_argument("--language", default="en")
    parser.add_argument("--manuscript", default="book/en-US/book.adoc")
    parser.add_argument("--content-license", default="unselected")
    parser.add_argument("--editorial-context", default="book-authoring")
    parser.add_argument("--agent-context", default="book-authoring")
    parser.add_argument("--non-interactive", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def validate(args: argparse.Namespace) -> tuple[Path, Path]:
    source = args.source.resolve()
    destination = args.destination.resolve()
    manuscript = Path(args.manuscript)
    if not args.title.strip() or not args.author.strip() or not args.language.strip():
        raise ValueError("title, author, and language must be non-empty")
    if manuscript.is_absolute() or ".." in manuscript.parts or manuscript.suffix != ".adoc":
        raise ValueError("manuscript must be a relative .adoc path inside the generated repository")
    if args.editorial_context != "book-authoring" or args.agent_context != "book-authoring":
        raise ValueError("initialization contexts must be book-authoring")
    if destination == source or source in destination.parents:
        raise ValueError("destination must be outside the template source repository")
    if destination.exists():
        raise ValueError(f"destination already exists; refusing to overwrite: {destination}")
    return source, destination


def prompt(args: argparse.Namespace) -> None:
    if args.non_interactive or not sys.stdin.isatty():
        return
    args.title = input(f"Book title [{args.title}]: ").strip() or args.title
    args.author = input(f"Author [{args.author}]: ").strip() or args.author
    args.language = input(f"Language [{args.language}]: ").strip() or args.language
    args.manuscript = input(f"Manuscript path [{args.manuscript}]: ").strip() or args.manuscript
    args.content_license = input(f"Content license [{args.content_license}]: ").strip() or args.content_license
    answer = input("Create this new repository? [y/N]: ").strip().lower()
    if answer not in {"y", "yes"}:
        raise ValueError("initialization cancelled")


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def initialize(args: argparse.Namespace, source: Path, destination: Path) -> None:
    destination.mkdir(parents=True)
    for relative in COPY_PATHS + CONTEXT_PATHS:
        source_path = source / relative
        target_path = destination / relative
        if source_path.is_dir():
            if relative == "docs/context":
                target_path.mkdir(parents=True, exist_ok=True)
                for context_file in source_path.glob("*"):
                    if context_file.name != "template-maintenance.adoc":
                        shutil.copy2(context_file, target_path / context_file.name)
            else:
                shutil.copytree(source_path, target_path)
        else:
            target_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source_path, target_path)

    manuscript = Path(args.manuscript)
    write_text(destination / "book-config.mk", f"BOOK := {args.manuscript}\nTITLE := {args.title}\nAUTHOR := {args.author}\nBOOK_LANG := {args.language}\nOUT := dist\n")
    write_text(destination / "AGENTS.md", """# Book-authoring instructions

This repository is an instantiated book project. The canonical context is in `docs/context/`.

- Follow `docs/context/book-authoring.adoc` for manuscript policy.
- Follow `docs/context/shared-editorial-procedures.adoc` for reusable procedures.
- Preserve human approval boundaries in `docs/context/approval-boundaries.adoc`.
- Keep the content license decision explicit in `book-config.mk` and `docs/context/book-authoring.adoc`.

Template-maintenance policies are intentionally not part of this repository.
""")
    write_text(destination / "CLAUDE.md", "Read `AGENTS.md` and the canonical context under `docs/context/`; do not duplicate policy here.\n")
    write_text(destination / ".github/copilot-instructions.md", "Read `AGENTS.md` and `docs/context/` before editing. These files are canonical; this adapter contains no duplicate policy.\n")
    write_text(destination / ".opencode/instructions.md", "Use repository `AGENTS.md`, then `docs/context/`, then the relevant `.agents/skills/*/SKILL.md`.\n")
    write_text(destination / ".agents/README.md", "Repository-local skills are under `.agents/skills/`. Read `AGENTS.md` and `docs/context/` first.\n")
    write_text(destination / "README.md", f"""# {args.title}

This repository was initialized from Book as Code Template for human-led authoring.

- Author: {args.author}
- Language: {args.language}
- Content license: {args.content_license}
- Build: `make test`, `make check`, `make all`
- Context: `docs/context/`
""")
    write_text(destination / "PROJECT.adoc", f"""= {args.title}
:toc:

This is a book-authoring repository generated from Book as Code Template.

Author: {args.author}

Language: {args.language}

Content license: {args.content_license}

The infrastructure license remains Apache-2.0. Book content licensing is independent and requires explicit author selection.
""")
    write_text(destination / "docs/context/book-authoring.adoc", (source / "docs/context/book-authoring.adoc").read_text(encoding="utf-8").replace("{BOOK_TITLE}", args.title))
    write_text(destination / "docs/context/initialization.adoc", f"""= Initialization Record

* Title: {args.title}
* Author: {args.author}
* Language: {args.language}
* Manuscript: {args.manuscript}
* Content license: {args.content_license}
* Editorial context: {args.editorial_context}
* Agent context: {args.agent_context}
""")
    write_text(destination / manuscript, f"""= {args.title}
:author: {args.author}
:lang: {args.language}

== Getting started

This manuscript is maintained as code. Run `make check` before asking for editorial review.
""")


def main() -> int:
    args = parse_args()
    try:
        prompt(args)
        source, destination = validate(args)
        print(f"destination: {destination}")
        print(f"manuscript: {args.manuscript}")
        print(f"content license: {args.content_license}")
        if args.dry_run:
            print("dry run: no files written")
            return 0
        initialize(args, source, destination)
        print("initialized book-authoring repository")
        return 0
    except (OSError, ValueError) as exc:
        print(f"init-book: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
