#!/usr/bin/env python3
"""Print the unlock gates: Guru thresholds and Anki Browser searches."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import models  # noqa: E402

DATA = ROOT / "data"


def visible(items: list[dict]) -> list[dict]:
    return [i for i in items if i.get("status") != "missing"]


def cards_per_level(d: dict) -> dict[str, int]:
    rad = len(visible(d.get("radicals", [])))
    kan = len(visible(d.get("kanji", [])))
    voc = visible(d.get("vocabulary", []))
    kana = sum(1 for v in voc if v.get("kana_only"))
    return {
        "radicals": rad,
        "kanji": 2 * kan,
        "vocabulary": 2 * (len(voc) - kana) + kana,
    }


def need(cards: int) -> int:
    return math.ceil(0.9 * cards)


def query(level: int, kind: str) -> str:
    return f'deck:"{models.deck_name(level, kind)}"'


def main() -> int:
    data = {}
    for path in sorted(DATA.glob("level-*.json")):
        level_data = json.loads(path.read_text(encoding="utf-8"))
        data[level_data["level"]] = level_data
    if not data:
        raise SystemExit("No level data in data/")

    print("Initial state after import (Browse):")
    print(f'  search: deck:"{models.DECK_NAME}" -deck:"{models.deck_name(1, "radicals")}"')
    print("  select all, then toggle suspend (Ctrl+J / Cmd+J)")
    print()
    max_level = max(data)
    for level, d in sorted(data.items()):
        counts = cards_per_level(d)
        r, k = need(counts["radicals"]), need(counts["kanji"])
        print(f"Level {level}")
        print(f"  Radicals -> Kanji:     >={r:3d} of {counts['radicals']:3d} radical cards at ivl>=7d")
        print(f"    check: {query(level, 'radicals')} prop:ivl>=7")
        print(f"    then:  {query(level, 'kanji')} is:suspended   (select all, unsuspend)")
        print(f"  Kanji -> Vocabulary:   >={k:3d} of {counts['kanji']:3d} kanji cards at ivl>=7d")
        print(f"    check: {query(level, 'kanji')} prop:ivl>=7")
        print(f"    then:  {query(level, 'vocabulary')} is:suspended   (select all, unsuspend)")
        if level < max_level:
            print(f"  Kanji -> Level {level + 1}:     >={k:3d} of {counts['kanji']:3d} kanji cards at ivl>=7d")
            print(f"    check: {query(level, 'kanji')} prop:ivl>=7")
            print(f"    then:  deck:\"{models.deck_name(level + 1)}\" is:suspended   (select all, unsuspend)")
        print(f"  Level {level} complete -> 4. Practice: >={k:3d} of {counts['kanji']:3d} kanji cards at ivl>=7d")
        print(f"    check: {query(level, 'kanji')} prop:ivl>=7")
        print(f"    then:  {query(level, 'practice')} is:suspended   (select all, unsuspend)")
        print()
    print("4. Practice unlocks at level completion (the same kanji gate as the next level;")
    print("the last level (Level 10) after its kanji gate). It contains type-in copies of that level's cards.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
