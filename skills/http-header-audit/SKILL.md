---
name: http-header-audit
version: 1.0.0
display_name_en: "HTTP Header Audit"
displayName: "HTTP 安全响应头静态审计器"
description: "Audit HTTP security headers in server and application configuration files before deployment. Recognizes Nginx add_header, Apache Header set, Express/Node setHeader, generic key-value mappings and HTML meta http-equiv declarations, then checks for missing Content-Security-Policy, HSTS, X-Content-Type-Options, X-Frame-Options and Referrer-Policy plus weak values such as unsafe-inline or max-age=0. Read-only, offline, JSON output."
description_en: "Static audit of HTTP security headers in Nginx, Apache, Express and HTML configs."
examples_en:
- "Check our nginx config for missing HTTP security headers"
- "Audit CSP, HSTS and X-Frame-Options in this server config"
- "Find unsafe-inline CSP or HSTS max-age=0 in header settings"
triggers:
- http header audit
- security headers check
- csp hsts check
- nginx header lint
slug: http-header-audit
summary: "静态检查安全响应头配置：CSP、HSTS、nosniff、X-Frame-Options、Referrer-Policy。"
tags: [http, security, nginx, devops]
license: MIT
---

# HTTP Header Audit

A read-only, offline auditor for HTTP security headers across common configuration syntaxes. It scans Nginx `add_header`, Apache `Header always set`, Express `res.setHeader` / `header(...)`, generic `'Name': 'value'` mappings and HTML `<meta http-equiv>` tags.

Five headers are checked by default: `Content-Security-Policy` (`H001`), `Strict-Transport-Security` (`H002`), `X-Content-Type-Options` (`H003`), `X-Frame-Options` (`H004`) and `Referrer-Policy` (`H005`). Weak values produce `H101`-`H104` findings, including obsolete `ALLOW-FROM`, `max-age=0`, `'unsafe-inline'` in CSP and conflicting `nosniff` values. Use `--require` to narrow the required header set to a comma-separated subset when headers are set at another layer.

## When to use

- Reviewing an Nginx or Apache virtual host before shipping.
- Checking a static site's HTML for CSP, viewport and framing protection.
- Enforcing a baseline security header policy in CI.

## Usage

```bash
python3 scripts/header_audit.py nginx.conf
python3 scripts/header_audit.py conf/ --require content-security-policy,strict-transport-security --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings |
| 1 | at least one finding |
| 2 | path not found or read error |

## Limits

Static text scanning does not resolve includes, inherited server blocks, framework-level middleware or runtime response merging. A missing header in one file can be set elsewhere; treat findings as a checklist rather than a runtime verdict.

## 中文速览

离线静态审计 Nginx/Apache/Express/HTML 中的安全响应头，覆盖 CSP、HSTS、nosniff、X-Frame-Options、Referrer-Policy，并识别 `unsafe-inline`、`max-age=0`、`ALLOW-FROM` 等弱配置；支持 `--require` 与 `--json`。
