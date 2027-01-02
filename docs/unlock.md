# Unlocking content (manual gates)

Anki cannot unlock cards by itself without addons, so gates are checked by hand in the
Browser. Each check is one search, each unlock is one select-all + unsuspend (`Ctrl+J`).

## Rules

- **Guru** means a review interval of at least 7 days (`prop:ivl>=7`).
- **Threshold** for a subdeck is `ceil(0.9 × cards shipped in that subdeck)`.
  Radicals have 1 card per item; kanji and vocabulary have 2 (meaning + reading).
Level deck names are zero-padded (`Level 01` … `Level 10`) so Anki's alphabetical deck
sort lists them in numeric order.

- Level `N` kanji unlock after the Level `N` radicals gate.
- Level `N` vocabulary unlock after the Level `N` kanji gate.
- Level `N+1` radicals unlock after the Level `N` kanji gate.
- Level `N` `4. Practice` unlocks when Level `N` completes: same kanji gate as Level
  `N+1` radicals; for the final level, after its kanji gate.
- Only the currently studied level is active; suspend everything else, including practice
  decks, as in `docs/setup.md`.

Once your own `data/level-NN.json` files are in place, print the exact thresholds and
searches for the levels present in `data/`:

```bash
.venv/bin/python src/gates.py
```

Example output structure (values depend on your data):

```text
Initial state after import (Browse):
  search: deck:"WaniKani Style Inspired Deck (Level 1 - 10)" -deck:"WaniKani Style Inspired Deck (Level 1 - 10)::Level 01::1. Radicals"
  select all, then toggle suspend (Ctrl+J / Cmd+J)

Level 1
  Radicals -> Kanji: ...
  Kanji -> Vocabulary: ...
  Kanji -> Level 2: ...
  Level 1 complete -> 4. Practice: ...
```

How to read a check: run the search, read the card count Anki shows for the deck, compare
it with the printed threshold. The browser counts cards, not notes, which is why the
thresholds are in cards.

## Difference from the inspiration

The original WaniKani-style system unlocks items individually as their own radicals or
kanji reach Guru. This toolkit gates whole subdecks at 90 % of their cards because Anki has
no per-item dependency engine without addons. `4. Practice` is an added end-of-level type-in
review deck, not an official WaniKani feature.
