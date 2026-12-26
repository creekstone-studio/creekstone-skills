# Showcase — No-assert test, sleep, unexplained skip, duplicate name and empty test

Audits test files for weak tests beyond pass counts.

```bash
python3 scripts/unit_test_audit.py tests
```

```text
files: 1  tests: 5  findings: 7
[T005] MEDIUM <demo>/tests/test_sample.py:9 test_ok: duplicate test name (first on line 5)
[T002] MEDIUM <demo>/tests/test_sample.py:9 test_ok: assertions are all trivially true
[T001] HIGH   <demo>/tests/test_sample.py:13 test_no_assert: no assertion in test body
[T003] LOW    <demo>/tests/test_sample.py:13 test_no_assert: sleep/setTimeout found in test
[T004] MEDIUM <demo>/tests/test_sample.py:18 test_skipped: skip decorator/call without reason
[T001] HIGH   <demo>/tests/test_sample.py:23 test_empty: no assertion in test body
[T006] MEDIUM <demo>/tests/test_sample.py:23 test_empty: empty test body
```
