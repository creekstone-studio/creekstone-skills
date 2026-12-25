---
name: jwt-decoder
version: 1.0.0
display_name_en: "JWT Decoder"
displayName: "JWT 离线解码与风险检查器"
description: "Inspect a JWT offline before debugging authentication or reviewing a token leak. Decodes the base64url header and payload without verifying the signature, then flags alg:none, expired exp, not-yet-valid nbf, future iat, missing exp/iss/aud and sensitive-looking claims. Supports a fixed reference timestamp for deterministic tests."
description_en: "Decode JWT header and payload offline and flag alg:none, expiry and sensitive claims."
examples_en:
- "Decode this JWT and tell me why it fails"
- "Check whether a JWT is expired or uses alg none"
- "Inspect the claims inside a bearer token"
triggers:
- jwt decode
- inspect jwt token
- check jwt expiry
- decode bearer token
slug: jwt-token-inspect
summary: "离线解码 JWT 的 header/payload（不验签），检查 alg=none、exp/nbf 时间窗与敏感字段。"
tags: [jwt, auth, security, debugging]
license: MIT
---

# JWT Decoder

A read-only JWT inspector that decodes the first two dot-separated base64url segments and evaluates their claims. It never verifies the signature and never contacts an issuer, which makes it safe for quick local debugging and for triaging tokens pasted into a ticket. Findings cover `J001` `alg: none` or missing algorithm, `J002` expired `exp`, `J003` not-yet-valid `nbf`, `J004` future `iat`, `J005` sensitive-looking claim names such as `password` or `ssn`, `J006` missing `exp` and `J007` missing `iss` or `aud`.

## When to use

- When an authentication failure might be caused by an expired or not-yet-valid token.
- When reviewing a sample token for algorithm downgrade or leaked PII.
- When writing tests that need deterministic expiry checks via `--now`.

## Usage

```bash
# decode a token passed as an argument or on stdin
python3 scripts/jwt_decode.py "$TOKEN"

# evaluate claims at a fixed UTC instant, JSON output
python3 scripts/jwt_decode.py "$TOKEN" --now 2026-12-25T12:00:00Z --json
```

## Output

Plain mode prints the header and payload JSON, whether a signature segment is present, and each finding with severity and code. `--json` returns `header`, `payload`, `signature_present`, `signature_verified: false`, `expires_at`, `errors` and `findings`.

## Exit codes

| code | meaning |
|---|---|
| 0 | no error-level findings (warnings allowed) |
| 1 | at least one error-level finding such as alg:none or expired token |
| 2 | malformed token or invalid `--now` |

## Limits

Decoding is not verification: a valid-looking payload does not prove the token was signed by a trusted issuer. Never authorize a request based on this tool's output; use a proper JWT library with key verification in production.

## 中文速览

离线解码 JWT 的 header 与 payload（明确不验签），检查 `alg: none`、`exp` 过期、`nbf` 未生效、`iat` 未来时间、缺失 exp/iss/aud 与敏感字段；支持 `--now` 固定时间做确定性测试，error 级命中退出码 1。
