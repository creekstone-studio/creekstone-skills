# Showcase — Cyrillic homoglyph, zero-width space, bidi override and control byte

Pinpoints invisible and lookalike Unicode by file, line and column.

```bash
python3 scripts/unicode_scan.py note.txt
```

```text
files=1 findings=4 codes={'U001': 1, 'U002': 1, 'U003': 1, 'U004': 1, 'U005': 0}
  [MEDIUM] U003 <demo>/note.txt:1:2 confusable 'а' U+0430 (Cyrillic a)
  [HIGH] U001 <demo>/note.txt:1:9 invisible character U+200B (ZERO WIDTH SPACE)
  [HIGH] U002 <demo>/note.txt:1:10 bidi control U+202E (RIGHT-TO-LEFT OVERRIDE)
  [MEDIUM] U004 <demo>/note.txt:1:11 control character U+0001
```
