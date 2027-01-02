# Setup after importing the deck

Deck options and the initial locked state are Anki collection settings; genanki cannot put
them inside the `.apkg`. Do this once after the first import.

## 1. Import

`File → Import` and choose `dist/wanikani-style.apkg` (or double-click the file).

## 2. How the cards work

**Learning cards** (`1. Radicals`, `2. Kanji`, `3. Vocabulary`) are flip cards: read the
prompt, press Show Answer, check the answer and mnemonic/reference, then grade yourself
Again / Hard / Good / Easy. Card colors follow the Anki app theme.

**Practice cards** (`4. Practice`, one deck per level) are **type-in** copies of that
level's cards. Study the `4. Practice` deck directly when practising. Radicals, Kanji, and
Vocabulary are mixed in this deck and have category-colored backgrounds and text labels in
both light and dark themes.

Practice cards ask you to type:

| Practice card | Type on the front |
|---------------|-------------------|
| Radical | the radical name (Latin, capitalization ignored) |
| Kanji — Meaning, Vocabulary — Meaning | the English meaning (Latin, capitalization ignored) |
| Kanji — Reading, Vocabulary — Reading | the reading in hiragana (exact kana) |
| Kanji — Pronunciation, Vocabulary — Pronunciation | the pronunciation in rōmaji (Latin, capitalization ignored) |
| Kana-only Vocabulary — Meaning | the English meaning |

Press `Enter` (or Show Answer) after typing. The back shows Anki's comparison of what you
typed against the expected answer, then the answer and mnemonic/reference. Typing does not
grade the card: choose Again / Hard / Good / Easy yourself. The answer box is not rendered
in Anki's Preview dialog — test it in a study session.

## 3. Deck options

Open the options of the root deck **WaniKani Style Inspired Deck (Level 1 - 10)** (gear
icon → Options). It uses the "Default" preset, which the subdecks inherit.

| Option | Value |
|--------|-------|
| FSRS | on (Anki 25.07+; verify in the FSRS section) |
| Desired retention | 0.90 |
| Learning steps | `4h 8h` |
| Relearning steps | `10m` |
| New cards/day | 10–15 |
| Maximum reviews/day | 200 |
| Bury new siblings / Bury review siblings | off |
| New card gather order | Deck (numeric subdeck prefixes order the categories) |
| New card sort order | Card type, then order gathered |

Save the options.

### Practice preset (recommended)

Give the `4. Practice` decks their own preset so practice stays mixed and shuffled:

1. Open **Options** on a `4. Practice` deck.
2. Top-right menu → **Add Preset** or **Clone**, name it `Practice`, save.
3. Set **New card gather order** = `Random cards`, **New card sort order** = `Random`.
4. Assign the `Practice` preset to the other `4. Practice` decks.

Display-order options are taken from the deck you select to study, so choose the `4.
Practice` deck itself, not the root deck.

## 4. Suspend everything that is still locked

In the **Browse** window, suspend all cards outside the first active subdeck. For example,
if the first active subdeck is `WaniKani Style Inspired Deck (Level 1 - 10)::Level 01::1.
Radicals`:

```text
deck:"WaniKani Style Inspired Deck (Level 1 - 10)" -deck:"WaniKani Style Inspired Deck (Level 1 - 10)::Level 01::1. Radicals"
```

Select all results (`Ctrl+A` / `Cmd+A`) and toggle suspend (`Ctrl+J` / `Cmd+J`). After this
only the first radicals subdeck is active; every other card — including all `4. Practice`
decks — exists but is suspended.

## 5. Optional: mobile

Sync with AnkiWeb. FSRS needs Anki 23.10+, AnkiMobile 23.10+, or AnkiDroid 2.17+.

## 6. Re-importing a newer build

Import the new `.apkg` over the old one. Stable GUIDs update notes in place and keep your
schedules. Re-check step 3 if the build notes say options changed, and repeat step 4 plus
the gates in `docs/unlock.md` for any newly added locked levels or practice decks.

Level deck names are zero-padded (`Level 01` … `Level 10`) so Anki's alphabetical deck
sort keeps `Level 10` last instead of between `Level 1` and `Level 2`. If you previously
imported a package with non-padded names (`Level 1` … `Level 9`), rename those existing
parent decks to `Level 01` … `Level 09` in Anki before importing the new `.apkg`; renaming a
parent also renames its subdecks, and the import then updates them in place and keeps your
schedules. If you already imported first, delete the empty duplicate `Level 01` … `Level 09`
decks Anki created, rename the old parent decks, and continue.
