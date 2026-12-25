# Showcase — Low-coverage file ranked first with compacted line ranges

Turns Cobertura XML into an actionable test-writing queue.

```bash
python3 scripts/coverage_gap.py coverage.xml
```

```text
files=2 below_threshold=1 (min=80.0%)
   25.0%  missed=3    pkg/bad.py  lines=2-4
  100.0%  missed=0    pkg/good.py  lines=
```
