#!/usr/bin/env python3
"""Check the packaging of every skill folder under skills/. Python 3 standard library only.

For each folder under skills/ this verifies:
  - SKILL.md exists
  - the YAML frontmatter is present and parses (simple key/value subset used by Agent Skills)
  - `name` matches the folder name
  - `description` is present, non-empty, unique across skills, and at most 1024 characters
  - no upstream-repository references leaked into skills/ (checked case-insensitively)

Usage (from the repository root):
    python3 scripts/check_skills.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
MAX_DESCRIPTION = 1024
FORBIDDEN = ("gokayfem", "gamedev-craft", "dream-loop", "dream loop", "achimala")
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def parse_frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("missing opening '---' frontmatter delimiter")
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        raise ValueError("missing closing '---' frontmatter delimiter") from None
    data: dict[str, str] = {}
    i = 1
    while i < end:
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        if line[0].isspace():
            raise ValueError(f"unexpected indented line {i + 1}: {line.strip()!r}")
        if ":" not in line:
            raise ValueError(f"line {i + 1} is not a 'key: value' pair: {line!r}")
        key, _, value = line.partition(":")
        key = key.strip()
        value = value.strip()
        if not key:
            raise ValueError(f"empty key on line {i + 1}")
        if key in data:
            raise ValueError(f"duplicate key {key!r}")
        if value in (">", ">-", ">+", "|", "|-", "|+"):
            block: list[str] = []
            i += 1
            while i < end and (not lines[i].strip() or lines[i][0].isspace()):
                block.append(lines[i].strip())
                i += 1
            if value.startswith(">"):
                # Folded: join lines with spaces, blank lines become newlines.
                parts: list[str] = []
                for b in block:
                    if b:
                        parts.append(b)
                    else:
                        parts.append("\n")
                joined = ""
                for p in parts:
                    if p == "\n":
                        joined = joined.rstrip(" ") + "\n"
                    else:
                        joined += ("" if not joined or joined.endswith("\n") else " ") + p
                value = joined if value.endswith("+") else joined.rstrip("\n")
            else:
                value = "\n".join(block).rstrip("\n")
            data[key] = value
            continue
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            inner = value[1:-1]
            value = inner.replace("''", "'") if value[0] == "'" else inner.replace('\\"', '"')
        elif value[:1] in ("[", "{"):
            raise ValueError(f"unsupported flow collection for key {key!r} on line {i + 1}")
        data[key] = value
        i += 1
        # Skip nested mappings / lists under this key (e.g. metadata:).
        while i < end and lines[i].strip() and lines[i][0].isspace():
            i += 1
    return data


def main() -> int:
    errors: list[str] = []
    if not SKILLS.is_dir():
        print(f"FAIL: {SKILLS} not found")
        return 1
    folders = sorted(p for p in SKILLS.iterdir() if p.is_dir())
    if not folders:
        errors.append("no skill folders found under skills/")
    descriptions: dict[str, str] = {}
    for folder in folders:
        label = f"skills/{folder.name}"
        skill = folder / "SKILL.md"
        if not skill.is_file():
            errors.append(f"{label}: SKILL.md missing")
            continue
        try:
            meta = parse_frontmatter(skill.read_text(encoding="utf-8"))
        except ValueError as exc:
            errors.append(f"{label}/SKILL.md: frontmatter does not parse: {exc}")
            continue
        name = meta.get("name", "")
        if not name:
            errors.append(f"{label}/SKILL.md: 'name' missing")
        elif name != folder.name:
            errors.append(f"{label}/SKILL.md: name {name!r} does not match folder {folder.name!r}")
        elif not NAME_RE.match(name) or len(name) > 64:
            errors.append(f"{label}/SKILL.md: name {name!r} must be lowercase-hyphenated, <= 64 chars")
        desc = meta.get("description", "").strip()
        if not desc:
            errors.append(f"{label}/SKILL.md: 'description' missing or empty")
        else:
            if len(desc) > MAX_DESCRIPTION:
                errors.append(f"{label}/SKILL.md: description is {len(desc)} chars (> {MAX_DESCRIPTION})")
            if desc in descriptions:
                errors.append(f"{label}/SKILL.md: description duplicates {descriptions[desc]}")
            descriptions[desc] = f"{label}/SKILL.md"
        print(f"checked {label}/SKILL.md (description {len(desc)} chars)")

    for path in sorted(SKILLS.rglob("*")):
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for n, line in enumerate(text.splitlines(), 1):
            low = line.lower()
            for bad in FORBIDDEN:
                if bad in low:
                    errors.append(f"{path.relative_to(ROOT)}:{n}: upstream reference {bad!r} inside skills/")

    if errors:
        for e in errors:
            print(f"FAIL: {e}")
        print(f"{len(errors)} problem(s) found.")
        return 1
    print(f"OK: {len(folders)} skill(s) passed packaging checks; no upstream references inside skills/.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
