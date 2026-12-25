# Showcase — SHA-1 signature, 1024-bit RSA key, missing SAN and self-signed cert

Parses PEM/DER directly with Python's standard library; the demo certificate above was generated locally with openssl solely as a fixture.

```bash
python3 scripts/cert_inspect.py legacy.pem
```

```text
files=1 certificates=1 findings=4
  legacy.pem#1: subject=CN=legacy.example.com key=rsaEncryption/1024 sig=sha1WithRSAEncryption not_after=2027-12-25T11:26:57+00:00 sans=0
  [HIGH] T004 CN=legacy.example.com weak signature algorithm sha1WithRSAEncryption
  [HIGH] T005 CN=legacy.example.com RSA key too short: 1024 bits
  [MEDIUM] T006 CN=legacy.example.com no subjectAltName extension (modern clients ignore CN)
  [LOW] T007 CN=legacy.example.com self-signed certificate
```
