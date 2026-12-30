"""Parse a user-supplied level reference Markdown file for cross-checks.

The reference is a user-supplied personal markdown export with level sections and item
tables. No reference data is bundled in this repository; users must supply their own file.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PATH = ROOT / "assets" / "reference" / "level_reference.md"
KINDS = ("radicals", "kanji", "vocabulary")


def parse(text: str) -> dict[int, dict]:
    """Return {level: {"radicals": [...], "kanji": [...], "vocabulary": [...], "totals": {...}}}."""
    levels: dict[int, dict] = {}
    level = None
    kind = None
    for line in text.splitlines():
        match = re.match(r"^## Level (\d+)\b", line)
        if match:
            level = int(match.group(1))
            levels[level] = {"radicals": [], "kanji": [], "vocabulary": [], "totals": {}}
            kind = None
            continue
        match = re.match(r"^### (Radicals|Kanji|Vocabulary) \((\d+)/(\d+) unlocked\)", line)
        if match and level is not None:
            kind = match.group(1).lower()
            levels[level]["totals"][kind] = int(match.group(3))
            continue
        if level is None or kind is None or "<br>" not in line or not line.startswith("|"):
            continue
        for cell in line.strip().strip("|").split("|"):
            cell = cell.strip()
            match = re.match(r"^\*\*(.+?)\*\*<br>(.*)$", cell)
            if not match:
                continue
            glyph, rest = match.group(1), match.group(2)
            parts = rest.split("<br>")
            if kind == "radicals":
                levels[level][kind].append({"glyph": glyph, "ref_name": parts[0]})
            else:
                levels[level][kind].append({
                    "glyph": glyph,
                    "reading": parts[0],
                    "meaning": parts[1] if len(parts) > 1 else "",
                })
    return levels


def load(path: Path = DEFAULT_PATH) -> dict[int, dict] | None:
    if not path.exists():
        return None
    return parse(path.read_text(encoding="utf-8"))
