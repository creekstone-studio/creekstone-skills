# Showcase — Three reruns show one flaky test and one always-red test

`t_upload` failed once and passed twice (flaky score 0.33); `t_export` is failing in every run.

```bash
python3 scripts/flaky_finder.py <junit-dir>
```

```text
runs: 3  tests: 3  flaky: 1  always fail: 1
  FLAKY  0.33  .F.  suite::t_upload  (pass=2 fail=1)
  BROKEN       FFF  suite::t_export
```
