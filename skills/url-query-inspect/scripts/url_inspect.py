#!/usr/bin/env python3
"""url-query-inspect: offline URL decomposition and query-string safety audit."""
import argparse
import json
import re
import sys
from collections import Counter
from urllib.parse import parse_qsl, unquote, urlsplit

TRACKING = re.compile(r"^(utm_[a-z]+|fbclid|gclid|msclkid|mc_cid|mc_eid|igshid|_ga|_gl|ref_src)$", re.I)
SENSITIVE = re.compile(r"(token|api[_-]?key|access[_-]?key|secret|password|passwd|session|auth|sig|signature)", re.I)
PCT_BAD = re.compile(r"%(?![0-9A-Fa-f]{2})")


def main():
    ap = argparse.ArgumentParser(description="Inspect URL structure and audit query parameters offline.")
    ap.add_argument("urls", nargs="+", help="one or more URLs")
    ap.add_argument("--json", action="store_true", help="emit structured JSON report")
    args = ap.parse_args()

    reports = []
    for url in args.urls:
        findings = []
        try:
            parts = urlsplit(url.strip())
            if not parts.scheme or not parts.netloc:
                raise ValueError("missing scheme or host")
            pairs = parse_qsl(parts.query, keep_blank_values=True)
        except ValueError as e:
            print(f"error: {e}", file=sys.stderr)
            return 2

        host = parts.hostname or ""
        if parts.scheme.lower() != "https" and host not in ("localhost", "127.0.0.1", "::1"):
            findings.append(dict(code="U001", severity="MEDIUM", message=f"non-HTTPS scheme {parts.scheme!r}"))
        if parts.username is not None:
            findings.append(dict(code="U006", severity="HIGH", message="credentials embedded in URL userinfo"))
        if PCT_BAD.search(parts.query) or PCT_BAD.search(parts.path):
            findings.append(dict(code="U002", severity="HIGH", message="malformed percent-encoding"))
        if "%25" in parts.query:
            findings.append(dict(code="U002", severity="MEDIUM", message="possibly double-encoded query string"))

        counts = Counter(k for k, _ in pairs)
        for k, n in counts.items():
            if n > 1:
                findings.append(dict(code="U003", severity="MEDIUM", message=f"duplicate query parameter {k!r} ({n}x)"))
        for k, v in pairs:
            if TRACKING.match(k):
                findings.append(dict(code="U004", severity="INFO", message=f"tracking parameter {k!r}"))
            if SENSITIVE.search(k):
                findings.append(dict(code="U005", severity="HIGH", message=f"sensitive value in query parameter {k!r}"))
            if v == "":
                findings.append(dict(code="U007", severity="INFO", message=f"empty value for {k!r}"))
        reports.append({
            "url": url,
            "components": {
                "scheme": parts.scheme, "host": host, "port": parts.port,
                "path": parts.path or "/", "fragment": unquote(parts.fragment),
                "query": [{"key": k, "value": "<redacted>" if SENSITIVE.search(k) else v} for k, v in pairs],
            },
            "findings": findings,
        })

    if args.json:
        print(json.dumps({"count": len(reports), "reports": reports}, ensure_ascii=False, indent=2))
    else:
        for r in reports:
            c = r["components"]
            print(f"{c['scheme']}://{c['host']}{':' + str(c['port']) if c['port'] else ''}{c['path']} "
                  f"({len(c['query'])} params, {len(r['findings'])} findings)")
            for f in r["findings"]:
                print(f"  [{f['code']}] {f['message']}")
    return 0 if not any(r["findings"] for r in reports) else 1


if __name__ == "__main__":
    sys.exit(main())
