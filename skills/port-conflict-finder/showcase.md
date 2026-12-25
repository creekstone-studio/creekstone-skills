# Showcase — Two config files declare the same host port

Static port inventory across compose, Dockerfile, .env and server configs.

```bash
python3 scripts/port_finder.py --root <project>
```

```text
declarations=2 distinct_ports=1 conflicts=1
  CONFLICT port 8080 (2x): .env:1, docker-compose.yml:4
```
