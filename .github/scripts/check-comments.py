#!/usr/bin/env python3
"""Ratchet check: fail on any YAML comment not recorded in the baseline.

Comments are allowed here only when they are load-bearing (a decision or a
non-obvious constraint). New comments must go through the delete-comment
process first: either they are dropped, or they are justified and added to
`.github/comment-baseline.txt`. The baseline only ever shrinks.

See docs/decisions/0006-comment-ratchet.md and
docs/playbooks/delete-comment.md.

What counts as a comment:
  - a `#` that opens a YAML comment token (comment-only OR trailing), and
  - not a `# yaml-language-server:` editor directive, and
  - not text inside a block scalar (`key: |` / `key: >` bodies), which is
    embedded config-file content, not a YAML comment.

Usage:
    python3 .github/scripts/check-comments.py            # check (CI)
    python3 .github/scripts/check-comments.py --write     # regenerate baseline
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCAN_DIRS = ("apps", "bootstrap", "components")
BASELINE = ROOT / ".github" / "comment-baseline.txt"

DIRECTIVE = re.compile(r"^#\s*yaml-language-server:")
# A mapping key whose value opens a block scalar: `key: |`, `- key: >-`, `key: |2`.
BLOCK_KEY = re.compile(r"^\s*(?:-\s+)?[^\s#][^:]*:\s*[|>][-+0-9]*\s*(?:#.*)?$")


def find_comment(line: str) -> str | None:
    """Return the comment text (without the leading '#') or None.

    Scans for the first '#' that opens a comment token: at line start (after
    indentation) or preceded by whitespace, and not inside a quoted scalar.
    """
    quote: str | None = None
    for i, ch in enumerate(line):
        if quote:
            if ch == quote:
                quote = None
            continue
        if ch in "\"'":
            quote = ch
            continue
        if ch == "#" and (i == 0 or line[i - 1] in " \t"):
            return line[i + 1 :].strip()
    return None


def comments_in(path: Path) -> list[tuple[int, str]]:
    found: list[tuple[int, str]] = []
    block_indent: int | None = None
    for lineno, raw in enumerate(path.read_text().splitlines(), 1):
        stripped = raw.rstrip()
        indent = len(stripped) - len(stripped.lstrip(" "))
        if block_indent is not None:
            if stripped.strip() == "" or indent > block_indent:
                continue  # still inside the block scalar
            block_indent = None  # dedent ends it
        if BLOCK_KEY.match(stripped):
            block_indent = indent
            continue
        text = find_comment(stripped)
        if text is None or DIRECTIVE.match(stripped.strip()):
            continue
        found.append((lineno, " ".join(text.split())))
    return found


def collect() -> dict[str, int]:
    """Map `relative/path::comment-text` -> line number."""
    seen: dict[str, int] = {}
    for d in SCAN_DIRS:
        for path in sorted((ROOT / d).rglob("*.yaml")):
            rel = path.relative_to(ROOT).as_posix()
            for lineno, text in comments_in(path):
                seen[f"{rel}::{text}"] = lineno
    return seen


def main() -> int:
    found = collect()
    if "--write" in sys.argv:
        BASELINE.write_text("\n".join(sorted(found)) + "\n")
        print(f"wrote {len(found)} baseline entries to {BASELINE.relative_to(ROOT)}")
        return 0

    baseline = {
        line.strip()
        for line in BASELINE.read_text().splitlines()
        if line.strip() and not line.startswith("#")
    }

    added = sorted(k for k in found if k not in baseline)
    stale = sorted(k for k in baseline if k not in found)

    if added:
        print(f"FAIL: {len(added)} comment(s) not in the baseline:")
        for k in added:
            path, _, text = k.partition("::")
            print(f"  {path}:{found[k]}: # {text}")
        print("\nDelete the comment, or justify it and add it to "
              f"{BASELINE.relative_to(ROOT)}.")
    if stale:
        print(f"FAIL: {len(stale)} baseline entr(ies) no longer present "
              "(shrink the baseline):")
        for k in stale:
            path, _, text = k.partition("::")
            print(f"  {path}: # {text}")
    if added or stale:
        return 1

    print(f"OK: {len(found)} baselined comments, none new.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
