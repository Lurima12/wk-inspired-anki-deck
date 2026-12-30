# Local reference file

Place your own reference markdown at:

```text
assets/reference/level_reference.md
```

This file is ignored by Git by default. The parser in `src/reference.py` expects:

```markdown
## Level 1
### Radicals (25/25 unlocked)
| ... |
| **<glyph>**<br><name> | ... |

### Kanji (18/18 unlocked)
| ... |
| **<glyph>**<br><reading><br><meaning> | ... |

### Vocabulary (37/37 unlocked)
| ... |
| **<word>**<br><reading><br><meaning> | ... |
```

Only the table cells of the form `**<glyph>**<br>...` are parsed. Header totals in
parentheses are used as expected counts. No populated reference data is included in this
repository.
