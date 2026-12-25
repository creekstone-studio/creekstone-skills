# Showcase — Line-numbered WCAG basics report for static HTML

Checks alt text, form labels, heading order, empty links/buttons and document metadata.

```bash
cat page.html | python3 scripts/a11y_audit.py --stdin
```

```text
A11y static audit: 1 file(s), 7 finding(s), min score 84
  [HIGH] A001 -:1: Image has no alt attribute
  [MEDIUM] A002 -:1: input control has no associated label
  [MEDIUM] A004 -:1: a has no accessible text or aria-label
  [HIGH] A005 -:1: button has no accessible text or aria-label
  [MEDIUM] A003 -:1: Heading level jumps from h1 to h3
  [LOW] A006 -:1: html element has no lang attribute
  [LOW] A009 -:1: Page has no non-empty title
```
