# Showcase — A mismatched value, an undefined variable and an unused token

Compares design tokens JSON with CSS custom properties and reports drift by code.

```bash
python3 scripts/token_drift.py tokens.json styles.css
```

```text
3 tokens, 4 CSS vars, 3 references, 4 drifts
VALUE_MISMATCH --color-muted json=#6b7280 css=#000000
UNUSED_TOKEN --color-muted
EXTRA_IN_CSS --extra
UNDEFINED_REFERENCE --color-unknown
```
