# Visual check checklist

Run after importing your built `.apkg`. Learning cards are flip cards; only `4. Practice`
cards are type-in. The type-in answer box is not rendered in Anki's Preview dialog — verify
it in a real study session.

Check in **Preview** in both light and dark themes:

- [ ] Card page background follows the Anki app theme (not fixed black).
- [ ] The type label (`Radical` / `Kanji` / `Vocabulary`) and level are visible on every card.
- [ ] The deck list shows `Level 01` … `Level 10` in numeric order (`Level 10` last).
- [ ] Category-colored background and badge are distinct in both themes.
- [ ] The front shows no answer, reading, furigana, or mnemonic.
- [ ] Learning cards are flip cards (no answer box); `4. Practice` fronts show one answer box.
- [ ] Glyph is at least 72 px on desktop; reading and answer are at least 24 px.
- [ ] Combined/character-image glyphs (if your local data uses them) render at glyph size
      and remain readable in dark mode.
- [ ] Text contrast on backgrounds and panels is comfortable to read (≥ 4.5:1).
- [ ] Mnemonic panel is on the back only, left-aligned, with a category-colored border.
- [ ] Window at 360 px width shows no horizontal scrollbar.
- [ ] Japanese characters render correctly with the system font or fallback.

In a real study session (`4. Practice`, type-in behaviour):

- [ ] A default session shows Radicals, Kanji, and Vocabulary mixed, not one category.
- [ ] The front shows one answer box; it does not reveal the answer.
- [ ] Meaning/name answers compare case-insensitively.
- [ ] A wrong answer shows the typed/correct diff with readable contrast.
- [ ] Kana readings require exact kana; rōmaji pronunciation cards compare Latin
      case-insensitively.
- [ ] Pressing Show Answer without typing still reveals the back and comparison.
- [ ] The back shows the answer, comparison, and mnemonic/reference.
- [ ] Grading with Again / Hard / Good / Easy still works.

Record issues in your own local notes; no private WaniKani content needs to be committed to
this repository.
