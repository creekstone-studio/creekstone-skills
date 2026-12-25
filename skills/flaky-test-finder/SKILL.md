---
name: flaky-test-finder
version: 1.0.0
display_name_en: "Flaky Test Finder"
displayName: "不稳定测试定位器"
description: "Find flaky tests by comparing several JUnit XML test runs. Parses every testcase result across runs, counts passes, failures and skips per test, and ranks tests that both passed and failed by flake score. Separately lists always-failing tests so real regressions are not mixed with flakiness, and prints a compact pass or fail pattern per test."
description_en: "Detect flaky tests across multiple JUnit XML runs with per-test pass/fail patterns and flake scores."
examples_en:
- "Which tests are flaky in these CI runs?"
- "I reran the suite five times, find the unstable tests"
- "Compare junit XML files and list tests that pass sometimes"
triggers:
- flaky test
- junit xml
- unstable test
- test stability
- ci rerun
slug: flaky-test-finder
summary: "聚合多次 JUnit XML 运行结果，找出时过时不过的测试并按 flake 分数排序。"
tags: [testing, ci, junit, flaky]
license: MIT
---

# Flaky Test Finder

Detects flaky tests from repeated JUnit XML runs. Each testcase is identified by class name plus test name; a test is marked failed when it has a failure or error child and skipped when it has a skipped child. Across runs the script counts passes, failures, skips and appearances, then separates tests into flaky (passed at least once and failed at least once), always failing, and stable. Flaky tests are sorted by flake score, the smaller of passes and failures divided by decisive runs, with a pattern string such as `.F.FF` so you can see the oscillation at a glance.

## When to use

- You reran the same test suite several times and want the unstable set instead of reading each report.
- A CI job fails intermittently and you need evidence for quarantining a test.
- You want to distinguish genuine always-red failures from flaky ones after a refactor.

## Usage

```bash
# pass several report files
python3 scripts/flaky_finder.py runs/run1.xml runs/run2.xml runs/run3.xml

# point at a folder of XML reports, JSON output
python3 scripts/flaky_finder.py ci-reports/ --json

# require at least four runs before trusting the result
python3 scripts/flaky_finder.py ci-reports/ --min-runs 4 --max-rows 15
```

## Output

Plain mode prints run count, test count, flaky count and one line per flaky test with score, pattern and pass/fail totals. `--json` returns `runs`, `run_count`, `tests`, `flaky`, `always_fail` and counts.

## Exit codes

| code | meaning |
|---|---|
| 0 | no flaky tests |
| 1 | at least one flaky test found |
| 2 | fewer than two runs, missing path or invalid XML |

## Limits

Relies on JUnit XML emitted by pytest, Jest, Go and similar runners; tests missing from some runs are tracked as `-` in the pattern but parameterised test names must stay stable across runs. It diagnoses flakiness, it does not explain the root cause.

## 中文速览

解析多次 JUnit XML 运行结果，按测试统计通过、失败、跳过次数，筛出「有时过有时不过」的不稳定测试并给出模式串（如 `.F.F`）和 flake 分数，同时单列一直失败的测试。
