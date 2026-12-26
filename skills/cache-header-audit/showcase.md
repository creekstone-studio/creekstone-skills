# Showcase — Sensitive page publicly cached, conflicting directives and short static TTL

Audits response cache headers for conflicts and risky caching.

```bash
python3 scripts/cache_header_audit.py responses.csv
```

```text
responses: 6  findings: 9
[H002] HIGH   https://cdn.example.com/app.js: no-store combined with max-age or s-maxage (no-store, max-age=600)
[H004] HIGH   https://shop.example.com/account/orders: sensitive path is cacheable without private or no-store (public, max-age=3600)
[H004] HIGH   https://shop.example.com/cart: sensitive path is cacheable without private or no-store (no Cache-Control)
[H005] MEDIUM https://cdn.example.com/style.css: static asset max-age below one day (max-age=60)
[H003] MEDIUM https://shop.example.com/: both private and public in Cache-Control (private, public, max-age=0)
[H001] MEDIUM https://shop.example.com/cart: response has no Cache-Control header
[H009] LOW    https://cdn.example.com/app.js: static asset served with no-store (no-store, max-age=600)
[H006] LOW    https://cdn.example.com/logo.png: long-lived immutable static asset is missing immutable (max-age=31536000)
[H007] LOW    https://shop.example.com/account/orders: no ETag or Last-Modified validator with a positive max-age (max-age=3600)
```
