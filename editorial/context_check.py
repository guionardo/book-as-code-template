#!/usr/bin/env python3
"""Check structural integrity of canonical context, adapters, and skills."""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path


REQUIRED_CONTEXT = (
    "AGENTS.md",
    "PROJECT.adoc",
    "docs/context/book-authoring.adoc",
    "docs/context/shared-editorial-procedures.adoc",
    "docs/context/proposal.adoc",
    "docs/context/editorial-policies.adoc",
    "docs/context/glossary.adoc",
    "docs/context/approval-boundaries.adoc",
    "docs/context/source-and-evidence.adoc",
    ".agents/skills",
)
REQUIRED_SECTIONS = ("## Required context", "## Procedure", "## Deliverables", "## Validation", "## Human approval")
PLACEHOLDER = re.compile(r"\{\{[^}]+\}\}|\b(?:TODO|TBD)\b")


def check(root: Path, commands: bool = False, initialized: bool = False) -> list[str]:
    errors: list[str] = []
    required = REQUIRED_CONTEXT if initialized else ("docs/context/template-maintenance.adoc",) + REQUIRED_CONTEXT
    for relative in required:
        if not (root / relative).exists():
            errors.append(f"missing required context: {relative}")

    skills = sorted((root / ".agents/skills").glob("*/SKILL.md"))
    if len(skills) != 8:
        errors.append(f"expected 8 skills, found {len(skills)}")
    for skill in skills:
        text = skill.read_text(encoding="utf-8")
        if not text.startswith("---\nname:") or "description:" not in text.split("---", 2)[1]:
            errors.append(f"invalid skill metadata: {skill}")
        for section in REQUIRED_SECTIONS:
            if section not in text:
                errors.append(f"missing {section} in {skill}")
        if PLACEHOLDER.search(text):
            errors.append(f"unresolved placeholder in {skill}")

    for relative in ("CLAUDE.md", ".github/copilot-instructions.md", ".opencode/instructions.md", "docs/agent-adapters/codex.adoc", "docs/agent-adapters/pi.adoc"):
        path = root / relative
        if not path.exists() or "AGENTS.md" not in path.read_text(encoding="utf-8") and "docs/context" not in path.read_text(encoding="utf-8"):
            errors.append(f"adapter does not reference canonical context: {relative}")

    for path in [root / "AGENTS.md", root / "PROJECT.adoc", *sorted((root / "docs/context").glob("*.adoc"))]:
        if path.exists() and PLACEHOLDER.search(path.read_text(encoding="utf-8")):
            errors.append(f"unresolved placeholder in {path.relative_to(root)}")

    if commands and shutil.which("make") is None:
        errors.append("documented command unavailable: make")
    if commands and not errors:
        result = subprocess.run(["make", "-n", "help"], cwd=root, capture_output=True, text=True, check=False)
        if result.returncode:
            errors.append(f"make help unavailable: {result.stderr.strip()}")

    if initialized:
        config = root / "book-config.mk"
        agents = root / "AGENTS.md"
        if not config.exists():
            errors.append("initialized repository is missing book-config.mk")
        if agents.exists():
            text = agents.read_text(encoding="utf-8").lower()
            if "book-authoring" not in text or "template-maintenance context" in text:
                errors.append("initialized AGENTS.md has the wrong instruction context")
        if (root / "docs/context/template-maintenance.adoc").exists():
            errors.append("initialized repository retained template-maintenance context")
        if not any(root.glob("book/**/*.adoc")):
            errors.append("initialized repository has no manuscript")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--commands", action="store_true")
    parser.add_argument("--initialized", action="store_true")
    args = parser.parse_args()
    errors = check(args.root.resolve(), args.commands, args.initialized)
    if errors:
        for error in errors:
            print(f"context-check: ERROR: {error}", file=sys.stderr)
        return 1
    print("Context structural integrity: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
