#!/usr/bin/env python3
"""Audit HTTP response cache headers from a CSV export.

Columns: url,status,cache_control,etag,last_modified,content_type
Flags conflicting directives, cacheable sensitive paths, short-lived
static assets, missing validators and missing headers. Offline only.
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

SENSITIVE = ("/account", "/admin", "/api/me", "/cart", "/checkout", "/order", "/profile", "/settings", "/billing", "/password")
STATIC_EXT = (".js", ".css", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".woff", ".woff2", ".ico", ".webp", ".map")
RULES = {
    "H001": ("MEDIUM", "response has no Cache-Control header"),
    "H002": ("HIGH", "no-store combined with max-age or s-maxage"),
    "H003": ("MEDIUM", "both private and public in Cache-Control"),
    "H004": ("HIGH", "sensitive path is cacheable without private or no-store"),
    "H005": ("MEDIUM", "static asset max-age below one day"),
    "H006": ("LOW", "long-lived immutable static asset is missing immutable"),
    "H007": ("LOW", "no ETag or Last-Modified validator with a positive max-age"),
    "H008": ("LOW", "max-age=0 without must-revalidate or no-cache"),
    "H009": ("LOW", "static asset served with no-store"),
}
REQUIRED = ("url", "cache_control")


def parse_cc(cc):
    d = {}
    for part in (cc or "").split(","):
        part = part.strip()
        if not part:
            continue
        if "=" in part:
            k, v = part.split("=", 1)
            d[k.strip().lower()] = v.strip().strip('"')
        else:
            d[part.lower()] = True
    return d


def num(v):
    try:
        return int(str(v).strip())
    except (TypeError, ValueError):
        return None


def audit(rows):
    findings = []
    def add(rule, target, detail=""):
        sev, msg = RULES[rule]
        item = {"rule": rule, "severity": sev, "target": target, "message": msg}
        if detail:
            item["detail"] = detail
        findings.append(item)
    for r in rows:
        url = (r.get("url") or "").strip()
        if not url:
            continue
        cc_raw = (r.get("cache_control") or "").strip()
        cc = parse_cc(cc_raw)
        path = re.sub(r"^https?://[^/]+", "", url).split("?")[0].lower()
        is_static = path.endswith(STATIC_EXT)
        max_age = num(cc.get("max-age")) if "max-age" in cc else None
        s_maxage = num(cc.get("s-maxage")) if "s-maxage" in cc else None
        has_store = "no-store" in cc
        if not cc_raw:
            add("H001", url)
        if has_store and (max_age is not None or s_maxage is not None):
            add("H002", url, cc_raw)
        if "private" in cc and "public" in cc:
            add("H003", url, cc_raw)
        if any(k in path for k in SENSITIVE):
            if not (has_store or "private" in cc):
                if "public" in cc or s_maxage is not None or (max_age and max_age > 0) or not cc_raw:
                    add("H004", url, cc_raw or "no Cache-Control")
        if is_static:
            if has_store:
                add("H009", url, cc_raw)
            elif max_age is not None:
                if max_age < 86400:
                    add("H005", url, f"max-age={max_age}")
                if max_age >= 31536000 and "immutable" not in cc:
                    add("H006", url, f"max-age={max_age}")
        has_validator = bool((r.get("etag") or "").strip() or (r.get("last_modified") or "").strip())
        if not has_validator and (max_age is not None and max_age > 0):
            add("H007", url, f"max-age={max_age}")
        if max_age == 0 and not any(k in cc for k in ("must-revalidate", "no-cache", "no-store", "private")):
            add("H008", url, cc_raw)
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    findings.sort(key=lambda f: (order[f["severity"]], f["target"], f["rule"]))
    return findings


def main():
    ap = argparse.ArgumentParser(description="Audit HTTP cache headers in a CSV export.")
    ap.add_argument("responses", help="CSV with url,status,cache_control,etag,last_modified,content_type")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        with open(a.responses, newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            if not set(REQUIRED) <= set(reader.fieldnames or []):
                print("error: CSV needs at least columns url,cache_control", file=sys.stderr)
                sys.exit(2)
            rows = list(reader)
    except OSError as e:
        print(f"error: cannot read {a.responses}: {e}", file=sys.stderr)
        sys.exit(2)
    rows = [r for r in rows if (r.get("url") or "").strip()]
    if not rows:
        print("error: no response rows found", file=sys.stderr)
        sys.exit(2)
    findings = audit(rows)
    if a.json:
        print(json.dumps({"responses": len(rows), "findings": findings}, indent=2))
    else:
        print(f"responses: {len(rows)}  findings: {len(findings)}")
        for f in findings:
            extra = f" ({f['detail']})" if f.get("detail") else ""
            print(f"[{f['rule']}] {f['severity']:<6} {f['target']}: {f['message']}{extra}")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
