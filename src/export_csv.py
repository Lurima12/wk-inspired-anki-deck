#!/usr/bin/env python3
"""Export the JSON source data to CSV files for human review.

JSON stays the single source of truth; these CSV files are read-only exports.
UTF-8 with BOM so Excel/LibreOffice open Japanese text correctly.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DEFAULT_OUT = ROOT / "export"

RADICAL_COLS = ["level", "status", "glyph", "name", "mnemonic", "note"]
KANJI_COLS = ["level", "status", "glyph", "meaning", "reading",
              "mnemonic_meaning", "mnemonic_reading", "note"]
VOCAB_COLS = ["level", "status", "word", "reading", "meaning",
              "kanji", "kana_only", "note"]


def load_levels() -> dict[int, dict]:
    levels = {}
    for path in sorted(DATA.glob("level-*.json")):
        d = json.loads(path.read_text(encoding="utf-8"))
        levels[d["level"]] = d
    return levels


def write_csv(path: Path, columns: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    levels = load_levels()
    if not levels:
        raise SystemExit("No data/level-*.json found")

    radicals, kanji, vocab = [], [], []
    for level, d in sorted(levels.items()):
        for kind, bucket in (("radicals", radicals), ("kanji", kanji), ("vocabulary", vocab)):
            for item in d.get(kind, []):
                row = dict(item)
                row["level"] = level
                row["status"] = item.get("status", "visible")
                row["note"] = item.get("note", "")
                if kind == "vocabulary":
                    row["kanji"] = " ".join(item.get("kanji", []))
                    row["kana_only"] = "yes" if item.get("kana_only") else "no"
                bucket.append(row)

    out = args.out_dir
    write_csv(out / "radicals.csv", RADICAL_COLS, radicals)
    write_csv(out / "kanji.csv", KANJI_COLS, kanji)
    write_csv(out / "vocabulary.csv", VOCAB_COLS, vocab)

    for name, rows in (("radicals.csv", radicals), ("kanji.csv", kanji), ("vocabulary.csv", vocab)):
        print(f"{out / name}: {len(rows)} rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
