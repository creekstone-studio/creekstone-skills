#!/usr/bin/env python3
"""password-entropy-audit: offline password strength and entropy assessment."""
import argparse
import json
import math
import re
import sys
from pathlib import Path

COMMON = {
    "password", "password1", "password123", "passw0rd", "admin", "admin123", "root", "toor",
    "qwerty", "qwerty123", "qwertyuiop", "123456", "1234567", "12345678", "123456789", "1234567890",
    "111111", "000000", "abc123", "abcd1234", "letmein", "welcome", "welcome1", "iloveyou",
    "monkey", "dragon", "sunshine", "princess", "football", "baseball", "master", "shadow",
    "superman", "batman", "trustno1", "starwars", "p@ssw0rd", "p@ssword", "changeme", "default",
    "secret", "test123", "guest", "user", "login", "access", "security", "server", "company",
}
KEYBOARD = ["qwertyuiop", "asdfghjkl", "zxcvbnm", "1234567890", "abcdefghijklmnopqrstuvwxyz"]
CLASSES = [(r"[a-z]", "lower"), (r"[A-Z]", "upper"), (r"\d", "digit"), (r"[^A-Za-z0-9]", "symbol")]


def pool_size(pw):
    pool = 0
    for pat, _ in CLASSES:
        if re.search(pat, pw):
            pool += {"lower": 26, "upper": 26, "digit": 10, "symbol": 33}[
                next(name for p, name in CLASSES if p == pat)]
    return pool


def has_sequence(pw):
    low = pw.lower()
    for row in KEYBOARD:
        for direction in (row, row[::-1]):
            for i in range(len(direction) - 3):
                if direction[i:i + 4] in low:
                    return True
    return bool(re.search(r"(0123|1234|2345|3456|4567|5678|6789|abcd|bcde|cdef|defg)", low))


def has_repeat(pw):
    if re.search(r"(.)\1{2,}", pw):
        return True
    return bool(re.search(r"(.{2,4})\1", pw))


def assess(pw, hints):
    findings = []
    pool = pool_size(pw)
    entropy = round(len(pw) * math.log2(pool), 1) if pool else 0.0
    classes = [name for pat, name in CLASSES if re.search(pat, pw)]
    if len(pw) < 12:
        findings.append(dict(code="P001", severity="HIGH", message=f"length {len(pw)} < 12 characters"))
    low = pw.lower()
    if low in COMMON or any(low.startswith(c) and len(c) >= 6 for c in COMMON):
        findings.append(dict(code="P002", severity="HIGH", message="matches a common weak password"))
    if len(classes) < 3:
        findings.append(dict(code="P003", severity="MEDIUM",
                             message=f"only {len(classes)} character class(es): {', '.join(classes)}"))
    if has_sequence(pw):
        findings.append(dict(code="P004", severity="MEDIUM", message="contains keyboard or alphabetical sequence"))
    if has_repeat(pw):
        findings.append(dict(code="P005", severity="MEDIUM", message="contains repeated character or substring pattern"))
    if entropy < 45:
        findings.append(dict(code="P006", severity="HIGH", message=f"estimated entropy {entropy} bits < 45"))
    for h in hints:
        tokens = re.split(r"[^A-Za-z0-9]+", h.lower())
        for t in tokens:
            if len(t) >= 3 and t in low:
                findings.append(dict(code="P007", severity="MEDIUM",
                                     message="contains a token from a supplied personal hint"))
                break
    score = max(0, min(100, int(entropy * 1.4) - 15 * sum(1 for f in findings if f["severity"] == "HIGH")
                       - 7 * sum(1 for f in findings if f["severity"] == "MEDIUM")))
    high = any(f["severity"] == "HIGH" for f in findings)
    medium = any(f["severity"] == "MEDIUM" for f in findings)
    grade = "strong" if score >= 75 and not high and not medium else (
        "fair" if score >= 45 and not high else "weak")
    return {"length": len(pw), "char_classes": classes, "pool_size": pool,
            "entropy_bits": entropy, "score": score, "grade": grade, "findings": findings}


def main():
    ap = argparse.ArgumentParser(description="Offline password entropy and weakness audit (never echoes input).")
    ap.add_argument("value", nargs="?", help="password string (prefer --stdin to avoid shell history)")
    ap.add_argument("--stdin", action="store_true", help="read password from stdin, stripping one trailing newline")
    ap.add_argument("--file", help="read password from a local file (first line)")
    ap.add_argument("--hint", action="append", default=[], help="personal token to avoid, e.g. username or domain")
    ap.add_argument("--json", action="store_true", help="emit structured JSON")
    args = ap.parse_args()
    chosen = sum(bool(x) for x in (args.stdin, args.file, args.value is not None))
    if chosen != 1:
        print("error: provide exactly one of --stdin, --file, or a positional value", file=sys.stderr)
        return 2
    try:
        if args.stdin:
            pw = sys.stdin.read().rstrip("\r\n")
        elif args.file:
            pw = Path(args.file).read_text(encoding="utf-8").splitlines()[0].rstrip("\r")
        else:
            pw = args.value
    except (OSError, IndexError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if not pw:
        print("error: empty password", file=sys.stderr)
        return 2
    result = assess(pw, args.hint)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"grade={result['grade']} score={result['score']} entropy={result['entropy_bits']}bits "
              f"length={result['length']} classes={len(result['char_classes'])}")
        for f in result["findings"]:
            print(f"  [{f['code']}] {f['message']}")
    return 0 if result["grade"] == "strong" else 1


if __name__ == "__main__":
    sys.exit(main())
