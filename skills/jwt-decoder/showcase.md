# Showcase — Expired token with alg:none flagged without verifying the signature

Offline claim inspection for authentication debugging; signature verification is explicitly not performed.

```bash
python3 scripts/jwt_decode.py "$TOKEN"
```

```text
header:  {"alg": "none", "typ": "JWT"}
payload: {"exp": 1798196636, "sub": "u1"}
signature_present=False signature_verified=False errors=2
  [error  ] J001 alg is 'none' or missing: signature verification is disabled
  [error  ] J002 token expired at 2026-12-25T11:03:56+00:00
  [info   ] J007 no iss claim: issuer is not asserted
  [info   ] J007 no aud claim: intended audience is not asserted
```
