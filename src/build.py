#!/usr/bin/env python3
"""Build the WaniKani-style Anki deck (.apkg) from data/level-NN.json."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import genanki  # noqa: E402

import models  # noqa: E402
import refs  # noqa: E402

DATA = ROOT / "data"
DIST = ROOT / "dist"
ALL_LEVELS = models.ALL_LEVELS


def load_level(level: int) -> dict | None:
    path = DATA / f"level-{level:02d}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def make_decks() -> dict:
    decks: dict = {"root": genanki.Deck(models.DECK_PARENT_ID, models.DECK_NAME)}
    for level in ALL_LEVELS:
        decks[level] = genanki.Deck(models.deck_id(level), models.deck_name(level))
        for kind in models.LEVEL_DECKS:
            decks[(level, kind)] = genanki.Deck(
                models.deck_id(level, kind), models.deck_name(level, kind)
            )
    return decks


def notes_for_level(
    level: int, data: dict, m: dict, kanji_ref: dict, *, practice: bool = False
) -> list[genanki.Note]:
    notes: list[genanki.Note] = []
    prefix = "practice_" if practice else ""
    extra_tags = ["practice"] if practice else []
    guid_part = "practice|" if practice else ""

    for item in data.get("radicals", []):
        if item.get("status") == "missing":
            continue
        notes.append(genanki.Note(
            model=m[f"{prefix}radical"],
            fields=[
                item["glyph"], item["name"], item.get("mnemonic", ""),
                " · ".join(item.get("used_in", [])), str(level),
            ],
            tags=[f"level-{level:02d}", "kind-radical"] + extra_tags,
            guid=f"l{level:02d}|{guid_part}radical|{item['key']}",
        ))

    for item in data.get("kanji", []):
        if item.get("status") == "missing":
            continue
        onkun = item.get("on_kun")
        if not onkun and item["glyph"] in kanji_ref:
            onkun = refs.format_onkun(kanji_ref[item["glyph"]])
        notes.append(genanki.Note(
            model=m[f"{prefix}kanji"],
            fields=[
                item["glyph"], item["meaning"], item["reading"],
                item.get("mnemonic_meaning", ""), item.get("mnemonic_reading", ""),
                onkun or "", " · ".join(item.get("components", [])), str(level),
            ],
            tags=[f"level-{level:02d}", "kind-kanji"] + extra_tags,
            guid=f"l{level:02d}|{guid_part}kanji|{item['key']}",
        ))

    for item in data.get("vocabulary", []):
        if item.get("status") == "missing":
            continue
        if item.get("kana_only"):
            notes.append(genanki.Note(
                model=m[f"{prefix}vocab_kana"],
                fields=[item["word"], item["meaning"], str(level)],
                tags=[f"level-{level:02d}", "kind-vocabulary", "kana-only"] + extra_tags,
                guid=f"l{level:02d}|{guid_part}vocab|{item['key']}",
            ))
        else:
            notes.append(genanki.Note(
                model=m[f"{prefix}vocab"],
                fields=[
                    item["word"], item["reading"], item["meaning"],
                    " · ".join(item.get("kanji", [])), str(level),
                ],
                tags=[f"level-{level:02d}", "kind-vocabulary"] + extra_tags,
                guid=f"l{level:02d}|{guid_part}vocab|{item['key']}",
            ))
    return notes


def pronunciation_notes_for_level(
    level: int, data: dict, m: dict, kanji_ref: dict
) -> list[genanki.Note]:
    """New-note-type pronunciation cards so existing practice note types stay unchanged."""
    notes: list[genanki.Note] = []
    for item in data.get("kanji", []):
        if item.get("status") == "missing":
            continue
        onkun = item.get("on_kun")
        if not onkun and item["glyph"] in kanji_ref:
            onkun = refs.format_onkun(kanji_ref[item["glyph"]])
        notes.append(genanki.Note(
            model=m["pronunciation_kanji"],
            fields=[
                item["glyph"], item["meaning"], item["reading"],
                refs.kana_to_romaji(item["reading"]),
                item.get("mnemonic_reading", ""), onkun or "", str(level),
            ],
            tags=[f"level-{level:02d}", "kind-kanji", "practice"],
            guid=f"l{level:02d}|practice-pronunciation|kanji|{item['key']}",
        ))
    for item in data.get("vocabulary", []):
        if item.get("status") == "missing" or item.get("kana_only"):
            continue
        notes.append(genanki.Note(
            model=m["pronunciation_vocab"],
            fields=[
                item["word"], item["reading"], item["meaning"],
                refs.kana_to_romaji(item["reading"]),
                " · ".join(item.get("kanji", [])), str(level),
            ],
            tags=[f"level-{level:02d}", "kind-vocabulary", "practice"],
            guid=f"l{level:02d}|practice-pronunciation|vocab|{item['key']}",
        ))
    return notes


def alternate_variants(
    base_bucket: dict[str, list[genanki.Note]], extra_bucket: dict[str, list[genanki.Note]]
) -> dict[str, list[genanki.Note]]:
    combined: dict[str, list[genanki.Note]] = {}
    for kind in ("radicals", "kanji", "vocabulary"):
        base, extra = base_bucket[kind], extra_bucket[kind]
        merged: list[genanki.Note] = []
        for idx in range(max(len(base), len(extra))):
            if idx < len(base):
                merged.append(base[idx])
            if idx < len(extra):
                merged.append(extra[idx])
        combined[kind] = merged
    return combined


def bucket_notes(notes: list[genanki.Note]) -> dict[str, list[genanki.Note]]:
    bucket: dict[str, list[genanki.Note]] = {"radicals": [], "kanji": [], "vocabulary": []}
    for note in notes:
        tag = next(t for t in note.tags if t.startswith("kind-"))[5:]
        bucket["radicals" if tag == "radical" else tag].append(note)
    return bucket


def cards_in_bucket(bucket: dict[str, list[genanki.Note]], *, practice: bool = False) -> int:
    rad, kan, voc = bucket["radicals"], bucket["kanji"], bucket["vocabulary"]
    per_item = 3 if practice else 2
    return len(rad) + per_item * len(kan) + per_item * sum(1 for v in voc if "kana-only" not in v.tags) \
        + sum(1 for v in voc if "kana-only" in v.tags)


def interleave_notes(bucket: dict[str, list[genanki.Note]]) -> list[genanki.Note]:
    """Round-robin radicals, kanji, vocabulary so mixed practice sessions see all types."""
    out: list[genanki.Note] = []
    index = 0
    while True:
        added = False
        for kind in ("radicals", "kanji", "vocabulary"):
            items = bucket[kind]
            if index < len(items):
                out.append(items[index])
                added = True
        if not added:
            break
        index += 1
    return out


def build(levels: list[int], out_path: Path) -> dict:
    started = time.perf_counter()
    m = models.build_models()
    kanji_ref = refs.load_kanjidic() if refs.KANJIDIC_GZ.exists() else {}
    decks = make_decks()
    parent = decks["root"]

    summary = {"levels": {}, "notes": 0, "cards": 0, "gaps": []}
    for level in levels:
        data = load_level(level)
        if data is None:
            raise SystemExit(f"No data file for Level {level}: {DATA / f'level-{level:02d}.json'}")
        regular_notes = notes_for_level(level, data, m, kanji_ref, practice=False)
        practice_notes = notes_for_level(level, data, m, kanji_ref, practice=True)
        pronunciation_notes = pronunciation_notes_for_level(level, data, m, kanji_ref)
        bucket = bucket_notes(regular_notes)
        for kind, kind_notes in bucket.items():
            deck = decks[(level, kind)]
            for note in kind_notes:
                deck.add_note(note)
        practice_bucket = bucket_notes(practice_notes)
        pronunciation_bucket = bucket_notes(pronunciation_notes)
        combined_practice = alternate_variants(practice_bucket, pronunciation_bucket)
        practice_deck = decks[(level, "practice")]
        for note in interleave_notes(combined_practice):
            practice_deck.add_note(note)
        rad, kan, voc = bucket["radicals"], bucket["kanji"], bucket["vocabulary"]
        learning_cards = cards_in_bucket(bucket)
        practice_cards = cards_in_bucket(practice_bucket) + len(pronunciation_notes)
        notes = len(regular_notes) + len(practice_notes) + len(pronunciation_notes)
        cards = learning_cards + practice_cards
        gaps = {
            kind: sum(1 for i in data.get(kind, []) if i.get("status") == "missing")
            for kind in models.LEVEL_KINDS
        }
        for kind, count in gaps.items():
            if count:
                summary["gaps"].append(f"Level {level} {kind}: {count} missing (not built)")
        summary["levels"][level] = {
            "notes": notes, "cards": cards,
            "learning_notes": len(regular_notes), "learning_cards": learning_cards,
            "practice_notes": len(practice_notes) + len(pronunciation_notes),
            "practice_cards": practice_cards,
            "radicals": len(rad), "kanji": len(kan), "vocabulary": len(voc), "gaps": gaps,
        }
        summary["notes"] += notes
        summary["cards"] += cards

    all_decks = [parent]
    for level in ALL_LEVELS:
        all_decks.append(decks[level])
        all_decks.extend(decks[(level, kind)] for kind in models.LEVEL_DECKS)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    media_files = sorted((ROOT / "assets" / "media").glob("*.png"))
    package = genanki.Package(all_decks, media_files=[str(path) for path in media_files])
    package.write_to_file(str(out_path))
    summary["seconds"] = round(time.perf_counter() - started, 2)
    summary["bytes"] = out_path.stat().st_size
    summary["out"] = str(out_path)
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--level", type=int, action="append", help="Level to include (repeatable)")
    parser.add_argument("--all", action="store_true", help="Include every available level (default)")
    parser.add_argument("--out", type=Path, default=DIST / "wanikani-style.apkg")
    args = parser.parse_args()

    if args.level and not args.all:
        levels = sorted(set(args.level))
    else:
        levels = [lv for lv in ALL_LEVELS if (DATA / f"level-{lv:02d}.json").exists()]
    if not levels:
        raise SystemExit("No level data found in data/")

    summary = build(levels, args.out)
    for level, s in summary["levels"].items():
        print(
            f"Level {level}: {s['learning_notes']} learning notes / {s['learning_cards']} cards + "
            f"{s['practice_notes']} practice notes / {s['practice_cards']} practice cards = "
            f"{s['notes']} notes, {s['cards']} cards "
            f"({s['radicals']} radicals, {s['kanji']} kanji, {s['vocabulary']} vocabulary)"
        )
    for gap in summary["gaps"]:
        print(f"  GAP: {gap}")
    size_mb = summary["bytes"] / (1024 * 1024)
    print(f"Built {summary['out']} in {summary['seconds']}s ({size_mb:.2f} MB), "
          f"{summary['notes']} notes, {summary['cards']} cards")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
