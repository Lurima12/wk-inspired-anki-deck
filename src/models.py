"""Note types, card templates, and styling for the WaniKani-style deck.

Learning cards (radicals, kanji, vocabulary) are flip cards: front prompt, answer and
mnemonic on the back. Each level also has a `4. Practice` subdeck with type-in copies of
the level's cards: the answer/name/reading is typed in an input box and checked on the
back (`{{type:...}}`). Meanings/names compare case-insensitively; kana readings compare
exactly (no diacritic folding, so dakuten matter).

IDs here are permanent: changing them on an existing collection creates duplicate
note types and breaks in-place updates.
"""

from __future__ import annotations

import genanki

DECK_PARENT_ID = 2050010000
MODEL_RADICAL_ID = 2050010101
MODEL_KANJI_ID = 2050010102
MODEL_VOCAB_ID = 2050010103
MODEL_VOCAB_KANA_ID = 2050010104
MODEL_PRACTICE_RADICAL_ID = 2050010201
MODEL_PRACTICE_KANJI_ID = 2050010202
MODEL_PRACTICE_VOCAB_ID = 2050010203
MODEL_PRACTICE_VOCAB_KANA_ID = 2050010204
MODEL_PRONUNCIATION_KANJI_ID = 2050010301
MODEL_PRONUNCIATION_VOCAB_ID = 2050010302

DECK_NAME = "WaniKani Style Inspired Deck (Level 1 - 10)"
ALL_LEVELS = tuple(range(1, 11))
LEVEL_KINDS = ("radicals", "kanji", "vocabulary")
LEVEL_DECKS = ("radicals", "kanji", "vocabulary", "practice")

BASE_CSS = """
.card {
  --panel: #ffffff;
  --panel-fg: #1f2937;
  --panel-border: #e2e8f0;
  --muted: #475569;
  --muted-strong: #334155;
  --reading-color: #92400e;
  --input-bg: #ffffff;
  --input-fg: #0f172a;
  --input-border: #94a3b8;
  --input-focus: #2563eb;
  --code-bg: #f8fafc;
  --rule: #cbd5e1;
  --radical-bg: #e0f2fe;
  --radical-border: #7dd3fc;
  --radical-accent: #0284c7;
  --radical-badge: #075985;
  --kanji-bg: #fce7f3;
  --kanji-border: #f9a8d4;
  --kanji-accent: #db2777;
  --kanji-badge: #9d174d;
  --vocab-bg: #f3e8ff;
  --vocab-border: #d8b4fe;
  --vocab-accent: #9333ea;
  --vocab-badge: #6b21a8;
  font-family: "Noto Sans JP", "Hiragino Sans", "Yu Gothic", "Noto Sans CJK JP", sans-serif;
  background-color: var(--canvas, #f5f5f5);
  color: var(--fg, #0f172a);
  text-align: center;
  font-size: 20px;
  line-height: 1.5;
  margin: 0;
  padding: 28px 16px 40px;
}
.card.nightMode {
  --panel: #1f1f1f;
  --panel-fg: #e5e5e5;
  --panel-border: #3a3a3a;
  --muted: #a3a3a3;
  --muted-strong: #bdbdbd;
  --reading-color: #facc15;
  --input-bg: #1f1f1f;
  --input-fg: #f5f5f5;
  --input-border: #525252;
  --input-focus: #9a9a9a;
  --code-bg: #1f1f1f;
  --rule: #2e2e2e;
  --radical-bg: #0b2a40;
  --radical-border: #1d6fa5;
  --radical-accent: #00a3ff;
  --radical-badge: #4db8ff;
  --kanji-bg: #3a1024;
  --kanji-border: #a3265f;
  --kanji-accent: #ff2f92;
  --kanji-badge: #ff5fae;
  --vocab-bg: #241238;
  --vocab-border: #6b35b0;
  --vocab-accent: #a855f7;
  --vocab-badge: #c084fc;
  background-color: var(--canvas, #2c2c2c);
  color: var(--fg, #f5f5f5);
}
.wrap {
  max-width: 560px; margin: 0 auto; border: 1px solid var(--panel-border); border-top-width: 5px;
  border-radius: 14px; padding: 20px 16px 26px;
}
.wrap.radical { background: var(--radical-bg); border-color: var(--radical-border); border-top-color: var(--radical-accent); }
.wrap.kanji { background: var(--kanji-bg); border-color: var(--kanji-border); border-top-color: var(--kanji-accent); }
.wrap.vocab { background: var(--vocab-bg); border-color: var(--vocab-border); border-top-color: var(--vocab-accent); }
.badge {
  display: inline-block; font-size: 13px; letter-spacing: .08em; text-transform: uppercase;
  border: 1px solid var(--panel-border); border-radius: 999px; padding: 4px 12px; margin-bottom: 22px;
  color: var(--muted-strong);
}
.radical .badge { color: var(--radical-badge); border-color: var(--radical-border); }
.kanji .badge { color: var(--kanji-badge); border-color: var(--kanji-border); }
.vocab .badge { color: var(--vocab-badge); border-color: var(--vocab-border); }
.glyph { font-size: 96px; line-height: 1.1; margin: 4px 0 20px; }
.glyph.small { font-size: 64px; margin: 0 0 6px; }
.glyph img { width: 96px; height: 96px; object-fit: contain; vertical-align: middle; }
.glyph.small img { width: 64px; height: 64px; }
.card.nightMode .glyph img { filter: invert(1); }
.word { font-size: 64px; line-height: 1.2; font-weight: 600; margin: 4px 0 20px; }
.prompt { color: var(--muted); font-size: 18px; letter-spacing: .04em; }
.answer { font-size: 38px; font-weight: 700; margin: 6px 0 14px; }
.reading { font-size: 46px; font-weight: 700; margin: 6px 0 14px; color: var(--reading-color); }
.secondary { font-size: 22px; color: var(--muted-strong); margin: 4px 0 10px; }
.mnemonic {
  text-align: left; background: var(--panel); border-left: 4px solid var(--panel-border); border-radius: 8px;
  padding: 14px 16px; font-size: 18px; line-height: 1.55; color: var(--panel-fg); margin: 16px 0;
  white-space: pre-wrap;
}
.radical .mnemonic { border-left-color: var(--radical-accent); }
.kanji .mnemonic { border-left-color: var(--kanji-accent); }
.vocab .mnemonic { border-left-color: var(--vocab-accent); }
.ref { font-size: 15px; color: var(--muted); margin-top: 14px; line-height: 1.6; }
.ref-label {
  display: block; font-size: 11px; letter-spacing: .1em; text-transform: uppercase;
  color: var(--muted-strong); margin-bottom: 2px;
}
hr#answer { border: none; border-top: 1px solid var(--rule); margin: 22px auto; max-width: 220px; }
@media (max-width: 480px) {
  .glyph { font-size: 72px; }
  .glyph.small { font-size: 52px; }
  .word { font-size: 48px; }
  .answer { font-size: 30px; }
  .reading { font-size: 36px; }
  .mnemonic { font-size: 17px; }
}
""".strip()

TYPE_CSS = """
#typeans {
  box-sizing: border-box;
  max-width: 360px;
  width: 100%;
  margin: 10px auto 16px;
  text-align: center;
}
input#typeans {
  display: block;
  font-family: inherit;
  font-size: 32px !important;
  line-height: 1.3;
  padding: 10px 12px;
  color: var(--input-fg);
  background: var(--input-bg);
  border: 1px solid var(--input-border);
  border-radius: 10px;
  caret-color: var(--input-fg);
}
input#typeans:focus { border-color: var(--input-focus); outline: none; }
code#typeans {
  display: inline-block;
  font-family: "Noto Sans JP", "Hiragino Sans", "Yu Gothic", ui-monospace, monospace;
  font-size: 28px;
  line-height: 1.45;
  padding: 8px 14px;
  border-radius: 8px;
  background: var(--code-bg);
  color: var(--input-fg);
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}
.typeGood { color: #052e16; background: #86efac; }
.typeBad { color: #450a0a; background: #fca5a5; }
.typeMissed { color: #1f1200; background: #fde68a; }
@media (max-width: 480px) {
  input#typeans { font-size: 26px !important; }
  code#typeans { font-size: 22px; }
}
""".strip()

CSS = BASE_CSS + "\n" + TYPE_CSS
PRACTICE_CSS = CSS

# Learning cards: flip cards (answer + mnemonic on the back only).
RADICAL_FRONT = """
<div class="wrap radical">
  <div class="badge">Radical &middot; Level {{Level}}</div>
  <div class="glyph">{{Glyph}}</div>
  <div class="prompt">What is this radical called?</div>
</div>
""".strip()

RADICAL_BACK = """
<div class="wrap radical">
  <div class="badge">Radical &middot; Level {{Level}}</div>
  <div class="glyph small">{{Glyph}}</div>
  <div class="answer">{{Name}}</div>
  <div class="mnemonic">{{Mnemonic}}</div>
  {{#UsedIn}}<div class="ref"><span class="ref-label">Used in</span>{{UsedIn}}</div>{{/UsedIn}}
</div>
""".strip()

KANJI_MEANING_FRONT = """
<div class="wrap kanji">
  <div class="badge">Kanji &middot; Level {{Level}}</div>
  <div class="glyph">{{Glyph}}</div>
  <div class="prompt">Meaning?</div>
</div>
""".strip()

KANJI_MEANING_BACK = """
<div class="wrap kanji">
  <div class="badge">Kanji &middot; Level {{Level}}</div>
  <div class="glyph small">{{Glyph}}</div>
  <div class="answer">{{Meaning}}</div>
  <div class="mnemonic">{{MnemonicMeaning}}</div>
  {{#Components}}<div class="ref"><span class="ref-label">Radicals</span>{{Components}}</div>{{/Components}}
  {{#OnKun}}<div class="ref"><span class="ref-label">Readings</span>{{OnKun}}</div>{{/OnKun}}
</div>
""".strip()

KANJI_READING_FRONT = """
<div class="wrap kanji">
  <div class="badge">Kanji &middot; Level {{Level}}</div>
  <div class="glyph">{{Glyph}}</div>
  <div class="prompt">Reading?</div>
</div>
""".strip()

KANJI_READING_BACK = """
<div class="wrap kanji">
  <div class="badge">Kanji &middot; Level {{Level}}</div>
  <div class="glyph small">{{Glyph}}</div>
  <div class="reading">{{Reading}}</div>
  <div class="mnemonic">{{MnemonicReading}}</div>
  {{#OnKun}}<div class="ref"><span class="ref-label">Readings</span>{{OnKun}}</div>{{/OnKun}}
</div>
""".strip()

VOCAB_MEANING_FRONT = """
<div class="wrap vocab">
  <div class="badge">Vocabulary &middot; Level {{Level}}</div>
  <div class="word">{{Word}}</div>
  <div class="prompt">Meaning?</div>
</div>
""".strip()

VOCAB_MEANING_BACK = """
<div class="wrap vocab">
  <div class="badge">Vocabulary &middot; Level {{Level}}</div>
  <div class="word">{{Word}}</div>
  <div class="answer">{{Meaning}}</div>
  <div class="secondary">{{Reading}}</div>
  {{#KanjiUsed}}<div class="ref"><span class="ref-label">Kanji</span>{{KanjiUsed}}</div>{{/KanjiUsed}}
</div>
""".strip()

VOCAB_READING_FRONT = """
<div class="wrap vocab">
  <div class="badge">Vocabulary &middot; Level {{Level}}</div>
  <div class="word">{{Word}}</div>
  <div class="prompt">Reading?</div>
</div>
""".strip()

VOCAB_READING_BACK = """
<div class="wrap vocab">
  <div class="badge">Vocabulary &middot; Level {{Level}}</div>
  <div class="word">{{Word}}</div>
  <div class="reading">{{Reading}}</div>
  <div class="secondary">{{Meaning}}</div>
  {{#KanjiUsed}}<div class="ref"><span class="ref-label">Kanji</span>{{KanjiUsed}}</div>{{/KanjiUsed}}
</div>
""".strip()

VOCAB_KANA_FRONT = """
<div class="wrap vocab">
  <div class="badge">Vocabulary &middot; Level {{Level}}</div>
  <div class="word">{{Word}}</div>
  <div class="prompt">Meaning?</div>
</div>
""".strip()

VOCAB_KANA_BACK = """
<div class="wrap vocab">
  <div class="badge">Vocabulary &middot; Level {{Level}}</div>
  <div class="word">{{Word}}</div>
  <div class="answer">{{Meaning}}</div>
</div>
""".strip()

# Practice cards: type-in versions of the learning cards, shown in `4. Practice`.
PRACTICE_RADICAL_FRONT = """
<div class="wrap radical">
  <div class="badge">Radical &middot; Level {{Level}}</div>
  <div class="glyph">{{Glyph}}</div>
  <div class="prompt">Type the radical name</div>
  <div>{{type:ci:Name}}</div>
</div>
""".strip()

PRACTICE_RADICAL_BACK = """
<div class="wrap radical">
  <div class="badge">Radical &middot; Level {{Level}}</div>
  <div class="glyph small">{{Glyph}}</div>
  <div class="answer">{{Name}}</div>
  <div>{{type:ci:Name}}</div>
  <div class="mnemonic">{{Mnemonic}}</div>
  {{#UsedIn}}<div class="ref"><span class="ref-label">Used in</span>{{UsedIn}}</div>{{/UsedIn}}
</div>
""".strip()

PRACTICE_KANJI_MEANING_FRONT = """
<div class="wrap kanji">
  <div class="badge">Kanji &middot; Level {{Level}}</div>
  <div class="glyph">{{Glyph}}</div>
  <div class="prompt">Type the meaning</div>
  <div>{{type:ci:Meaning}}</div>
</div>
""".strip()

PRACTICE_KANJI_MEANING_BACK = """
<div class="wrap kanji">
  <div class="badge">Kanji &middot; Level {{Level}}</div>
  <div class="glyph small">{{Glyph}}</div>
  <div class="answer">{{Meaning}}</div>
  <div>{{type:ci:Meaning}}</div>
  <div class="mnemonic">{{MnemonicMeaning}}</div>
  {{#Components}}<div class="ref"><span class="ref-label">Radicals</span>{{Components}}</div>{{/Components}}
  {{#OnKun}}<div class="ref"><span class="ref-label">Readings</span>{{OnKun}}</div>{{/OnKun}}
</div>
""".strip()

PRACTICE_KANJI_READING_FRONT = """
<div class="wrap kanji">
  <div class="badge">Kanji &middot; Level {{Level}}</div>
  <div class="glyph">{{Glyph}}</div>
  <div class="prompt">Type the reading in kana</div>
  <div>{{type:Reading}}</div>
</div>
""".strip()

PRACTICE_KANJI_READING_BACK = """
<div class="wrap kanji">
  <div class="badge">Kanji &middot; Level {{Level}}</div>
  <div class="glyph small">{{Glyph}}</div>
  <div class="reading">{{Reading}}</div>
  <div>{{type:Reading}}</div>
  <div class="mnemonic">{{MnemonicReading}}</div>
  {{#OnKun}}<div class="ref"><span class="ref-label">Readings</span>{{OnKun}}</div>{{/OnKun}}
</div>
""".strip()

PRACTICE_KANJI_PRONUNCIATION_FRONT = """
<div class="wrap kanji">
  <div class="badge">Kanji &middot; Level {{Level}}</div>
  <div class="glyph">{{Glyph}}</div>
  <div class="prompt">Type the pronunciation in rōmaji</div>
  <div>{{type:ci:Romaji}}</div>
</div>
""".strip()

PRACTICE_KANJI_PRONUNCIATION_BACK = """
<div class="wrap kanji">
  <div class="badge">Kanji &middot; Level {{Level}}</div>
  <div class="glyph small">{{Glyph}}</div>
  <div class="answer">{{Romaji}}</div>
  <div>{{type:ci:Romaji}}</div>
  <div class="secondary">{{Reading}} &middot; {{Meaning}}</div>
  <div class="mnemonic">{{MnemonicReading}}</div>
  {{#OnKun}}<div class="ref"><span class="ref-label">Readings</span>{{OnKun}}</div>{{/OnKun}}
</div>
""".strip()

PRACTICE_VOCAB_MEANING_FRONT = """
<div class="wrap vocab">
  <div class="badge">Vocabulary &middot; Level {{Level}}</div>
  <div class="word">{{Word}}</div>
  <div class="prompt">Type the meaning</div>
  <div>{{type:ci:Meaning}}</div>
</div>
""".strip()

PRACTICE_VOCAB_MEANING_BACK = """
<div class="wrap vocab">
  <div class="badge">Vocabulary &middot; Level {{Level}}</div>
  <div class="word">{{Word}}</div>
  <div class="answer">{{Meaning}}</div>
  <div>{{type:ci:Meaning}}</div>
  <div class="secondary">{{Reading}}</div>
  {{#KanjiUsed}}<div class="ref"><span class="ref-label">Kanji</span>{{KanjiUsed}}</div>{{/KanjiUsed}}
</div>
""".strip()

PRACTICE_VOCAB_PRONUNCIATION_FRONT = """
<div class="wrap vocab">
  <div class="badge">Vocabulary &middot; Level {{Level}}</div>
  <div class="word">{{Word}}</div>
  <div class="prompt">Type the pronunciation in rōmaji</div>
  <div>{{type:ci:Romaji}}</div>
</div>
""".strip()

PRACTICE_VOCAB_PRONUNCIATION_BACK = """
<div class="wrap vocab">
  <div class="badge">Vocabulary &middot; Level {{Level}}</div>
  <div class="word">{{Word}}</div>
  <div class="answer">{{Romaji}}</div>
  <div>{{type:ci:Romaji}}</div>
  <div class="secondary">{{Reading}} &middot; {{Meaning}}</div>
  {{#KanjiUsed}}<div class="ref"><span class="ref-label">Kanji</span>{{KanjiUsed}}</div>{{/KanjiUsed}}
</div>
""".strip()

PRACTICE_VOCAB_READING_FRONT = """
<div class="wrap vocab">
  <div class="badge">Vocabulary &middot; Level {{Level}}</div>
  <div class="word">{{Word}}</div>
  <div class="prompt">Type the reading in kana</div>
  <div>{{type:Reading}}</div>
</div>
""".strip()

PRACTICE_VOCAB_READING_BACK = """
<div class="wrap vocab">
  <div class="badge">Vocabulary &middot; Level {{Level}}</div>
  <div class="word">{{Word}}</div>
  <div class="reading">{{Reading}}</div>
  <div>{{type:Reading}}</div>
  <div class="secondary">{{Meaning}}</div>
  {{#KanjiUsed}}<div class="ref"><span class="ref-label">Kanji</span>{{KanjiUsed}}</div>{{/KanjiUsed}}
</div>
""".strip()

PRACTICE_VOCAB_KANA_FRONT = """
<div class="wrap vocab">
  <div class="badge">Vocabulary &middot; Level {{Level}}</div>
  <div class="word">{{Word}}</div>
  <div class="prompt">Type the meaning</div>
  <div>{{type:ci:Meaning}}</div>
</div>
""".strip()

PRACTICE_VOCAB_KANA_BACK = """
<div class="wrap vocab">
  <div class="badge">Vocabulary &middot; Level {{Level}}</div>
  <div class="word">{{Word}}</div>
  <div class="answer">{{Meaning}}</div>
  <div>{{type:ci:Meaning}}</div>
</div>
""".strip()


def _fields(*names: str) -> list[dict]:
    """genanki 0.13+ expects field descriptors, not bare strings."""
    return [{"name": name} for name in names]


def build_models() -> dict[str, genanki.Model]:
    radical = genanki.Model(
        MODEL_RADICAL_ID,
        "WK Radical",
        fields=_fields("Glyph", "Name", "Mnemonic", "UsedIn", "Level"),
        templates=[{"name": "Radical Meaning", "qfmt": RADICAL_FRONT, "afmt": RADICAL_BACK}],
        css=BASE_CSS,
        sort_field_index=0,
    )
    kanji = genanki.Model(
        MODEL_KANJI_ID,
        "WK Kanji",
        fields=_fields(
            "Glyph", "Meaning", "Reading", "MnemonicMeaning",
            "MnemonicReading", "OnKun", "Components", "Level",
        ),
        templates=[
            {"name": "Kanji Meaning", "qfmt": KANJI_MEANING_FRONT, "afmt": KANJI_MEANING_BACK},
            {"name": "Kanji Reading", "qfmt": KANJI_READING_FRONT, "afmt": KANJI_READING_BACK},
        ],
        css=BASE_CSS,
        sort_field_index=0,
    )
    vocab = genanki.Model(
        MODEL_VOCAB_ID,
        "WK Vocabulary",
        fields=_fields("Word", "Reading", "Meaning", "KanjiUsed", "Level"),
        templates=[
            {"name": "Vocabulary Meaning", "qfmt": VOCAB_MEANING_FRONT, "afmt": VOCAB_MEANING_BACK},
            {"name": "Vocabulary Reading", "qfmt": VOCAB_READING_FRONT, "afmt": VOCAB_READING_BACK},
        ],
        css=BASE_CSS,
        sort_field_index=0,
    )
    vocab_kana = genanki.Model(
        MODEL_VOCAB_KANA_ID,
        "WK Vocabulary (Kana)",
        fields=_fields("Word", "Meaning", "Level"),
        templates=[{"name": "Vocabulary Meaning", "qfmt": VOCAB_KANA_FRONT, "afmt": VOCAB_KANA_BACK}],
        css=BASE_CSS,
        sort_field_index=0,
    )
    practice_radical = genanki.Model(
        MODEL_PRACTICE_RADICAL_ID,
        "WK Radical Practice",
        fields=_fields("Glyph", "Name", "Mnemonic", "UsedIn", "Level"),
        templates=[{"name": "Radical Meaning", "qfmt": PRACTICE_RADICAL_FRONT, "afmt": PRACTICE_RADICAL_BACK}],
        css=PRACTICE_CSS,
        sort_field_index=0,
    )
    practice_kanji = genanki.Model(
        MODEL_PRACTICE_KANJI_ID,
        "WK Kanji Practice",
        fields=_fields(
            "Glyph", "Meaning", "Reading", "MnemonicMeaning",
            "MnemonicReading", "OnKun", "Components", "Level",
        ),
        templates=[
            {"name": "Kanji Meaning", "qfmt": PRACTICE_KANJI_MEANING_FRONT, "afmt": PRACTICE_KANJI_MEANING_BACK},
            {"name": "Kanji Reading", "qfmt": PRACTICE_KANJI_READING_FRONT, "afmt": PRACTICE_KANJI_READING_BACK},
        ],
        css=PRACTICE_CSS,
        sort_field_index=0,
    )
    practice_vocab = genanki.Model(
        MODEL_PRACTICE_VOCAB_ID,
        "WK Vocabulary Practice",
        fields=_fields("Word", "Reading", "Meaning", "KanjiUsed", "Level"),
        templates=[
            {"name": "Vocabulary Meaning", "qfmt": PRACTICE_VOCAB_MEANING_FRONT, "afmt": PRACTICE_VOCAB_MEANING_BACK},
            {"name": "Vocabulary Reading", "qfmt": PRACTICE_VOCAB_READING_FRONT, "afmt": PRACTICE_VOCAB_READING_BACK},
        ],
        css=PRACTICE_CSS,
        sort_field_index=0,
    )
    practice_vocab_kana = genanki.Model(
        MODEL_PRACTICE_VOCAB_KANA_ID,
        "WK Vocabulary (Kana) Practice",
        fields=_fields("Word", "Meaning", "Level"),
        templates=[{"name": "Vocabulary Meaning", "qfmt": PRACTICE_VOCAB_KANA_FRONT, "afmt": PRACTICE_VOCAB_KANA_BACK}],
        css=PRACTICE_CSS,
        sort_field_index=0,
    )
    pronunciation_kanji = genanki.Model(
        MODEL_PRONUNCIATION_KANJI_ID,
        "WK Kanji Pronunciation",
        fields=_fields("Glyph", "Meaning", "Reading", "Romaji", "MnemonicReading", "OnKun", "Level"),
        templates=[{"name": "Kanji Pronunciation", "qfmt": PRACTICE_KANJI_PRONUNCIATION_FRONT,
                    "afmt": PRACTICE_KANJI_PRONUNCIATION_BACK}],
        css=PRACTICE_CSS,
        sort_field_index=0,
    )
    pronunciation_vocab = genanki.Model(
        MODEL_PRONUNCIATION_VOCAB_ID,
        "WK Vocabulary Pronunciation",
        fields=_fields("Word", "Reading", "Meaning", "Romaji", "KanjiUsed", "Level"),
        templates=[{"name": "Vocabulary Pronunciation", "qfmt": PRACTICE_VOCAB_PRONUNCIATION_FRONT,
                    "afmt": PRACTICE_VOCAB_PRONUNCIATION_BACK}],
        css=PRACTICE_CSS,
        sort_field_index=0,
    )
    return {
        "radical": radical,
        "kanji": kanji,
        "vocab": vocab,
        "vocab_kana": vocab_kana,
        "practice_radical": practice_radical,
        "practice_kanji": practice_kanji,
        "practice_vocab": practice_vocab,
        "practice_vocab_kana": practice_vocab_kana,
        "pronunciation_kanji": pronunciation_kanji,
        "pronunciation_vocab": pronunciation_vocab,
    }


KIND_PREFIX = {"radicals": "1.", "kanji": "2.", "vocabulary": "3.", "practice": "4."}


def deck_name(level: int, kind: str | None = None) -> str:
    base = f"{DECK_NAME}::Level {level:02d}"
    if kind is None:
        return base
    return f"{base}::{KIND_PREFIX[kind]} {kind.capitalize()}"


def deck_id(level: int, kind: str | None = None) -> int:
    base = DECK_PARENT_ID + level * 10
    if kind is None:
        return base
    return base + {"radicals": 1, "kanji": 2, "vocabulary": 3, "practice": 4}[kind]
