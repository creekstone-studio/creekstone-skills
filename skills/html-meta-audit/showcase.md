# Showcase — Missing metadata, alt text and duplicate id attributes

Baseline SEO and accessibility audit for static HTML using html.parser.

```bash
python3 scripts/html_audit.py index.html
```

```text
files=1 findings=7
  [LOW] M001 <demo>/index.html missing <html lang> attribute
  [MEDIUM] M002 <demo>/index.html missing or empty <title>
  [MEDIUM] M004 <demo>/index.html missing <meta name=description>
  [MEDIUM] M006 <demo>/index.html missing <meta name=viewport>
  [MEDIUM] M007 <demo>/index.html 1/1 <img> elements have no alt attribute
  [HIGH] M011 <demo>/index.html duplicate id attributes: dup
  [LOW] M012 <demo>/index.html missing Open Graph tags: og:title, og:description, og:image, og:url
```
