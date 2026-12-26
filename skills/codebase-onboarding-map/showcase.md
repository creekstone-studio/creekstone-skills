# Showcase — Suggested reading order for a small Python repository

Builds a reading plan from docs, config, entry points, most-imported modules and tests.

```bash
python3 scripts/onboarding_map.py .
```

```text
repo: repo2  files: 7  languages: Python(5)
1. Read the docs:
   - README.md
2. Inspect configuration:
   - pyproject.toml
3. Trace entry points:
   - app/main.py
4. Study the most-imported modules:
   - core/engine.py (imported 2x)
   - core/utils.py (imported 1x)
5. Run and read the tests:
   - tests/test_engine.py
```
