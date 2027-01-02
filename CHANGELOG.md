# Changelog

## [Unreleased]

### Fixed

- Zero-pad level deck names to `Level 01` … `Level 10` so Anki's alphabetical deck sort
  lists `Level 10` last instead of between `Level 1` and `Level 2`. Deck IDs, GUIDs, note
  types, and schedules are unchanged; `docs/setup.md` documents renaming existing
  non-padded decks before re-import.

## [0.1.0] - 2026-12-30

### Added

- Initial public code-only release: Anki deck generator, note types/templates, CSS,
  validator, unlock-gate printer, CSV review exports, setup/unlock/visual-check docs,
  schema notes, MIT license, and unofficial/no-WaniKani-content disclaimer.

### Not included

- WaniKani-derived reference data, item lists, readings, meanings, mnemonics, screenshots,
  official character images, and built `.apkg` packages are intentionally excluded.
  Users supply their own local reference/data files.
