# Showcase — Level jump and duplicate anchor detected while printing the TOC

GitHub-compatible anchor generation and TOC sync checks.

```bash
python3 scripts/toc_check.py doc.md --print-toc
```

```text
- [Alpha](#alpha)
  - [Nested](#nested)
- [Alpha](#alpha-1)

[T001] 5: heading level jumps from H3 to H5
[T004] -: duplicate heading text generates 2 suffixed anchors for 'alpha'
```
