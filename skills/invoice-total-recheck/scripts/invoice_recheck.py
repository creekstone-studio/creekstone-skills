#!/usr/bin/env python3
"""Recompute invoice line items and totals from a CSV export.

Columns: invoice_id,line_no,description,qty,unit_price,discount,tax_rate,stated_total
Each line is recomputed as qty*unit_price - discount plus tax; the invoice
statement total is compared with the recomputed sum. Flags mismatched
totals, negative lines, duplicate lines, excessive discounts, odd tax
rates and missing statement totals. Offline, read-only, standard library.
"""
import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

RULES = {
    "I001": ("HIGH", "stated total does not match recomputed total"),
    "I002": ("HIGH", "non-positive quantity or negative unit price"),
    "I003": ("MEDIUM", "duplicate line within the same invoice"),
    "I004": ("HIGH", "discount exceeds line gross amount"),
    "I005": ("LOW", "tax rate outside 0-30% or differs across lines"),
    "I006": ("LOW", "stated total is missing or inconsistent across rows"),
    "I007": ("MEDIUM", "non-numeric quantity, price, discount or tax rate"),
    "I008": ("LOW", "invoice has no line items"),
}
REQUIRED = ("invoice_id", "line_no", "description", "qty", "unit_price", "discount", "tax_rate", "stated_total")


def num(s):
    s = (s or "").strip().replace(",", "")
    if s == "":
        return None
    try:
        return float(s)
    except ValueError:
        return "bad"


def load(path):
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        cols = set(reader.fieldnames or [])
        if not set(REQUIRED) <= cols:
            missing = [c for c in REQUIRED if c not in cols]
            print(f"error: CSV missing columns: {', '.join(missing)}", file=sys.stderr)
            sys.exit(2)
        return list(reader)


def audit(rows):
    findings, invoices = [], defaultdict(list)
    def add(rule, target, detail=""):
        sev, msg = RULES[rule]
        item = {"rule": rule, "severity": sev, "target": target, "message": msg}
        if detail:
            item["detail"] = detail
        findings.append(item)
    for i, r in enumerate(rows, 2):
        inv = (r.get("invoice_id") or "").strip()
        if not inv:
            add("I008", f"line {i}", "row without invoice_id")
            continue
        invoices[inv].append((i, r))
    for inv in sorted(invoices):
        rows_i = invoices[inv]
        if not rows_i:
            add("I008", inv)
            continue
        expected_total, stated_values, seen_keys, rates, bad_lines = 0.0, [], set(), [], 0
        for i, r in rows_i:
            qty, price, disc, rate, stated = (num(r[k]) for k in ("qty", "unit_price", "discount", "tax_rate", "stated_total"))
            lt = f"line {r.get('line_no', i)}"
            if "bad" in (qty, price, disc, rate) or qty is None or price is None or disc is None or rate is None:
                add("I007", f"{inv}/{lt}", f"row {i}")
                bad_lines += 1
                continue
            if stated not in (None, "bad"):
                stated_values.append(stated)
            if qty <= 0 or price < 0:
                add("I002", f"{inv}/{lt}", f"qty={qty:g} price={price:g}")
            gross = qty * price
            if qty > 0 and price >= 0 and disc > gross + 1e-9:
                add("I004", f"{inv}/{lt}", f"discount {disc:.2f} > gross {gross:.2f}")
            if rate < 0 or rate > 0.3:
                add("I005", f"{inv}/{lt}", f"tax_rate={rate:g}")
            rates.append(round(rate, 4))
            key = ((r.get("description") or "").strip().lower(), round(qty, 6), round(price, 6))
            if key in seen_keys:
                add("I003", f"{inv}/{lt}", f"duplicate of: {key[0]} x{key[1]:g} @ {key[2]:g}")
            seen_keys.add(key)
            net = gross - disc
            tax = round(net * rate + 1e-9, 2)
            expected_total += net + tax
        if not rows_i or bad_lines == len(rows_i):
            continue
        expected_total = round(expected_total + 1e-9, 2)
        if not stated_values:
            add("I006", inv, "no stated_total supplied")
            stated = None
        else:
            stated = stated_values[0]
            if len({round(v, 2) for v in stated_values}) > 1:
                add("I006", inv, "stated_total differs between rows: " + ", ".join(f"{v:.2f}" for v in sorted(set(stated_values))))
            if abs(stated - expected_total) > 0.011:
                add("I001", inv, f"stated {stated:.2f} vs recomputed {expected_total:.2f} (diff {stated - expected_total:+.2f})")
        if len(rates) > 1 and max(rates) - min(rates) > 0.05:
            add("I005", inv, "tax rate spread across lines: " + ", ".join(f"{x:g}" for x in sorted(set(rates))))
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    findings.sort(key=lambda f: (order[f["severity"]], f["target"], f["rule"]))
    return findings, {"invoices": len(invoices), "rows": len(rows)}


def main():
    ap = argparse.ArgumentParser(description="Recheck invoice arithmetic from a CSV export.")
    ap.add_argument("invoices", help="CSV file with invoice line items")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        rows = load(a.invoices)
    except OSError as e:
        print(f"error: cannot read {a.invoices}: {e}", file=sys.stderr)
        sys.exit(2)
    if not rows:
        print("error: no invoice rows found", file=sys.stderr)
        sys.exit(2)
    findings, meta = audit(rows)
    if a.json:
        print(json.dumps({"summary": meta, "findings": findings}, indent=2))
    else:
        print(f"invoices: {meta['invoices']}  rows: {meta['rows']}  findings: {len(findings)}")
        for f in findings:
            extra = f" ({f['detail']})" if f.get("detail") else ""
            print(f"[{f['rule']}] {f['severity']:<6} {f['target']}: {f['message']}{extra}")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
