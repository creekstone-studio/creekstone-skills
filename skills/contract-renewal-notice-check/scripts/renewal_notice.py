#!/usr/bin/env python3
"""Track contract renewal notice deadlines and flag missed or upcoming notice windows.

Usage:
  python3 renewal_notice.py contracts.csv [--as-of YYYY-MM-DD] [--window 30] [--json]
Exit codes: 0 = nothing due and nothing missed, 1 = notice due soon / missed / expired, 2 = input error.
CSV columns: contract_id,counterparty,end_date,renewal_mode(auto|none),notice_days[,start_date]
"""
import argparse
import csv
import datetime as dt
import json
import sys

D = dt.date


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv_path")
    ap.add_argument("--as-of", default=None)
    ap.add_argument("--window", type=int, default=30)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        as_of = D.fromisoformat(a.as_of) if a.as_of else D.today()
    except ValueError:
        print("error: --as-of must be YYYY-MM-DD", file=sys.stderr)
        return 2
    try:
        with open(a.csv_path, newline="", encoding="utf-8-sig") as fh:
            rows = list(csv.DictReader(fh))
        if not rows:
            raise ValueError("empty CSV")
        for col in ("contract_id", "counterparty", "end_date", "renewal_mode", "notice_days"):
            if col not in rows[0]:
                raise ValueError(f"missing column {col}")
    except (OSError, ValueError, csv.Error) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    errors, out, flagged = [], [], False
    for i, r in enumerate(rows, start=2):
        try:
            end = D.fromisoformat(r["end_date"].strip())
            notice = int(str(r["notice_days"]).strip())
            if notice < 0:
                raise ValueError("negative notice_days")
        except ValueError as e:
            errors.append({"row": i, "contract_id": r.get("contract_id", ""), "error": str(e)})
            continue
        mode = r["renewal_mode"].strip().lower()
        if mode not in ("auto", "none"):
            errors.append({"row": i, "contract_id": r["contract_id"], "error": "renewal_mode must be auto or none"})
            continue
        deadline = end - dt.timedelta(days=notice)
        days_to_deadline = (deadline - as_of).days
        days_to_end = (end - as_of).days
        status = "OK"
        if days_to_end < 0:
            status = "EXPIRED"
        elif mode == "auto":
            if days_to_deadline < 0:
                status = "SILENT_RENEWAL_RISK"
            elif days_to_deadline <= a.window:
                status = "NOTICE_DUE_SOON"
        else:
            if 0 <= days_to_deadline <= a.window:
                status = "NON_RENEWAL_NOTICE_DUE"
        if status != "OK":
            flagged = True
        out.append({"contract_id": r["contract_id"].strip(), "counterparty": r["counterparty"].strip(),
                    "end_date": end.isoformat(), "renewal_mode": mode, "notice_days": notice,
                    "notice_deadline": deadline.isoformat(),
                    "days_to_deadline": days_to_deadline, "days_to_end": days_to_end,
                    "status": status})

    out.sort(key=lambda x: (x["notice_deadline"], x["contract_id"]))
    result = {"as_of": as_of.isoformat(), "window_days": a.window, "contracts": out,
              "row_errors": errors, "flagged": flagged or bool(errors)}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"as of {as_of.isoformat()} (window {a.window} days)")
        for c in out:
            mark = "! " if c["status"] != "OK" else "  "
            print(f"{mark}{c['contract_id']} {c['counterparty']}: ends {c['end_date']}, notice deadline {c['notice_deadline']}, {c['status']}")
        for e in errors:
            print(f"ERROR row {e['row']}: {e['error']}")
    return 1 if result["flagged"] else 0


if __name__ == "__main__":
    sys.exit(main())
