# Showcase — Missing lang, alt text, labels and focusable content inside aria-hidden

Runs static accessibility checks on an HTML page with line numbers.

```bash
python3 scripts/a11y_html_audit.py page.html
```

```text
files: 1  findings: 9
[A002] HIGH   <demo>/page.html:2 img element has no alt attribute (<img src="a.png">)
[A011] HIGH   <demo>/page.html:9 focusable element inside aria-hidden=true (<button> inside aria-hidden=true)
[A001] MEDIUM <demo>/page.html:1 html element has no lang attribute (<html> without lang)
[A004] MEDIUM <demo>/page.html:5 link has no usable href (anchor without href)
[A010] MEDIUM <demo>/page.html:6 duplicate id attribute (id="x" first used on line 5)
[A005] MEDIUM <demo>/page.html:6 link or button has no accessible text (empty <a>)
[A003] MEDIUM <demo>/page.html:7 form control has no label, aria-label or aria-labelledby (<input type="text" name="q">)
[A005] MEDIUM <demo>/page.html:8 link or button has no accessible text (empty <button>)
[A007] LOW    <demo>/page.html:4 heading level skipped (h1 -> h3)
```
