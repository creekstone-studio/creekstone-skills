#!/usr/bin/env python3
"""base64-codec-check: strict Base64 / URL-safe Base64 / Hex codec with canonical validation."""
import argparse
import base64
import binascii
import json
import re
import sys
from pathlib import Path

ALPHABETS = {
    "b64": re.compile(r"^[A-Za-z0-9+/]*={0,2}$"),
    "urlsafe": re.compile(r"^[A-Za-z0-9_-]*={0,2}$"),
    "hex": re.compile(r"^[0-9A-Fa-f]*$"),
}


def decode(text, mode, strict):
    findings = []
    s = text.strip()
    if not s:
        return b"", [dict(code="B001", severity="HIGH", message="empty input")]
    if mode == "auto":
        if re.fullmatch(r"[0-9A-Fa-f]+", s) and len(s) % 2 == 0:
            mode = "hex"
        elif "-" in s or "_" in s:
            mode = "urlsafe"
        else:
            mode = "b64"
    if not ALPHABETS[mode].match(s):
        findings.append(dict(code="B001", severity="HIGH", message=f"illegal characters for {mode} alphabet"))
        return b"", findings
    if mode == "hex":
        if len(s) % 2:
            findings.append(dict(code="B002", severity="HIGH", message="hex length is not a multiple of 2"))
            return b"", findings
        return bytes.fromhex(s), findings
    if strict:
        if "=" in s and not re.search(r"=+$", s):
            findings.append(dict(code="B003", severity="HIGH", message="padding '=' appears before the end"))
        if len(s) % 4 == 1 or (len(s) % 4 != 0 and "=" in s):
            findings.append(dict(code="B002", severity="HIGH", message="invalid base64 length / padding"))
        if "=" not in s and len(s) % 4 != 0:
            findings.append(dict(code="B002", severity="MEDIUM", message="unpadded base64 length is not a multiple of 4"))
        if findings:
            return b"", findings
    padded = s + "=" * (-len(s) % 4)
    try:
        raw = (base64.urlsafe_b64decode(padded) if mode == "urlsafe" else base64.b64decode(padded, validate=True))
    except (ValueError, binascii.Error) as e:
        findings.append(dict(code="B001", severity="HIGH", message=f"decode failed: {e}"))
        return b"", findings
    if strict and "=" in padded:
        canonical = (base64.urlsafe_b64encode(raw) if mode == "urlsafe" else base64.b64encode(raw)).decode().rstrip("=")
        if canonical != padded.rstrip("="):
            findings.append(dict(code="B004", severity="MEDIUM", message="non-canonical trailing bits in encoded text"))
    return raw, findings


def main():
    ap = argparse.ArgumentParser(description="Strict offline Base64 / URL-safe / Hex codec.")
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--decode", metavar="TEXT", help="encoded text to decode")
    group.add_argument("--encode", metavar="TEXT", help="plain text to encode")
    group.add_argument("--file", metavar="PATH", help="read encoded text from a file and decode it")
    ap.add_argument("--mode", choices=["auto", "b64", "urlsafe", "hex"], default="auto")
    ap.add_argument("--strict", action="store_true", help="enforce canonical padding and trailing bits")
    ap.add_argument("--json", action="store_true", help="emit structured JSON")
    args = ap.parse_args()

    try:
        if args.file:
            text = Path(args.file).read_text(encoding="utf-8").strip()
        else:
            text = args.decode if args.decode is not None else args.encode
    except OSError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    if args.encode is not None:
        raw = args.encode.encode("utf-8")
        if args.mode == "hex":
            out = raw.hex()
            mode = "hex"
        elif args.mode == "urlsafe":
            out = base64.urlsafe_b64encode(raw).decode()
            mode = "urlsafe"
        else:
            out = base64.b64encode(raw).decode()
            mode = "b64"
        findings = []
        result = {"operation": "encode", "mode": mode, "input_bytes": len(raw), "output": out,
                  "findings": findings}
    else:
        raw, findings = decode(text, args.mode, args.strict)
        try:
            preview = raw.decode("utf-8")
            utf8_ok = True
        except UnicodeDecodeError:
            preview = None
            utf8_ok = False
            findings.append(dict(code="B005", severity="INFO",
                                 message=f"decoded {len(raw)} bytes are not valid UTF-8 text"))
        result = {"operation": "decode", "mode": args.mode, "byte_count": len(raw),
                  "utf8_valid": utf8_ok, "text": preview, "hex": raw.hex(), "findings": findings}

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(result.get("output") if result["operation"] == "encode" else (preview or result["hex"]))
        for f in result["findings"]:
            print(f"[{f['code']}] {f['message']}", file=sys.stderr)
    return 0 if not result["findings"] else 1


if __name__ == "__main__":
    sys.exit(main())
