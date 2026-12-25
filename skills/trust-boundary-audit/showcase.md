# Showcase — Entrypoints, untrusted sources and dangerous sinks in one module

Produces a static security audit inventory before a manual OWASP-style review.

```bash
python3 scripts/trust_boundary.py --root src
```

```text
Trust boundary map: 1 entrypoints, 1 sources, 1 sinks, 2 findings
  [HIGH] B002 server.py:1: Permissive security or debug configuration
  [HIGH] B001 server.py:5: Untrusted input may reach a dangerous sink
```
