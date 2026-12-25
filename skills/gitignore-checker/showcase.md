# Showcase — Check ignore coverage and three candidate paths

Shows missing high-signal patterns and per-path ignore status in one pass.

```bash
python3 scripts/gitignore_check.py --root <project> --check .env dist/app.js src/main.py
```

```text
rules: 6  covered: 6/18
coverage gaps:
  - .env.local
  - .env.production
  - *.key
  - id_rsa
  - id_ed25519
  - credentials.json
  - service-account*.json
  - build/
  - *.pyc
  - .DS_Store
  - coverage/
  - .pytest_cache/
  IGNORED  .env
  IGNORED  dist/app.js
  TRACKED  src/main.py
```
