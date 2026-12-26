# Showcase — Upward import, layer skip and a two-module cycle

Checks the edge list against api>service>repo>util and lists violations with cycle paths.

```bash
python3 scripts/layer_rules.py imports.csv
```

```text
edges: 8  layers: api > service > repo > util  unknown modules: 1  findings: 3
[L001] HIGH   repo.user -> api.app: upward dependency: repo imports api
[L004] HIGH   service.a -> service.b -> service.a: dependency cycle of 2 module(s)
[L003] LOW    api.routes -> repo.user: layer skip: api imports repo directly
unmapped: scripts.seed
```
