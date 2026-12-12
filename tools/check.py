#!/usr/bin/env python3
"""Checks every skill in skills/ and the Markdown links of the repository. Standard library only.

Usage: python3 tools/check.py [repository root]

Per skill: SKILL.md with frontmatter; name equal to the folder (lowercase letters, digits and hyphens, at most 64
characters); description present and at most 1024 characters; LICENSE and NOTICE.md present; every references/... file
that SKILL.md cites exists. In every .md of the repository: no broken relative links. Exit code 1 if anything fails.
"""
import re
import sys
from pathlib import Path

NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK = re.compile(r"\]\(\s*<?([^)\s>#]+)(?:#[^)\s>]*)?>?\s*\)")
REF = re.compile(r"`(references/[^`\s]+\.md)`")


def split(text: str) -> tuple[str, str]:
    """Frontmatter (without the --- lines) and body of a SKILL.md."""
    if not text.startswith("---\n") or "\n---" not in text[4:]:
        return "", text
    end = text.index("\n---", 4)
    return text[4:end], text[end + 4:].lstrip("\n")


def field(frontmatter: str, key: str) -> str | None:
    m = re.search(rf"^{key}:\s*(.*)$", frontmatter, re.M)
    if not m:
        return None
    v = m.group(1).strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        v = v[1:-1].replace('\\"', '"') if v[0] == '"' else v[1:-1]
    return v


def broken_links(md: Path, root: Path) -> list[str]:
    errors = []
    for target in LINK.findall(md.read_text(encoding="utf-8")):
        if re.match(r"^[a-z]+:", target):
            continue
        if not (md.parent / target).resolve().exists():
            errors.append(f"{md.relative_to(root)}: broken link to {target}")
    return errors


def check_skill(d: Path) -> list[str]:
    errors = []
    sk = d / "SKILL.md"
    if not sk.is_file():
        return [f"{d.name}: missing SKILL.md"]
    fm, body = split(sk.read_text(encoding="utf-8"))
    name, desc = field(fm, "name"), field(fm, "description")
    if name != d.name:
        errors.append(f"{d.name}: name '{name}' does not match the folder")
    if not name or not NAME.match(name) or len(name) > 64:
        errors.append(f"{d.name}: invalid name")
    if not desc:
        errors.append(f"{d.name}: missing description")
    elif len(desc) > 1024:
        errors.append(f"{d.name}: description has {len(desc)} characters (max 1024)")
    for f in ("LICENSE", "NOTICE.md"):
        if not (d / f).is_file():
            errors.append(f"{d.name}: missing {f}")
    for ref in sorted(set(REF.findall(body))):
        if not (d / ref).is_file():
            errors.append(f"{d.name}: SKILL.md cites {ref}, which does not exist")
    return errors


def check(root: Path) -> list[str]:
    skills = sorted(p for p in (root / "skills").iterdir() if p.is_dir()) if (root / "skills").is_dir() else []
    if not skills:
        return [f"no skills in {root / 'skills'}"]
    errors = [e for s in skills for e in check_skill(s)]
    for md in sorted(root.rglob("*.md")):
        if ".git" not in md.parts:
            errors += broken_links(md, root)
    return errors


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    errors = check(root)
    for e in errors:
        print(f"✗ {e}")
    n = len([p for p in (root / "skills").iterdir() if p.is_dir()]) if (root / "skills").is_dir() else 0
    print(f"{'✓' if not errors else '✗'} {n} skills, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
