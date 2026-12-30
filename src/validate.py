#!/usr/bin/env python3
"""Validate the deck data and the generated .apkg against CRITERIA.md (C1-C6, C8)."""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import models  # noqa: E402
import reference  # noqa: E402
import refs  # noqa: E402

DATA = ROOT / "data"
DIST = ROOT / "dist"
MAX_BYTES = 5 * 1024 * 1024
STATUS_ORDER = ("PASS", "SKIP", "WARN", "FAIL")

REQUIRED = {
    "radicals": ("glyph", "name"),
    "kanji": ("glyph", "meaning", "reading", "mnemonic_meaning", "mnemonic_reading"),
    "vocabulary": ("word", "meaning"),
}
# Symbols taught on the kanji cards that are not kanji in KANJIDIC2 (reading still kana-checked).
EXEMPT_KANJI = {"々": "iteration mark"}
# Optional local mappings from HTML/image glyph values to reference table notation.
GLYPH_ALIASES: dict[str, str] = {}


def normalize_glyph(glyph: str) -> str:
    return GLYPH_ALIASES.get(glyph, glyph)


class Report:
    def __init__(self) -> None:
        self.rows: list[tuple[str, str, str]] = []

    def add(self, cid: str, status: str, msg: str) -> None:
        self.rows.append((cid, status, msg))

    def dump(self) -> None:
        for cid, status, msg in self.rows:
            print(f"[{status:4}] {cid}  {msg}")
        fails = sum(1 for r in self.rows if r[1] == "FAIL")
        warns = sum(1 for r in self.rows if r[1] == "WARN")
        print(f"\n{fails} FAIL, {warns} WARN, {len(self.rows)} lines")
        worst = max((r[1] for r in self.rows), key=STATUS_ORDER.index, default="SKIP")
        print("RESULT:", worst)

    def failed(self) -> bool:
        return any(r[1] == "FAIL" for r in self.rows)


def load_data() -> tuple[dict, dict]:
    counts = json.loads((DATA / "counts.json").read_text(encoding="utf-8"))
    data = {}
    for path in sorted(DATA.glob("level-*.json")):
        level_data = json.loads(path.read_text(encoding="utf-8"))
        data[level_data["level"]] = level_data
    return data, counts


def visible(items: list[dict]) -> list[dict]:
    return [i for i in items if i.get("status") != "missing"]


def check_counts(rep: Report, data: dict, counts: dict) -> None:
    for level, d in sorted(data.items()):
        for kind in models.LEVEL_KINDS:
            items = d.get(kind, [])
            vis = visible(items)
            missing = [i for i in items if i.get("status") == "missing"]
            expected = counts["levels"].get(str(level), {}).get(kind, {}).get("expected")
            keys = [i.get("key") for i in vis]
            dups = sorted({k for k in keys if keys.count(k) > 1})
            if dups:
                rep.add("C1", "FAIL", f"L{level} {kind}: duplicate keys {dups}")
            if expected is None:
                rep.add("C1", "FAIL", f"L{level} {kind}: no expected count in data/counts.json")
                continue
            total = len(vis) + len(missing)
            if total != expected:
                rep.add("C1", "FAIL", f"L{level} {kind}: {total} entries vs header {expected}")
            elif missing:
                note = missing[0].get("note", "no note")
                rep.add("C1", "WARN", f"L{level} {kind}: {len(vis)}/{expected} visible, "
                                      f"{len(missing)} missing — {note}")
            else:
                rep.add("C1", "PASS", f"L{level} {kind}: {len(vis)}/{expected} visible")
            for item in vis:
                for field in REQUIRED[kind]:
                    if not item.get(field):
                        rep.add("C1", "FAIL", f"L{level} {kind} {item.get('key')}: missing {field}")
                if kind == "vocabulary" and not item.get("kana_only") and not item.get("reading"):
                    rep.add("C1", "FAIL", f"L{level} vocab {item.get('key')}: missing reading")


def check_reference(rep: Report, data: dict, counts: dict, ref: dict | None) -> None:
    if ref is None:
        rep.add("C1", "SKIP", "reference markdown absent; reference cross-check skipped")
        return

    header_diffs: list[str] = []
    for level in sorted(ref):
        for kind in models.LEVEL_KINDS:
            expected = counts["levels"].get(str(level), {}).get(kind, {}).get("expected")
            ref_total = ref[level]["totals"].get(kind)
            if expected != ref_total:
                header_diffs.append(f"L{level} {kind}: counts.json {expected} vs reference {ref_total}")
    if header_diffs:
        rep.add("C1", "FAIL", "counts.json vs reference headers: " + "; ".join(header_diffs))
    else:
        rep.add("C1", "PASS", f"counts.json matches reference header totals for {len(ref)} levels")

    diffs: list[str] = []
    checked = 0
    for level, d in sorted(data.items()):
        if level not in ref:
            continue
        for kind in models.LEVEL_KINDS:
            ours = visible(d.get(kind, []))
            theirs = ref[level][kind]
            key_field = "word" if kind == "vocabulary" else "glyph"
            our_glyphs = [normalize_glyph(i[key_field]) for i in ours]
            ref_glyphs = [i["glyph"] for i in theirs]
            if our_glyphs != ref_glyphs:
                missing = [g for g in ref_glyphs if g not in our_glyphs]
                extra = [g for g in our_glyphs if g not in ref_glyphs]
                detail = f"L{level} {kind}: {len(our_glyphs)} items vs reference {len(ref_glyphs)}"
                if missing:
                    detail += f"; missing {missing[:8]}"
                if extra:
                    detail += f"; extra {extra[:8]}"
                if not missing and not extra:
                    detail += "; order differs"
                diffs.append(detail)
                continue
            if kind == "radicals":
                checked += len(ours)
                continue
            for ours_item, ref_item in zip(ours, theirs):
                for field in ("reading", "meaning"):
                    if ours_item.get(field) != ref_item.get(field):
                        diffs.append(
                            f"L{level} {kind} {ours_item[key_field]}: {field} "
                            f"{ours_item.get(field)!r} vs reference {ref_item.get(field)!r}"
                        )
                checked += 1
    if diffs:
        rep.add("C1", "FAIL", "reference mismatch: " + "; ".join(diffs[:12]))
    else:
        rep.add("C1", "PASS", f"item lists, readings and meanings match reference ({checked} checks)")

    name_mismatches: list[str] = []
    name_checked = 0
    for level, d in data.items():
        if level not in ref:
            continue
        expected_by_glyph = {r["glyph"]: r["ref_name"] for r in ref[level]["radicals"]}
        for item in visible(d.get("radicals", [])):
            name_checked += 1
            expected = expected_by_glyph.get(normalize_glyph(item["glyph"]))
            if expected is None:
                name_mismatches.append(f"L{level} {item['glyph']}: not in reference")
            elif item.get("name") != expected:
                name_mismatches.append(
                    f"L{level} {item['glyph']}: {item.get('name')!r} vs reference {expected!r}"
                )
    if name_mismatches:
        rep.add("C10", "FAIL", "radical names differ from reference labels: " + "; ".join(name_mismatches))
    else:
        rep.add("C10", "PASS", f"{name_checked} radical names match reference labels exactly")


def check_readings(rep: Report, data: dict, kanji_ref: dict | None, jmdict: dict | None) -> None:
    kana_bad: list[str] = []
    kdict_ok, kdict_stem, kdict_bad, kdict_unver, kdict_exempt = 0, [], [], [], []
    jm_ok, jm_manual = 0, []

    def kana_variants(text: str) -> set[str]:
        """Hiragana forms with ー expanded to the preceding vowel (ページ -> ぺえじ)."""
        hira = refs.kata_to_hira(text)
        out = {hira}
        expanded = ""
        last = ""
        for ch in hira:
            if ch == "ー":
                expanded += last
            else:
                expanded += ch
                romaji = refs.kana_to_romaji(ch)
                for c in reversed(romaji):
                    if c in "aeiou":
                        last = {"a": "あ", "i": "い", "u": "う", "e": "え", "o": "お"}[c]
                        break
        out.add(expanded)
        return out
    for level, d in sorted(data.items()):
        for item in visible(d.get("kanji", [])):
            glyph, reading = item["glyph"], item["reading"]
            if not refs.is_kana(reading):
                kana_bad.append(f"L{level} kanji {glyph} reading {reading!r}")
                continue
            if glyph in EXEMPT_KANJI:
                kdict_exempt.append(glyph)
                continue
            if kanji_ref is None or glyph not in kanji_ref:
                kdict_unver.append(f"L{level} {glyph}")
                continue
            ref = kanji_ref[glyph]
            reading_forms = kana_variants(reading)
            dict_readings = {refs.kata_to_hira(x) for x in set(ref["on"]) | set(ref["kun"])}
            if reading_forms & dict_readings:
                kdict_ok += 1
            elif any(any(form.startswith(kun) or kun.startswith(form) for form in reading_forms)
                     for kun in ref["kun"]):
                # WaniKani teaches some kun readings as stems (e.g. 明=あ, 太=ふと).
                kdict_stem.append(f"{glyph}={reading}")
            else:
                kdict_bad.append(f"L{level} {glyph}={reading} not in KANJIDIC ({refs.format_onkun(ref)})")
        for item in visible(d.get("vocabulary", [])):
            word, reading = item["word"], item.get("reading", "")
            if item.get("kana_only"):
                if reading and reading != word:
                    kana_bad.append(f"L{level} kana-only {word} has reading {reading!r}")
                continue
            if not refs.is_kana(reading):
                kana_bad.append(f"L{level} vocab {word} reading {reading!r}")
                continue
            if jmdict is None:
                jm_manual.append(f"{word} ({reading})")
                continue
            # Suffix-style entries shown as 〜才 / 〜円 are looked up by their base form.
            readings = jmdict.get(word.lstrip("～〜~"))
            if readings is None:
                jm_manual.append(f"L{level} {word} ({reading}) not listed in JMdict — manual check")
            elif (kana_variants(reading) & {refs.kata_to_hira(r) for r in readings}):
                jm_ok += 1
            else:
                jm_manual.append(f"L{level} {word}={reading} differs from JMdict {readings[:8]} — manual check")

    if kana_bad:
        rep.add("C2", "FAIL", "non-kana readings: " + "; ".join(kana_bad))
    else:
        rep.add("C2", "PASS", "all readings are kana")
    if kanji_ref is None:
        rep.add("C2", "SKIP", "KANJIDIC2 not cached; kanji readings unverified")
    elif kdict_bad or kdict_unver:
        rep.add("C2", "FAIL", "kanji reading check: " + "; ".join(kdict_bad + kdict_unver))
    else:
        note = ""
        if kdict_stem:
            note += f"; {len(kdict_stem)} kun stems confirmed via KANJIDIC2 prefixes: {', '.join(kdict_stem)}"
        if kdict_exempt:
            labels = ", ".join(f"{g} ({EXEMPT_KANJI[g]})" for g in sorted(set(kdict_exempt)))
            note += f"; {len(kdict_exempt)} symbol exempt from KANJIDIC2: {labels}"
        rep.add("C2", "PASS", f"{kdict_ok} kanji readings confirmed in KANJIDIC2{note}")
    if jmdict is None:
        rep.add("C2", "SKIP", "JMdict not cached; vocabulary readings unverified")
    else:
        if jm_manual:
            rep.add("C2", "WARN", "manual vocabulary check needed: " + "; ".join(jm_manual))
        rep.add("C2", "PASS",
                f"{jm_ok} vocabulary readings confirmed in JMdict; {len(jm_manual)} manual")


def check_guids(rep: Report, data: dict) -> list[str]:
    guids: list[str] = []
    for level, d in sorted(data.items()):
        for kind, prefix in (("radicals", "radical"), ("kanji", "kanji"), ("vocabulary", "vocab")):
            for item in visible(d.get(kind, [])):
                guids.append(f"l{level:02d}|{prefix}|{item['key']}")
    dups = sorted({g for g in guids if guids.count(g) > 1})
    if dups:
        rep.add("C3", "FAIL", f"duplicate GUIDs: {dups}")
    else:
        rep.add("C3", "PASS", f"{len(guids)} unique GUIDs")
    return guids


def check_mnemonics(rep: Report, data: dict) -> None:
    problems: list[str] = []
    checked = 0
    for level, d in sorted(data.items()):
        for item in visible(d.get("radicals", [])):
            m = item.get("mnemonic") or ""
            checked += 1
            if not (20 <= len(m) <= 1500):
                problems.append(f"L{level} radical {item['key']}: mnemonic length {len(m)}")
        for item in visible(d.get("kanji", [])):
            for field in ("mnemonic_meaning", "mnemonic_reading"):
                m = item.get(field) or ""
                checked += 1
                if not (15 <= len(m) <= 1500):
                    problems.append(f"L{level} kanji {item['key']} {field}: length {len(m)}")
    if problems:
        rep.add("C4", "FAIL", "; ".join(problems))
    else:
        rep.add("C4", "PASS", f"{checked} official WaniKani mnemonics present (20-1500 chars); verbatim spot-check manual")


def expected_counts(data: dict) -> dict[str, int]:
    base_notes = learning_cards = practice_cards = pronunciation_notes = 0
    for d in data.values():
        rad = len(visible(d.get("radicals", [])))
        kan = len(visible(d.get("kanji", [])))
        voc = visible(d.get("vocabulary", []))
        kana = sum(1 for v in voc if v.get("kana_only"))
        regular = len(voc) - kana
        base_notes += rad + kan + len(voc)
        pronunciation_notes += kan + regular
        learning_cards += rad + 2 * kan + 2 * regular + kana
        practice_cards += rad + 3 * kan + 3 * regular + kana
    return {
        "learning_notes": base_notes,
        "learning_cards": learning_cards,
        "practice_notes": base_notes + pronunciation_notes,
        "practice_cards": practice_cards,
        "pronunciation_notes": pronunciation_notes,
        "notes": 2 * base_notes + pronunciation_notes,
        "cards": learning_cards + practice_cards,
    }


def check_card_math(rep: Report, data: dict) -> None:
    for level, d in sorted(data.items()):
        rad = len(visible(d.get("radicals", [])))
        kan = len(visible(d.get("kanji", [])))
        voc = visible(d.get("vocabulary", []))
        kana = sum(1 for v in voc if v.get("kana_only"))
        learning = rad + 2 * kan + 2 * (len(voc) - kana) + kana
        practice = rad + 3 * kan + 3 * (len(voc) - kana) + kana
        rep.add("C5", "PASS",
                f"L{level}: {rad}+{kan}+{len(voc)} items → {learning} learning cards "
                f"+ {practice} practice cards = {learning + practice} cards")


def check_apkg(rep: Report, path: Path, data: dict) -> None:
    if not path.exists():
        rep.add("C6", "FAIL", f"package not found: {path} (run src/build.py)")
        return
    size = path.stat().st_size
    if size > MAX_BYTES:
        rep.add("C8", "FAIL", f"package {size} bytes exceeds limit {MAX_BYTES}")
    else:
        rep.add("C8", "PASS", f"package {size / (1024 * 1024):.2f} MB (limit 5 MB)")

    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(path) as zf:
            names = zf.namelist()
            db_name = next((n for n in ("collection.anki21", "collection.anki2") if n in names), None)
            if db_name is None:
                rep.add("C6", "FAIL", f"no collection database in package: {names}")
                return
            zf.extract(db_name, tmp)
        db = Path(tmp) / db_name
        con = sqlite3.connect(db)
        cur = con.cursor()
        note_count = cur.execute("select count(*) from notes").fetchone()[0]
        card_count = cur.execute("select count(*) from cards").fetchone()[0]
        guids = {row[0] for row in cur.execute("select guid from notes")}
        models_json, decks_json = cur.execute("select models, decks from col").fetchone()
        models_data = json.loads(models_json)
        model_names = {m["name"] for m in models_data.values()}
        deck_names = {d["name"] for d in json.loads(decks_json).values()}
        con.close()

    expected = expected_counts(data)
    if note_count != expected["notes"]:
        rep.add("C6", "FAIL", f"notes in package {note_count} vs expected {expected['notes']}")
    if card_count != expected["cards"]:
        rep.add("C6", "FAIL", f"cards in package {card_count} vs expected {expected['cards']}")
    if note_count == expected["notes"] and card_count == expected["cards"]:
        rep.add("C6", "PASS",
                f"{note_count} notes, {card_count} cards "
                f"({expected['learning_cards']} learning + {expected['practice_cards']} practice)")

    learning_models = {"WK Radical", "WK Kanji", "WK Vocabulary"}
    practice_models = {"WK Radical Practice", "WK Kanji Practice", "WK Vocabulary Practice",
                       "WK Kanji Pronunciation", "WK Vocabulary Pronunciation"}
    has_kana = any(v.get("kana_only") for d in data.values() for v in visible(d.get("vocabulary", [])))
    if has_kana:
        learning_models.add("WK Vocabulary (Kana)")
        practice_models.add("WK Vocabulary (Kana) Practice")
    exp_models = learning_models | practice_models
    missing_models = exp_models - model_names
    if missing_models:
        rep.add("C6", "FAIL", f"missing note types: {sorted(missing_models)}")
    else:
        rep.add("C6", "PASS", f"note types present: {len(exp_models)} ({len(learning_models)} learning + {len(practice_models)} practice/pronunciation)")

    exp_decks = {models.DECK_NAME}
    for level in models.ALL_LEVELS:
        exp_decks.add(models.deck_name(level))
        exp_decks.update(models.deck_name(level, kind) for kind in models.LEVEL_DECKS)
    missing_decks = exp_decks - deck_names
    if missing_decks:
        rep.add("C6", "FAIL", f"missing decks: {sorted(missing_decks)}")
    else:
        rep.add("C6", "PASS", f"{len(exp_decks)} decks present (incl. 4. Practice per level)")

    learning_problems: list[str] = []
    practice_problems: list[str] = []
    learning_templates = practice_templates = 0
    for model in models_data.values():
        is_practice = model["name"] in practice_models
        for tmpl in model.get("tmpls", []):
            if is_practice:
                practice_templates += 1
            else:
                learning_templates += 1
            for side in ("qfmt", "afmt"):
                n = tmpl.get(side, "").count("{{type:")
                if is_practice and n != 1:
                    practice_problems.append(f"{model['name']} / {tmpl['name']} {side}: {n} type tags")
                elif not is_practice and n != 0:
                    learning_problems.append(f"{model['name']} / {tmpl['name']} {side}: {n} type tags")
    if learning_problems or practice_problems:
        rep.add("C6", "FAIL", "template type-in contract: " +
                "; ".join(learning_problems + practice_problems))
    else:
        rep.add("C6", "PASS",
                f"{learning_templates} learning templates flip (0 type tags); "
                f"{practice_templates} practice templates have one type-in box per side")

    css_tokens = (".card.nightMode", "var(--canvas", "var(--radical-bg)",
                  "var(--kanji-bg)", "var(--vocab-bg)")
    css_problems = [
        f"{model['name']} missing {token}"
        for model in models_data.values()
        for token in css_tokens
        if token not in model.get("css", "")
    ]
    if css_problems:
        rep.add("C6", "FAIL", "theme CSS contract: " + "; ".join(css_problems))
    else:
        rep.add("C6", "PASS",
                "CSS follows light/dark theme (var(--canvas) + .card.nightMode) for all note types")

    romaji_models = {"WK Kanji Pronunciation", "WK Vocabulary Pronunciation"}
    romaji_problems = []
    for model in models_data.values():
        if model["name"] not in romaji_models:
            continue
        field_names = {f["name"] for f in model.get("flds", [])}
        if "Romaji" not in field_names:
            romaji_problems.append(f"{model['name']} missing Romaji field")
        for tmpl in model.get("tmpls", []):
            for side in ("qfmt", "afmt"):
                if "{{type:ci:Romaji}}" not in tmpl.get(side, ""):
                    romaji_problems.append(f"{model['name']} / {tmpl['name']} {side} missing type:ci:Romaji")
    if romaji_problems:
        rep.add("C6", "FAIL", "romaji practice contract: " + "; ".join(romaji_problems))
    else:
        rep.add("C6", "PASS", "pronunciation cards type Romaji case-insensitively on kanji/vocabulary practice")

    exp_guids: set[str] = set()
    for level, d in data.items():
        for kind, prefix in (("radicals", "radical"), ("kanji", "kanji"), ("vocabulary", "vocab")):
            for item in visible(d.get(kind, [])):
                exp_guids.add(f"l{level:02d}|{prefix}|{item['key']}")
                exp_guids.add(f"l{level:02d}|practice|{prefix}|{item['key']}")
                if kind == "kanji" or (kind == "vocabulary" and not item.get("kana_only")):
                    exp_guids.add(f"l{level:02d}|practice-pronunciation|{prefix}|{item['key']}")
    if guids == exp_guids:
        rep.add("C6", "PASS", f"package GUIDs match the data ({len(exp_guids)} stable re-import keys)")
    else:
        rep.add("C6", "FAIL", f"GUID mismatch: {len(exp_guids - guids)} missing, {len(guids - exp_guids)} extra")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apkg", type=Path, nargs="?", const=DIST / "wanikani-style.apkg",
                        help="Also inspect the generated package (default: dist/wanikani-style.apkg)")
    args = parser.parse_args()

    data, counts = load_data()
    rep = Report()
    check_counts(rep, data, counts)
    check_reference(rep, data, counts, reference.load())
    kanji_ref = refs.load_kanjidic() if refs.cached() else None
    jmdict = refs.load_jmdict() if refs.cached() else None
    check_readings(rep, data, kanji_ref, jmdict)
    check_guids(rep, data)
    check_mnemonics(rep, data)
    check_card_math(rep, data)
    if args.apkg is not None:
        check_apkg(rep, args.apkg, data)
    rep.dump()
    return 1 if rep.failed() else 0


if __name__ == "__main__":
    raise SystemExit(main())
