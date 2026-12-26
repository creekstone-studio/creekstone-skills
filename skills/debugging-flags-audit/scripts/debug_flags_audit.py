#!/usr/bin/env python3
"""Find debugging switches and loose CORS left enabled in config files.

Accepts a CSV with columns key,value (optional file,env) or a .env style
KEY=VALUE file. Flags debug/verbose toggles, debug log levels, profiler
or dev endpoints, wildcard CORS and framework debug flags. Offline only.
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

DEBUG_KEY = re.compile(r"(?i)(^|_)(DEBUG|VERBOSE|TRACE|DEV|DEVELOPMENT)($|_)")
FRAMEWORK_DEBUG = {"FLASK_DEBUG", "APP_DEBUG", "DJANGO_DEBUG", "DEBUG_MODE", "NODE_ENV"}
DEV_ENDPOINT = re.compile(r"(?i)(DEV_?ENDPOINT|PPROF|PROFIL(ER|ING)|PLAYGROUND|SWAGGER_UI|DEBUG_TOOLBAR|ACTUATOR)")
LOG_LEVEL_KEYS = re.compile(r"(?i)(LOG_LEVEL|LOGLEVEL|LOG_LEVEL_ROOT|LOGGING_LEVEL)")
TRUEISH = {"true", "1", "yes", "on", "enabled"}
FALSEISH = {"false", "0", "no", "off", ""}
RULES = {
    "D001": ("HIGH", "debug or verbose switch is enabled"),
    "D002": ("MEDIUM", "log level left at debug/trace"),
    "D003": ("HIGH", "developer or profiling endpoint enabled"),
    "D004": ("HIGH", "CORS allows every origin"),
    "D005": ("HIGH", "framework debug flag is on"),
    "D006": ("LOW", "value looks like a committed secret"),
}
SECRET_RE = re.compile(r"(?i)^(sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|[A-Za-z0-9+/]{32,}={0,2})$")


def load_csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if rows and not ({"key", "value"} <= set(rows[0].keys())):
        print("error: CSV needs columns key,value (file and env optional)", file=sys.stderr)
        sys.exit(2)
    out = []
    for i, r in enumerate(rows, 2):
        k = (r.get("key") or "").strip()
        if not k:
            print(f"error: blank key on CSV line {i}", file=sys.stderr)
            sys.exit(2)
        out.append({"key": k, "value": (r.get("value") or "").strip(),
                    "file": (r.get("file") or "config").strip(), "line": i})
    return out


def load_env(path):
    out = []
    for i, raw in enumerate(Path(path).read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out.append({"key": k.strip().removeprefix("export ").strip(), "value": v.strip().strip("'\""),
                    "file": Path(path).name, "line": i})
    return out


def audit(entries, env):
    findings = []
    def add(rule, target, evidence):
        sev, msg = RULES[rule]
        findings.append({"rule": rule, "severity": sev, "target": target,
                         "message": msg, "evidence": evidence})
    for e in entries:
        k, v = e["key"], e["value"]
        ku, vl = k.upper(), v.lower()
        if ku == "NODE_ENV":
            if vl not in ("production", "prod") and vl not in FALSEISH:
                add("D005", f"{e['file']}:{e['line']} {k}", v)
            continue
        if LOG_LEVEL_KEYS.search(ku) or ku.endswith("LOG_LEVEL"):
            if vl in ("debug", "trace", "all", "verbose"):
                add("D002", f"{e['file']}:{e['line']} {k}", v)
            continue
        if DEV_ENDPOINT.search(ku) and vl in TRUEISH:
            add("D003", f"{e['file']}:{e['line']} {k}", v)
            continue
        if "CORS" in ku and ("ORIGIN" in ku or ku.endswith("CORS")):
            if v.strip() in ("*", ".*") or "*" in [x.strip() for x in v.split(",")]:
                add("D004", f"{e['file']}:{e['line']} {k}", v)
            continue
        if (DEBUG_KEY.search(ku) or ku in FRAMEWORK_DEBUG) and vl in TRUEISH:
            rule = "D005" if ku in FRAMEWORK_DEBUG else "D001"
            add(rule, f"{e['file']}:{e['line']} {k}", v)
            continue
        if re.search(r"(?i)(SECRET|TOKEN|API_KEY|PASSWORD|PRIVATE_KEY)", ku) and SECRET_RE.match(v):
            add("D006", f"{e['file']}:{e['line']} {k}", "value redacted (len %d)" % len(v))
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    findings.sort(key=lambda f: (order[f["severity"]], f["rule"], f["target"]))
    return findings


def main():
    ap = argparse.ArgumentParser(description="Audit config entries for leftover debugging switches.")
    ap.add_argument("file", help="CSV file with key,value[,file,env] or a .env file")
    ap.add_argument("--env", default="production", choices=["production", "staging", "development"],
                    help="deployment context noted in output (default production)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    p = Path(a.file)
    try:
        if p.suffix.lower() == ".csv":
            entries = load_csv(p)
        else:
            entries = load_env(p)
    except OSError as e:
        print(f"error: cannot read {a.file}: {e}", file=sys.stderr)
        sys.exit(2)
    if not entries:
        print("error: no key/value entries found", file=sys.stderr)
        sys.exit(2)
    findings = audit(entries, a.env)
    kept = len(entries) - len(findings)
    if a.json:
        print(json.dumps({"env": a.env, "entries": len(entries), "clean": max(kept, 0),
                          "findings": findings}, indent=2))
    else:
        print(f"config entries: {len(entries)}  env: {a.env}  findings: {len(findings)}")
        for f in findings:
            print(f"[{f['rule']}] {f['severity']:<6} {f['target']}: {f['message']} -> {f['evidence']}")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
