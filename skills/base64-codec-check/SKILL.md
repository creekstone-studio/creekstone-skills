---
name: base64-codec-check
version: 1.0.0
display_name_en: "Base64 Codec Check"
displayName: "Base64 / URL-safe / Hex 严格编解码校验器"
description: "Use when you need to encode or decode Base64, URL-safe Base64 and Hex strings offline with strict canonical validation. Detects illegal alphabet characters, invalid length or padding placement, non-canonical trailing bits and decoded bytes that are not valid UTF-8, while showing both text and hex previews. Supports auto-detection, file input and structured JSON output."
description_en: "Strict offline Base64, URL-safe and Hex codec with canonical validation."
examples_en:
- "Decode this Base64 string and check padding and UTF-8 validity"
- "Encode a string as URL-safe Base64 without padding issues"
- "Check whether a Base64 token has non-canonical trailing bits"
triggers:
- base64 decode
- base64 check
- urlsafe base64
- hex codec
slug: base64-codec-check
summary: "离线编解码并严格校验 Base64 填充、字符集、规范尾位与 UTF-8 有效性。"
tags: [base64, encoding, validation, cli]
license: MIT
---

# Base64 Codec Check

A read-only offline codec built on `base64`, `binascii` and `json` from the Python standard library. `--mode auto` selects Hex for even-length hex strings, URL-safe Base64 when `-` or `_` is present, and standard Base64 otherwise.

## Rules

| code | severity | meaning |
|---|---|---|
| `B001` | HIGH | illegal characters for the selected alphabet or decode error |
| `B002` | HIGH/MEDIUM | invalid length / padding placement, or unpadded length not a multiple of four |
| `B003` | HIGH | padding `=` appears before the end of the string |
| `B004` | MEDIUM | non-canonical trailing bits (re-encoding differs from input) |
| `B005` | INFO | decoded bytes are not valid UTF-8 text |

`B004` is only evaluated with `--strict`; it catches subtly malformed tokens that decode to the same bytes but are not the canonical encoding, which matters for signature and cache-key comparisons.

## When to use

- Inspecting JWT segments or Authorization headers without external tools.
- Debugging payloads copied from logs where padding or URL-safe characters were altered.
- Validating encoded configuration values in CI.

## Usage

```bash
python3 scripts/base64_codec.py --encode 'hello world'
python3 scripts/base64_codec.py --decode 'aGVsbG8gd29ybGQ=' --strict --json
python3 scripts/base64_codec.py --file token.b64 --mode urlsafe --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | valid encoding/decoding with no findings |
| 1 | at least one finding |
| 2 | missing input, unreadable file or invalid arguments |

## Limits

This tool operates on text payloads: binary bytes are reported with their hex preview and `B005` rather than being written to stdout. It does not decrypt or verify signatures, only checks encoding validity.

## 中文速览

离线 Base64 / URL-safe / Hex 编解码与严格校验器：支持 `--mode auto`、`--strict`、`--file` 与 `--json`；检出非法字符、长度/填充错误、非规范尾位与非 UTF-8 解码结果，同时给出文本与十六进制预览；退出码 0/1/2 可接 CI。
