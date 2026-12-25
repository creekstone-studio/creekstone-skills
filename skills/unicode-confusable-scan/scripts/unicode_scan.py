#!/usr/bin/env python3
"""unicode-confusable-scan: detect invisible, bidirectional and confusable Unicode characters."""
import argparse
import json
import sys
import unicodedata
from pathlib import Path

ZERO_WIDTH = {
    0x200B: "ZERO WIDTH SPACE", 0x200C: "ZERO WIDTH NON-JOINER",
    0x200D: "ZERO WIDTH JOINER", 0x2060: "WORD JOINER",
    0xFEFF: "BOM / ZERO WIDTH NO-BREAK SPACE", 0x00AD: "SOFT HYPHEN",
}
BIDI = {
    0x202A: "LEFT-TO-RIGHT EMBEDDING", 0x202B: "RIGHT-TO-LEFT EMBEDDING",
    0x202C: "POP DIRECTIONAL FORMATTING", 0x202D: "LEFT-TO-RIGHT OVERRIDE",
    0x202E: "RIGHT-TO-LEFT OVERRIDE", 0x2066: "LEFT-TO-RIGHT ISOLATE",
    0x2067: "RIGHT-TO-LEFT ISOLATE", 0x2068: "FIRST STRONG ISOLATE",
    0x2069: "POP DIRECTIONAL ISOLATE",
}
CONFUSABLE = {
    "А": "Cyrillic A", "В": "Cyrillic Ve", "Е": "Cyrillic Ie", "К": "Cyrillic Ka",
    "М": "Cyrillic Em", "Н": "Cyrillic En", "О": "Cyrillic O", "Р": "Cyrillic Er",
    "С": "Cyrillic Es", "Т": "Cyrillic Te", "Х": "Cyrillic Ha", "У": "Cyrillic U",
    "а": "Cyrillic a", "е": "Cyrillic e", "о": "Cyrillic o", "р": "Cyrillic r",
    "с": "Cyrillic c", "х": "Cyrillic x", "і": "Ukrainian i", "ї": "Ukrainian yi",
    "Α": "Greek Alpha", "Β": "Greek Beta", "Ε": "Greek Epsilon", "Ι": "Greek Iota",
    "Κ": "Greek Kappa", "Ν": "Greek Nu", "Ο": "Greek Omicron", "Ρ": "Greek Rho",
    "Τ": "Greek Tau", "Χ": "Greek Chi", "ν": "Greek nu", "ι": "Greek iota",
    "Ⅰ": "Roman numeral I", "Ⅴ": "Roman numeral V", "Ⅹ": "Roman numeral X",
    "ℓ": "Script small l", "⼀": "Kangxi radical one",
}


def scan_text(text, name):
    findings = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for col, ch in enumerate(line, 1):
            cp = ord(ch)
            if cp in ZERO_WIDTH:
                findings.append(dict(code="U001", severity="HIGH", file=name, line=lineno,
                                     column=col, message=f"invisible character U+{cp:04X} ({ZERO_WIDTH[cp]})"))
            elif cp in BIDI:
                findings.append(dict(code="U002", severity="HIGH", file=name, line=lineno,
                                     column=col, message=f"bidi control U+{cp:04X} ({BIDI[cp]})"))
            elif ch in CONFUSABLE:
                findings.append(dict(code="U003", severity="MEDIUM", file=name, line=lineno,
                                     column=col, message=f"confusable '{ch}' U+{cp:04X} ({CONFUSABLE[ch]})"))
            elif unicodedata.category(ch) == "Cc" and ch not in "\t\n\r":
                findings.append(dict(code="U004", severity="MEDIUM", file=name, line=lineno,
                                     column=col, message=f"control character U+{cp:04X}"))
            elif unicodedata.combining(ch) and col == 1:
                findings.append(dict(code="U005", severity="LOW", file=name, line=lineno,
                                     column=col, message=f"leading combining mark U+{cp:04X}"))
    return findings


def main():
    ap = argparse.ArgumentParser(description="Scan files for invisible and confusable Unicode")
    ap.add_argument("paths", nargs="+", help="files or directories")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true", help="treat medium/low findings as errors too")
    args = ap.parse_args()
    files = []
    for p in args.paths:
        q = Path(p)
        if q.is_dir():
            files.extend(sorted(x for x in q.rglob("*") if x.is_file()))
        elif q.is_file():
            files.append(q)
        else:
            print(f"file not found: {p}", file=sys.stderr)
            return 2
    findings = []
    for f in files:
        try:
            findings.extend(scan_text(f.read_text(encoding="utf-8", errors="replace"), str(f)))
        except OSError as e:
            print(f"read error: {e}", file=sys.stderr)
            return 2
    report = dict(files=len(files), findings=findings,
                  by_code={c: sum(1 for x in findings if x["code"] == c)
                           for c in ("U001", "U002", "U003", "U004", "U005")})
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"files={report['files']} findings={len(findings)} codes={report['by_code']}")
        for x in findings[:100]:
            print(f"  [{x['severity']}] {x['code']} {x['file']}:{x['line']}:{x['column']} {x['message']}")
        if len(findings) > 100:
            print(f"  ... and {len(findings) - 100} more")
    if not findings:
        return 0
    return 1 if args.strict or any(x["severity"] == "HIGH" for x in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
