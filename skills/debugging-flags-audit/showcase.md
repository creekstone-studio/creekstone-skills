# Showcase — Leftover debugging switches in a production env file

Flags debug toggles, debug log level, profiler endpoint, wildcard CORS and a secret-looking value.

```bash
python3 scripts/debug_flags_audit.py prod.env
```

```text
config entries: 7  env: production  findings: 6
[D001] HIGH   prod.env:1 DEBUG: debug or verbose switch is enabled -> true
[D003] HIGH   prod.env:3 ENABLE_PPROF: developer or profiling endpoint enabled -> 1
[D004] HIGH   prod.env:4 CORS_ALLOW_ORIGIN: CORS allows every origin -> *
[D005] HIGH   prod.env:5 FLASK_DEBUG: framework debug flag is on -> 1
[D002] MEDIUM prod.env:2 LOG_LEVEL: log level left at debug/trace -> debug
[D006] LOW    prod.env:6 API_KEY: value looks like a committed secret -> value redacted (len 23)
```
