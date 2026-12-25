#!/usr/bin/env python3
"""Explain a regular expression, test sample lines and flag backtracking risks.

Read-only, offline, Python standard library only.
Exit codes: 0 valid and expectations met, 1 expectation mismatch, 2 bad regex/usage.
"""
import argparse
import json
import re
import sys

TOKENS = [
    (r"\\\d", "a digit (0-9)"),
    (r"\\\w", "a word character"),
    (r"\\\s", "whitespace"),
    (r"\\b", "word boundary"),
    (r"^\^", "start of string/line"),
    (r"\$$", "end of string/line"),
    (r"\(\?:", "non-capturing group"),
    (r"\(\?=", "positive lookahead"),
    (r"\(\?!", "negative lookahead"),
    (r"\(\?<=| \(\?<!", "lookbehind"),
    (r"\[[^\]]+\]", "character class"),
    (r"\{[^}]*\}", "repetition count"),
    (r"\([^)]*\)", "group"),
    (r"[+*?]", "quantifier"),
    (r"\|", "alternation (OR)"),
    (r"\.", "any character except newline"),
]


def explain(pattern):
    out = []
    i = 0
    while i < len(pattern):
        c = pattern[i]
        matched = False
        for rx, desc in TOKENS:
            m = re.match(rx, pattern[i:])
            if m:
                frag = m.group(0)
                out.append({"token": frag, "meaning": desc})
                i += len(frag)
                matched = True
                break
        if matched:
            continue
        j = i
        while j < len(pattern) and not re.match(r"[\\^$.\[\](){}|*+?]", pattern[j]):
            j += 1
        chunk = pattern[i:max(j, i + 1)]
        out.append({"token": chunk, "meaning": "literal text"})
        i += len(chunk)
    return out


def risks(pattern):
    found = []
    if re.search(r"\(\s*(?:[^()]*[+*][^()]*)\s*\)\s*[+*]", pattern):
        found.append("nested quantifier over a group can cause catastrophic backtracking")
    if re.search(r"(\.\*|\.\+|\w\+\*)[^)]*\)\s*[+*]", pattern):
        found.append("wide wildcard inside a repeated group is a ReDoS risk")
    if ".*" in pattern and "?" not in pattern:
        found.append("greedy .* consumes as much as possible; consider .*? for shortest match")
    if re.search(r"(?<![\\])\.(?![*+?])", pattern):
        found.append("unescaped dot matches almost any character; escape it for a literal period")
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pattern", help="regular expression")
    ap.add_argument("--test", nargs="*", default=[], help="sample strings to match")
    ap.add_argument("--expect-match", action="store_true", help="each --test line must match")
    ap.add_argument("--expect-no-match", action="store_true", help="each --test line must not match")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    try:
        rx = re.compile(args.pattern)
    except re.error as e:
        print(f"invalid regex: {e}", file=sys.stderr)
        return 2
    tests = []
    mismatches = 0
    for s in args.test:
        ms = list(rx.finditer(s))
        ok = bool(ms)
        if args.expect_match and not ok:
            mismatches += 1
        if args.expect_no_match and ok:
            mismatches += 1
        tests.append({"text": s, "matched": ok, "matches": [
            {"start": m.start(), "end": m.end(), "value": m.group(0), "groups": list(m.groups())}
            for m in ms[:10]
        ]})
    out = {
        "pattern": args.pattern, "flags": "default",
        "tokens": explain(args.pattern),
        "risks": risks(args.pattern),
        "tests": tests, "expectation_mismatches": mismatches,
    }
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(f"pattern: {args.pattern}")
        print("tokens:")
        for t in out["tokens"]:
            print(f"  {t['token']:<18} {t['meaning']}")
        if out["risks"]:
            print("risks:")
            for r in out["risks"]:
                print("  - " + r)
        for t in tests:
            print(f"  {'MATCH  ' if t['matched'] else 'NO MATCH'} {t['text']!r} " +
                  (str([m['value'] for m in t['matches']]) if t["matched"] else ""))
    return 0 if not mismatches else 1


if __name__ == "__main__":
    sys.exit(main())
