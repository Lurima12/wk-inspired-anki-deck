# Local data schema

This public repository does not ship any level data. Add your own local files here:

- `data/level-01.json`, `data/level-02.json`, ... (ignored by Git)
- `data/counts.json` (ignored by Git)

## `level-NN.json`

```json
{
  "level": 1,
  "radicals": [
    {
      "key": "<stable unique key>",
      "glyph": "<display text>",
      "name": "<English radical name>",
      "mnemonic": "<mnemonic>",
      "status": "visible",
      "used_in": ["<kanji surface>"]
    }
  ],
  "kanji": [
    {
      "key": "<stable unique key>",
      "glyph": "<kanji>",
      "meaning": "<English meaning>",
      "reading": "<kana reading>",
      "mnemonic_meaning": "<mnemonic>",
      "mnemonic_reading": "<mnemonic>",
      "status": "visible",
      "components": ["<radical glyph>"]
    }
  ],
  "vocabulary": [
    {
      "key": "<stable unique key>",
      "word": "<word>",
      "reading": "<kana reading>",
      "meaning": "<English meaning>",
      "kanji": ["<kanji surface>"],
      "kana_only": false,
      "status": "visible"
    }
  ]
}
```

`status` may be `visible` or `missing` (documented gap). `kana_only: true` skips the
separate reading/pronunciation cards. For combined radical display, a `glyph` may contain
HTML such as an `<img>` tag if you supply the corresponding local media file.

## `counts.json`

```json
{
  "source": "your local reference",
  "levels": {
    "1": {
      "radicals": {"expected": 25},
      "kanji": {"expected": 18},
      "vocabulary": {"expected": 37}
    }
  }
}
```

The validator compares visible+missing entries in each `level-NN.json` against the expected
counts and, when `assets/reference/level_reference.md` exists, against the reference tables.

## Reference markdown format

See [`../assets/reference/README.md`](../assets/reference/README.md). The repository does
not include a populated reference file or any WaniKani item data.
