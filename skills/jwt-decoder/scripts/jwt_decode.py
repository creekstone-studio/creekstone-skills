#!/usr/bin/env python3
"""Decode a JWT offline without verifying its signature, and flag common risks.

Read-only, offline, Python standard library only.
Exit codes: 0 no errors, 1 security/validity findings, 2 malformed token or usage error.
"""
import argparse
import base64
import datetime as dt
import json
import re
import sys

SENSITIVE = re.compile(r"(?i)(password|passwd|secret|ssn|card_number|credit_card|private_key)")


def b64url_decode(seg):
    seg = seg + "=" * (-len(seg) % 4)
    return base64.urlsafe_b64decode(seg.encode("ascii"))


def parse_ts(v):
    if isinstance(v, (int, float)):
        return dt.datetime.fromtimestamp(v, tz=dt.timezone.utc)
    return None


def decode(token, now=None):
    parts = token.strip().split(".")
    if len(parts) != 3:
        raise ValueError("JWT must have exactly three dot-separated segments")
    header = json.loads(b64url_decode(parts[0]))
    payload = json.loads(b64url_decode(parts[1]))
    if not isinstance(header, dict) or not isinstance(payload, dict):
        raise ValueError("JWT header and payload must be JSON objects")
    now = now or dt.datetime.now(dt.timezone.utc)
    findings = []

    def add(code, sev, msg):
        findings.append({"code": code, "severity": sev, "message": msg})

    alg = str(header.get("alg", ""))
    if alg.lower() == "none" or not alg:
        add("J001", "error", "alg is 'none' or missing: signature verification is disabled")
    exp = parse_ts(payload.get("exp"))
    nbf = parse_ts(payload.get("nbf"))
    iat = parse_ts(payload.get("iat"))
    if exp:
        if exp < now:
            add("J002", "error", f"token expired at {exp.isoformat()}")
    else:
        add("J006", "warning", "no exp claim: token never expires if accepted")
    if nbf and nbf > now:
        add("J003", "error", f"token not valid before {nbf.isoformat()}")
    if iat and iat > now:
        add("J004", "warning", f"iat is in the future: {iat.isoformat()}")
    for k in payload:
        if SENSITIVE.search(str(k)):
            add("J005", "warning", f"payload carries a sensitive-looking claim: {k!r}")
    if "iss" not in payload:
        add("J007", "info", "no iss claim: issuer is not asserted")
    if "aud" not in payload:
        add("J007", "info", "no aud claim: intended audience is not asserted")
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {
        "header": header, "payload": payload,
        "signature_present": bool(parts[2]),
        "signature_verified": False,
        "expires_at": exp.isoformat() if exp else None,
        "errors": errors, "findings": findings,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("token", nargs="?", help="JWT string, or '-' to read from stdin")
    ap.add_argument("--now", help="ISO-8601 UTC timestamp to evaluate time claims against")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    tok = sys.stdin.read().strip() if args.token == "-" else args.token
    if not tok:
        ap.error("provide a JWT or '-'")
    now = None
    if args.now:
        try:
            now = dt.datetime.fromisoformat(args.now.replace("Z", "+00:00"))
            if now.tzinfo is None:
                now = now.replace(tzinfo=dt.timezone.utc)
        except ValueError:
            print(f"invalid --now: {args.now}", file=sys.stderr)
            return 2
    try:
        rep = decode(tok, now)
    except (ValueError, json.JSONDecodeError, UnicodeDecodeError) as e:
        print(f"malformed JWT: {e}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(rep, indent=2, ensure_ascii=False))
    else:
        print("header:  " + json.dumps(rep["header"], sort_keys=True))
        print("payload: " + json.dumps(rep["payload"], sort_keys=True))
        print(f"signature_present={rep['signature_present']} signature_verified=False errors={rep['errors']}")
        for f in rep["findings"]:
            print(f"  [{f['severity']:<7}] {f['code']} {f['message']}")
    return 1 if rep["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
