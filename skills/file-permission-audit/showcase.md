# Showcase — World-writable script and group-readable .env

Read-only mode-bit audit that flags exposed secrets and setuid bits.

```bash
python3 scripts/perm_audit.py --root <project>
```

```text
scanned=2 errors=2 warnings=0
  [error  ] P002 644 .env -> sensitive file readable by group or others
  [error  ] P001 666 loose.sh -> world-writable file
```
