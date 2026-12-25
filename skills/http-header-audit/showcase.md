# Showcase — Missing headers plus unsafe-inline CSP and HSTS max-age=0

Static baseline for Nginx, Apache, Express and HTML meta headers.

```bash
python3 scripts/header_audit.py nginx.conf
```

```text
files=1 findings=5
  [MEDIUM] H003 <demo>/nginx.conf:0 missing security header: x-content-type-options
  [MEDIUM] H004 <demo>/nginx.conf:0 missing security header: x-frame-options
  [LOW] H005 <demo>/nginx.conf:0 missing security header: referrer-policy
  [MEDIUM] H103 <demo>/nginx.conf:2 CSP allows unsafe-inline scripts (content-security-policy: "script-src 'unsafe-inline'")
  [MEDIUM] H102 <demo>/nginx.conf:3 HSTS max-age=0 disables HSTS (strict-transport-security: "max-age=0")
```
