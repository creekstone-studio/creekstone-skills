# Showcase — Tracking, duplicate, empty and sensitive query parameters flagged

Offline URL audit; sensitive parameter values are redacted in JSON output.

```bash
python3 scripts/url_inspect.py 'http://example.com/p?utm_source=mail&id=1&id=2&token=abc&empty='
```

```text
http://example.com/p (5 params, 5 findings)
  [U001] non-HTTPS scheme 'http'
  [U003] duplicate query parameter 'id' (2x)
  [U004] tracking parameter 'utm_source'
  [U005] sensitive value in query parameter 'token'
  [U007] empty value for 'empty'
```
