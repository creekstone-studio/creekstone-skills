#!/usr/bin/env python3
"""Audit interview scorecards for missing rounds, blank required items and wide disagreement.

Usage:
  python3 scorecard_audit.py scorecards.csv [--rounds 3] [--spread 2] [--json]
Exit codes: 0 = complete and consistent, 1 = at least one gap, 2 = input error.
CSV columns: candidate,interviewer,round,required_items,scored_items,score
  required_items / scored_items are semicolon separated lists; score is numeric.
"""
import argparse
import csv
import json
import sys
from collections import defaultdict


def split_items(s):
    return [x.strip() for x in str(s or "").split(";") if x.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv_path")
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--spread", type=float, default=2.0)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.rounds < 1:
        print("error: --rounds must be >= 1", file=sys.stderr)
        return 2
    try:
        with open(a.csv_path, newline="", encoding="utf-8-sig") as fh:
            rows = list(csv.DictReader(fh))
        if not rows:
            raise ValueError("empty CSV")
        for col in ("candidate", "interviewer", "round", "required_items", "scored_items", "score"):
            if col not in rows[0]:
                raise ValueError(f"missing column {col}")
    except (OSError, ValueError, csv.Error) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    errors, rows_out = [], []
    by_cand = defaultdict(list)
    for i, r in enumerate(rows, start=2):
        try:
            rnd = int(str(r["round"]).strip())
            score = float(str(r["score"]).strip())
        except ValueError:
            errors.append({"row": i, "error": "round must be an integer and score numeric"})
            continue
        if not 1 <= rnd <= a.rounds:
            errors.append({"row": i, "error": f"round {rnd} outside 1..{a.rounds}"})
            continue
        req, got = split_items(r["required_items"]), split_items(r["scored_items"])
        missing = sorted(set(req) - set(got))
        extra = sorted(set(got) - set(req))
        item = {"candidate": r["candidate"].strip(), "interviewer": r["interviewer"].strip(),
                "round": rnd, "score": score, "missing_items": missing, "unknown_items": extra,
                "issues": [x for x in ("MISSING_REQUIRED_ITEMS" if missing else "",
                                       "UNKNOWN_ITEMS" if extra else "") if x]}
        rows_out.append(item)
        by_cand[item["candidate"]].append(item)

    candidates = []
    flagged = bool(errors)
    for cand, items in sorted(by_cand.items()):
        rounds_done = sorted({x["round"] for x in items})
        missing_rounds = [n for n in range(1, a.rounds + 1) if n not in rounds_done]
        scores = [x["score"] for x in items]
        spread = round(max(scores) - min(scores), 2) if scores else 0.0
        item_issues = sum(len(x["missing_items"]) + len(x["unknown_items"]) for x in items)
        flags = []
        if missing_rounds:
            flags.append("MISSING_ROUNDS")
        if item_issues:
            flags.append("INCOMPLETE_SCORECARDS")
        if spread > a.spread:
            flags.append("DISAGREEMENT")
        if flags:
            flagged = True
        candidates.append({"candidate": cand, "rounds_done": rounds_done,
                           "missing_rounds": missing_rounds, "score_spread": spread,
                           "blank_or_unknown_items": item_issues, "flags": flags})
    for r in rows_out:
        if r["issues"]:
            flagged = True

    result = {"rounds_expected": a.rounds, "spread_threshold": a.spread, "candidates": candidates,
              "rows": rows_out, "row_errors": errors, "flagged": flagged}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for c in candidates:
            mark = "! " if c["flags"] else "  "
            print(f"{mark}{c['candidate']}: rounds {c['rounds_done']}, spread {c['score_spread']}, flags {c['flags']}")
        for e in errors:
            print(f"ERROR row {e['row']}: {e['error']}")
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main())
