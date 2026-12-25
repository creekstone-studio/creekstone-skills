# Showcase — One permissive dependency and one GPL dependency

Default policy allows MIT and denies GPL; exit code is 1 on any denied or unknown license.

```bash
python3 scripts/license_scan.py --root <project>
```

```text
scanned=2 allowed=1 denied=1 unknown=0
DENIED:
  - node:copyleft-lib GPL-3.0
```
