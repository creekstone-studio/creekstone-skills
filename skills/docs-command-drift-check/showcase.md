# Showcase — Doc command with a missing script and an unmentioned legacy script

Checks script paths in documentation against the repository tree.

```bash
python3 scripts/docs_drift.py docs --repo .
```

```text
docs: 1  checked paths: 2  findings: 2
[D001] HIGH   <demo>/repo/docs/guide.md:6: documented command references missing path: scripts/missing.py
[D002] LOW    scripts/legacy.py: script exists but no doc command mentions it
```
