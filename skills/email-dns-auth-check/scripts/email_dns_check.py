#!/usr/bin/env python3
"""Check SPF, DKIM, DMARC and MX records for a list of domains.

Input is a CSV export of DNS records with columns domain,record_type,name,value.
The `domain` column is optional: when absent it is inferred from record names
such as `_dmarc.example.com` or `s1._domainkey.example.com`. Offline only.
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

LOOKUP_MECHS = ("include:", "a", "mx", "ptr", "exists:", "redirect=")
RULES = {
    "M001": ("HIGH", "no SPF record published"),
    "M002": ("HIGH", "more than one SPF record (RFC 7208 violation)"),
    "M003": ("HIGH", "SPF exceeds the 10 DNS lookup limit"),
    "M004": ("HIGH", "SPF ends with +all or has no all mechanism"),
    "M005": ("LOW", "SPF ends with ~all (softfail) or ?all (neutral)"),
    "M006": ("HIGH", "no DMARC record published"),
    "M007": ("LOW", "DMARC policy is p=none (monitor only)"),
    "M008": ("MEDIUM", "no DKIM selector record found"),
    "M009": ("MEDIUM", "no MX record found"),
    "M010": ("LOW", "SPF uses more than one all mechanism"),
}


def infer_domain(name, rtype):
    n = name.strip().rstrip(".").lower()
    if n in ("@", ""):
        return None
    if n.startswith("_dmarc."):
        return n[len("_dmarc."):]
    if "._domainkey." in n:
        return n.split("._domainkey.", 1)[1]
    return n


def load(path):
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if not rows or not {"record_type", "value"} <= set(rows[0].keys()):
        print("error: CSV needs columns record_type,value and optionally domain,name", file=sys.stderr)
        sys.exit(2)
    out = []
    for i, r in enumerate(rows, 2):
        rtype = (r.get("record_type") or "").strip().upper()
        value = (r.get("value") or "").strip().strip('"')
        if not rtype or not value:
            continue
        name = (r.get("name") or "@").strip()
        dom = (r.get("domain") or "").strip().lower() or infer_domain(name, rtype)
        if not dom:
            print(f"error: cannot determine domain on CSV line {i}", file=sys.stderr)
            sys.exit(2)
        out.append({"domain": dom, "type": rtype, "name": name.rstrip(".").lower(), "value": value})
    if not out:
        print("error: no usable DNS records", file=sys.stderr)
        sys.exit(2)
    return out


def spf_findings(dom, recs):
    out = []
    spfs = [r for r in recs if r["type"] == "TXT" and r["value"].lower().startswith("v=spf1")]
    if not spfs:
        out.append(("M001", dom, "no TXT record starting with v=spf1"))
        return out
    if len(spfs) > 1:
        out.append(("M002", dom, f"{len(spfs)} SPF records found"))
    val = spfs[0]["value"]
    mechs = val.split()[1:]
    lookups = 0
    for m in mechs:
        ml = m.lower().rstrip(".,")
        if ml.startswith("include:"):
            lookups += 1
        elif ml.startswith("redirect="):
            lookups += 1
        elif ml.startswith(("a:", "a/", "a")) and (ml == "a" or ml.startswith(("a:", "a/"))):
            lookups += 1
        elif ml.startswith(("mx:", "mx/", "mx")) and (ml == "mx" or ml.startswith(("mx:", "mx/"))):
            lookups += 1
        elif ml.startswith("ptr"):
            lookups += 1
        elif ml.startswith("exists:"):
            lookups += 1
    if lookups > 10:
        out.append(("M003", dom, f"{lookups} DNS lookup mechanisms in SPF"))
    alls = [m.lower() for m in mechs if re.fullmatch(r"[+\-~?]?all", m.lower())]
    if len(alls) > 1:
        out.append(("M010", dom, f"all mechanisms: {' '.join(alls)}"))
    if not alls:
        out.append(("M004", dom, "SPF has no all mechanism"))
    else:
        last = alls[-1]
        if last == "+all" or last == "all":
            out.append(("M004", dom, f"SPF ends with {last}"))
        elif last in ("~all", "?all"):
            out.append(("M005", dom, f"SPF ends with {last}"))
    return out


def audit(records):
    by_domain = {}
    for r in records:
        by_domain.setdefault(r["domain"], []).append(r)
    findings, summary = [], {}
    for dom in sorted(by_domain):
        recs = by_domain[dom]
        rows = spf_findings(dom, recs)
        dmarc = [r for r in recs if r["type"] == "TXT" and "_dmarc" in r["name"] and "v=dmarc1" in r["value"].lower()]
        if not dmarc:
            rows.append(("M006", dom, "no _dmarc TXT record with v=DMARC1"))
        elif re.search(r"(?i)\bp\s*=\s*none\b", dmarc[0]["value"]):
            rows.append(("M007", dom, dmarc[0]["value"][:120]))
        dkim = [r for r in recs if r["type"] == "TXT" and "_domainkey" in r["name"]]
        if not dkim:
            rows.append(("M008", dom, "no *_domainkey TXT record"))
        if not any(r["type"] in ("MX", "mx") for r in recs):
            rows.append(("M009", dom, "no MX record"))
        for rule, target, detail in rows:
            sev, msg = RULES[rule]
            findings.append({"rule": rule, "severity": sev, "target": target,
                             "message": msg, "detail": detail})
        summary[dom] = {"records": len(recs), "findings": len(rows)}
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    findings.sort(key=lambda f: (order[f["severity"]], f["target"], f["rule"]))
    return findings, summary


def main():
    ap = argparse.ArgumentParser(description="Check SPF/DKIM/DMARC/MX records in a DNS CSV export.")
    ap.add_argument("records", help="CSV with record_type,value and optionally domain,name")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        records = load(a.records)
    except OSError as e:
        print(f"error: cannot read {a.records}: {e}", file=sys.stderr)
        sys.exit(2)
    findings, summary = audit(records)
    if a.json:
        print(json.dumps({"domains": summary, "findings": findings}, indent=2))
    else:
        print(f"domains: {len(summary)}  findings: {len(findings)}")
        for f in findings:
            print(f"[{f['rule']}] {f['severity']:<6} {f['target']}: {f['message']} ({f['detail']})")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
