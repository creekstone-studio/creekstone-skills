#!/usr/bin/env python3
"""Build a dunning timeline (retries, grace end, suspension, cancellation) for failed invoices.

Usage:
  python3 dunning_timeline.py invoices.csv [--retry-days 1,3,7] [--grace-days 7] [--cancel-days 14] [--as-of YYYY-MM-DD] [--json]
Exit codes: 0 = no failed invoice needs action, 1 = at least one failed invoice in dunning, 2 = input error.
CSV columns: invoice_id,customer,amount,failed_date[,currency]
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
    ap.add_argument("--retry-days", default="1,3,7")
    ap.add_argument("--grace-days", type=int, default=7)
    ap.add_argument("--cancel-days", type=int, default=14)
    ap.add_argument("--as-of", default=None)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        as_of = D.fromisoformat(a.as_of) if a.as_of else D.today()
        retries = [int(x) for x in a.retry_days.split(",") if x.strip()]
        if not retries or any(r <= 0 for r in retries) or retries != sorted(set(retries)):
            raise ValueError("--retry-days must be strictly increasing positive integers")
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    try:
        with open(a.csv_path, newline="", encoding="utf-8-sig") as fh:
            rows = list(csv.DictReader(fh))
        if not rows:
            raise ValueError("empty CSV")
        for col in ("invoice_id", "customer", "amount", "failed_date"):
            if col not in rows[0]:
                raise ValueError(f"missing column {col}")
    except (OSError, ValueError, csv.Error) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    errors, timelines, flagged = [], [], False
    for i, r in enumerate(rows, start=2):
        try:
            failed = D.fromisoformat(r["failed_date"].strip())
            amount = float(r["amount"])
            if amount < 0:
                raise ValueError("negative amount")
        except ValueError as e:
            errors.append({"row": i, "error": str(e)})
            continue
        events = []
        for n, off in enumerate(retries, start=1):
            d = failed + dt.timedelta(days=off)
            events.append({"date": d.isoformat(), "event": f"retry_{n}",
                           "status": "done" if d < as_of else ("today" if d == as_of else "pending")})
        grace_end = failed + dt.timedelta(days=a.grace_days)
        cancel_at = failed + dt.timedelta(days=max(a.cancel_days, a.grace_days))
        events.append({"date": grace_end.isoformat(), "event": "grace_end",
                       "status": "done" if grace_end <= as_of else "pending"})
        events.append({"date": cancel_at.isoformat(), "event": "cancel_subscription",
                       "status": "done" if cancel_at <= as_of else "pending"})
        events.sort(key=lambda e: (e["date"], e["event"]))
        if as_of >= cancel_at:
            stage = "CANCEL_DUE"
        elif as_of >= grace_end:
            stage = "GRACE_ENDED"
        elif as_of >= failed:
            stage = "RETRYING"
        else:
            stage = "SCHEDULED"
        if stage != "SCHEDULED":
            flagged = True
        timeline = {"invoice_id": r["invoice_id"].strip(), "customer": r["customer"].strip(),
                    "amount": round(amount, 2), "currency": (r.get("currency") or "CNY").strip(),
                    "failed_date": failed.isoformat(), "stage": stage,
                    "next_event": next((e for e in events if e["status"] != "done"), None),
                    "events": events}
        timelines.append(timeline)

    timelines.sort(key=lambda t: (t["failed_date"], t["invoice_id"]))
    result = {"as_of": as_of.isoformat(), "retry_offsets": retries, "grace_days": a.grace_days,
              "cancel_days": a.cancel_days, "invoices": timelines,
              "row_errors": errors, "flagged": flagged or bool(errors)}
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for t in timelines:
            nxt = t["next_event"]
            print(f"{t['invoice_id']} {t['customer']} {t['amount']:.2f} failed {t['failed_date']} [{t['stage']}]" +
                  (f" next: {nxt['event']} on {nxt['date']}" if nxt else " complete"))
        for e in errors:
            print(f"ERROR row {e['row']}: {e['error']}")
    return 1 if result["flagged"] else 0


if __name__ == "__main__":
    sys.exit(main())
