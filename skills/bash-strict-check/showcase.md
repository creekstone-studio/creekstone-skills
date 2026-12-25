# Showcase — Unquoted variable, eval and recursive variable delete caught

Line-oriented shell safety checks with no shellcheck binary required.

```bash
python3 scripts/bash_check.py deploy.sh
```

```text
files=1 findings=3
  [HIGH] B003 <demo>/deploy.sh:4 eval executes interpolated strings
  [HIGH] B002 <demo>/deploy.sh:5 unquoted variable $WORK_DIR
  [HIGH] B004 <demo>/deploy.sh:5 recursive force-delete on variable or root path
```
