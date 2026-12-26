#!/usr/bin/env python3
"""Check whether a bug report carries enough evidence to start diagnosing.

Reads a JSON list of bug reports (or {"bugs": [...]}) and scores each one
on reproduction steps, expected/actual behaviour, environment, version,
logs and severity. Offline, read-only, standard library only.
"""
import argparse
import json
import sys
from pathlib import Path

CHECKS = [
    ("repro", "E001", "HIGH", "no reproduction flag", ("has_repro", "reproducible", "repro")),
    ("steps", "E002", "HIGH", "no reproduction steps", ("steps", "repro_steps")),
    ("expected", "E003", "HIGH", "expected behaviour is missing", ("expected", "expected_behavior")),
    ("actual", "E004", "HIGH", "actual behaviour is missing", ("actual", "actual_behavior")),
    ("env", "E005", "MEDIUM", "environment is missing", ("environment", "env", "browser", "os")),
    ("version", "E006", "MEDIUM", "product version or commit is missing", ("version", "build", "commit")),
    ("logs", "E007", "MEDIUM", "no logs, stack trace or error output attached", ("logs", "stacktrace", "trace", "error_output")),
    ("severity", "E008", "LOW", "severity is missing", ("severity", "priority")),
]
FALSE_WORDS = {"no", "false", "0", "n", "none", "cannot", "cant", "can't", "unreproducible"}


def text(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (list, tuple)):
        return " ".join(text(x) for x in v)
    return str(v).strip()


def first(d, keys):
    for k in keys:
        if k in d and text(d[k]):
            return d[k]
    return None


def norm_repro(v):
    if isinstance(v, bool):
        return v
    return text(v).lower() not in FALSE_WORDS and text(v) != ""


def audit_one(i, bug):
    fid = text(bug.get("id")) or f"bug#{i}"
    missing, notes, score = [], [], 0
    for key, rule, sev, msg, aliases in CHECKS:
        v = first(bug, aliases)
        ok = norm_repro(v) if key == "repro" else bool(text(v))
        if ok:
            score += 1
            continue
        missing.append({"rule": rule, "severity": sev, "field": key, "message": msg})
    has_repro = first(bug, ("has_repro", "reproducible", "repro"))
    if has_repro is not None and not norm_repro(has_repro):
        notes.append({"rule": "E010", "severity": "HIGH", "field": "repro",
                      "message": "marked as not reproducible; ask for a failing input or recording before diagnosing"})
    steps = first(bug, ("steps", "repro_steps"))
    if steps is not None:
        if isinstance(steps, list):
            n = len([s for s in steps if text(s)])
        else:
            n = len([s for s in text(steps).splitlines() if s.strip()])
        if 0 < n < 3:
            notes.append({"rule": "E011", "severity": "LOW", "field": "steps",
                          "message": f"only {n} reproduction step(s); fewer than 3 is rarely reproducible"})
    title = text(bug.get("title") or bug.get("summary"))
    if not title:
        notes.append({"rule": "E012", "severity": "LOW", "field": "title", "message": "title is empty"})
    elif len(title) < 12:
        notes.append({"rule": "E012", "severity": "LOW", "field": "title", "message": "title is too short to identify the symptom"})
    pct = round(100 * score / len(CHECKS))
    return {"id": fid, "title": title, "readiness": "ready" if pct >= 80 else "needs-info",
            "evidence_score": pct, "missing": missing, "notes": notes}


def main():
    ap = argparse.ArgumentParser(description="Score bug reports for diagnostic evidence.")
    ap.add_argument("reports", help="JSON file with a list of bug reports")
    ap.add_argument("--min-score", type=int, default=80, help="score below which a bug is needs-info (default 80)")
    ap.add_argument("--json", action="store_true", help="emit JSON")
    a = ap.parse_args()
    try:
        data = json.loads(Path(a.reports).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"error: cannot read JSON from {a.reports}: {e}", file=sys.stderr)
        sys.exit(2)
    bugs = data.get("bugs") if isinstance(data, dict) else data
    if not isinstance(bugs, list) or not all(isinstance(b, dict) for b in bugs):
        print("error: expected a list of bug objects or {\"bugs\": [...]}", file=sys.stderr)
        sys.exit(2)
    rows = []
    for i, b in enumerate(bugs, 1):
        r = audit_one(i, b)
        r["readiness"] = "ready" if r["evidence_score"] >= a.min_score else "needs-info"
        rows.append(r)
    flagged = [r for r in rows if r["missing"] or r["notes"]]
    if a.json:
        print(json.dumps({"bugs": rows, "summary": {"total": len(rows),
                          "ready": sum(1 for r in rows if r["readiness"] == "ready"),
                          "needs_info": sum(1 for r in rows if r["readiness"] == "needs-info")}}, indent=2))
    else:
        for r in rows:
            print(f"{r['id']}  score={r['evidence_score']:3d}  {r['readiness']}")
            for m in r["missing"] + r["notes"]:
                print(f"  [{m['rule']}] {m['severity']:<6} {m['message']}")
    sys.exit(1 if flagged else 0)


if __name__ == "__main__":
    main()
