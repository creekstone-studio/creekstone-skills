#!/usr/bin/env python3
"""Find flaky tests across multiple JUnit XML runs (pass in one run, fail in another).

Usage:
  python3 flaky_finder.py <junit.xml|dir>... [--json] [--min-runs 2] [--max-rows 30]
Exit codes: 0 = no flaky tests, 1 = flaky tests found, 2 = usage/parse error.
"""
import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def test_id(case):
    cls = case.get("classname") or case.get("class") or ""
    name = case.get("name") or "(unnamed)"
    return f"{cls}::{name}" if cls else name


def parse_run(path):
    root = ET.parse(path).getroot()
    cases = {}
    elements = [root] if root.tag == "testcase" else list(root.iter("testcase"))
    for case in elements:
        tid = test_id(case)
        status = "pass"
        if case.find("failure") is not None or case.find("error") is not None:
            status = "fail"
        elif case.find("skipped") is not None:
            status = "skip"
        cases[tid] = status
    return cases


def collect(paths):
    files = []
    for p in paths:
        pp = Path(p)
        if pp.is_dir():
            files.extend(sorted(pp.rglob("*.xml")))
        elif pp.exists():
            files.append(pp)
        else:
            raise FileNotFoundError(f"not found: {pp}")
    return files


def main():
    ap = argparse.ArgumentParser(description="Detect flaky tests from JUnit XML runs.")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--min-runs", type=int, default=2)
    ap.add_argument("--max-rows", type=int, default=30)
    args = ap.parse_args()

    try:
        files = collect(args.paths)
    except FileNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if len(files) < 2:
        print(f"error: need at least 2 JUnit XML runs, got {len(files)}", file=sys.stderr)
        return 2
    if len(files) < args.min_runs:
        print(f"warning: only {len(files)} runs, fewer than --min-runs {args.min_runs}", file=sys.stderr)

    runs = []
    for f in files:
        try:
            runs.append((f.name, parse_run(f)))
        except ET.ParseError as exc:
            print(f"error: cannot parse {f}: {exc}", file=sys.stderr)
            return 2

    all_ids = sorted({tid for _, r in runs for tid in r})
    flaky, always_fail, always_pass, partial = [], [], [], []
    for tid in all_ids:
        statuses = [r.get(tid, "missing") for _, r in runs]
        p = statuses.count("pass")
        f = statuses.count("fail")
        s = statuses.count("skip")
        m = statuses.count("missing")
        entry = {"test": tid, "runs": len(runs), "pass": p, "fail": f, "skip": s, "missing": m,
                 "flake_score": round(min(p, f) / max(p + f, 1), 2) if (p + f) else 0.0,
                 "pattern": "".join({"pass": ".", "fail": "F", "skip": "s", "missing": "-"}[x] for x in statuses)}
        if p > 0 and f > 0:
            flaky.append(entry)
        elif f > 0 and p == 0:
            always_fail.append(entry)
        elif p > 0 and f == 0 and s + m == 0:
            always_pass.append(entry)
        else:
            partial.append(entry)

    flaky.sort(key=lambda e: (-e["flake_score"], e["test"]))
    total_cases = len(all_ids)
    result = {"runs": [n for n, _ in runs], "run_count": len(runs), "tests": total_cases,
              "flaky_count": len(flaky), "always_fail_count": len(always_fail),
              "flaky": flaky, "always_fail": always_fail}
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"runs: {len(runs)}  tests: {total_cases}  flaky: {len(flaky)}  always fail: {len(always_fail)}")
        for e in flaky[: args.max_rows]:
            print(f"  FLAKY  {e['flake_score']:.2f}  {e['pattern']}  {e['test']}  (pass={e['pass']} fail={e['fail']})")
        for e in always_fail[: min(len(always_fail), 5)]:
            print(f"  BROKEN       {e['pattern']}  {e['test']}")
        if not flaky:
            print("no flaky tests found")
    return 1 if flaky else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(2)
