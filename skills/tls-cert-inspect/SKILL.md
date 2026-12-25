---
name: tls-cert-inspect
version: 1.0.0
display_name_en: "TLS Cert Inspect"
displayName: "离线 PEM X.509 证书检查器"
description: "Check PEM X.509 certificates offline before deployment without OpenSSL or any third-party package. A small DER/ASN.1 parser extracts subject, issuer, validity window, subjectAltName, signature algorithm and public key size, then flags expired or not-yet-valid certificates, weak SHA-1 or MD5 signatures, short RSA keys, missing subjectAltName and self-signed certificates. Ideal for CI certificate checks."
description_en: "Offline PEM X.509 certificate inspector for expiry, SAN and weak crypto."
examples_en:
- "Inspect this PEM certificate for expiry and weak signature algorithms"
- "Check whether our TLS cert has subjectAltName and a 2048-bit key"
- "Audit all certificates in this directory as of a given date"
triggers:
- certificate check
- pem inspect
- x509 audit
- tls cert expiry
slug: tls-cert-inspect
summary: "离线解析 PEM 证书：有效期、SAN、签名算法、密钥长度与自签名检查。"
tags: [tls, x509, security, pem]
license: MIT
---

# TLS Cert Inspect

A read-only, offline X.509 certificate inspector implemented with a compact DER/ASN.1 parser in the Python standard library. It accepts one or more PEM files (multiple `BEGIN CERTIFICATE` blocks per file are supported) and reports subject, issuer, validity window, signature algorithm, key algorithm and key size, plus DNS/IP entries from the `subjectAltName` extension.

Rules: `T000` unparseable certificate, `T001` expired, `T002` expires within 30 days, `T003` not yet valid, `T004` weak signature (SHA-1 or MD5), `T005` RSA key below 2048 bits, `T006` no subjectAltName extension, `T007` self-signed certificate. Use `--now YYYY-MM-DD` to evaluate expiry against a fixed date, which is useful in CI replay tests.

## When to use

- Verifying a certificate bundle before deployment without OpenSSL installed.
- Auditing internal certificates for SHA-1 signatures, short keys or missing SANs.
- Checking expiry dates in an offline environment or a historical snapshot.

## Usage

```bash
python3 scripts/cert_inspect.py server.pem
python3 scripts/cert_inspect.py certs/ --now 2026-12-25 --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings |
| 1 | at least one finding |
| 2 | path not found or read error |

## Limits

Chain validation and signature verification are intentionally not performed: this tool parses and audits certificate fields only. Unusual extension encodings, name constraints and non-RSA/EC key formats may be reported with partial fields.

## 中文速览

纯标准库离线解析 PEM X.509 证书，提取主体、签发者、有效期、SAN、签名算法与密钥长度；检查过期、30 天内到期、SHA-1/MD5 弱签名、RSA<2048、缺 SAN、自签名；支持 `--now` 固定日期，退出码可接 CI。
