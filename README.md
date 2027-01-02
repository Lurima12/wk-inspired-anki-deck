# WK-Inspired Anki Deck Generator

An unofficial, **code-only** toolkit for building an Anki deck with WaniKani-inspired
progression: radicals unlock kanji, kanji unlock vocabulary, and items are reviewed as
separate meaning/reading cards. The generator reads a local JSON dataset and a local
reference markdown file that **you supply yourself**, then builds an `.apkg` with
`genanki`.

> **No WaniKani content is bundled in this repository.** This repository contains code,
> templates, documentation, and schema notes only. It does **not** include WaniKani item
> lists, readings, meanings, mnemonics, screenshots, or official character images.

## Disclaimer

This is an **unofficial, fan-made project**. It is not affiliated with, endorsed by, or
sponsored by WaniKani or Tofugu LLC. WaniKani and associated names, content, and artwork
are the intellectual property of Tofugu LLC.

This repository's license applies only to the original code and documentation here. It
does not grant any rights to WaniKani content. If you add your own reference/data/media
derived from WaniKani or another source, you are responsible for following that source's
terms and applicable law. Do not commit or redistribute copyrighted WaniKani content.

## Features

- Builds level decks with Radicals, Kanji, Vocabulary, and a per-level Practice subdeck.
- Four learning note types, four practice note types, and two pronunciation note types.
- Separate meaning and reading cards.
- Type-in practice answers for radical names, meanings, hiragana readings, and rōmaji
  pronunciation.
- Light/dark theme-aware card CSS.
- Validation for counts, reference cross-checks, GUIDs, kana, dictionary readings,
  mnemonics, card math, package structure, and type-in template contracts.
- Unlock gate search printer for the manual Anki unsuspend workflow.
- CSV review export helper.

## Bring your own data

The public repository intentionally excludes all WaniKani-derived content. To build a
deck, create local files (ignored by Git by default):

```text
data/
  level-01.json
  level-02.json
  ...
  counts.json
assets/reference/
  level_reference.md
assets/media/
  (optional images referenced by your templates/data)
```

Read:

- [`data/README.md`](data/README.md) — JSON schema and counts format
- [`assets/reference/README.md`](assets/reference/README.md) — reference markdown format

The default CSV exports go to `export/` and are ignored by Git.

## Requirements

- Python 3.14+ (tested on 3.14)
- Anki 25.07+ recommended (tested with Anki 26.11)
- `genanki==0.13.1`

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Build

Once your own local data/reference files are in place:

```bash
.venv/bin/python src/build.py --all
.venv/bin/python src/validate.py --apkg
```

Output:

```text
dist/wanikani-style.apkg
```

Other commands:

```bash
.venv/bin/python src/validate.py          # validate data files only
.venv/bin/python src/gates.py             # print unlock thresholds and Anki searches
.venv/bin/python src/export_csv.py        # write export/*.csv review files
```

The dictionary lookup cache (`KANJIDIC2` / `JMdict`) is stored under `.cache/` and is
ignored by Git.

## Project layout

```text
.
├── assets/
│   ├── media/            # optional local media (ignored)
│   └── reference/        # local reference markdown (ignored)
├── data/                 # local JSON data (ignored; schema README tracked)
├── docs/
│   ├── setup.md          # import, deck options, initial suspend
│   ├── unlock.md         # manual unlock gates
│   └── visual-check.md   # visual QA checklist
├── src/
│   ├── build.py          # JSON + reference → .apkg
│   ├── models.py         # note types, templates, CSS, deck naming
│   ├── validate.py       # data/package validation
│   ├── refs.py           # KANJIDIC2/JMdict lookup + kana/romaji helpers
│   ├── reference.py      # reference markdown parser
│   ├── gates.py          # unlock thresholds and Browser searches
│   └── export_csv.py     # CSV review exports
├── CREDITS.md
├── CHANGELOG.md
├── LICENSE
└── requirements.txt
```

## Card design

The templates are implemented in [`src/models.py`](src/models.py). Learning cards are
flip cards; `4. Practice` cards use Anki's native `{{type:...}}` answer box and compare
typed answers without grading automatically. The learner still chooses Again / Hard /
Good / Easy after seeing the comparison.

The code uses the deck name `WaniKani Style Inspired Deck (Level 1 - 10)` and zero-padded
level decks (`Level 01` … `Level 10`, so Anki sorts `Level 10` last) by default in
`src/models.py`; change `DECK_NAME` there if you prefer a different local deck title.

## License

Original code and documentation: MIT, see [`LICENSE`](LICENSE). WaniKani content is not
included and is not covered by this license. Dictionary attributions and disclaimer details
are in [`CREDITS.md`](CREDITS.md).
