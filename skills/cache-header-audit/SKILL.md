---
name: cache-header-audit
version: 1.0.0
display_name_en: "Cache Header Audit"
displayName: "HTTP 缓存头审计器"
description: "HTTP cache header auditor for web performance and platform engineers. Use when you need to audit response header exports for missing Cache-Control headers, conflicting no-store and max-age directives, cacheable sensitive paths, short-lived static assets, missing validators and missing immutable markers. Reads a CSV offline with the Python standard library and reports findings as text or JSON."
description_en: "Audit HTTP cache headers for conflicts, cacheable sensitive paths, short static TTLs and missing validators."
examples_en:
- "Audit our cache headers for conflicts and missing validators"
- "Are account pages cacheable by CDN?"
- "HTTP caching review for our static assets"
triggers:
- cache header audit
- cache-control check
- no-store max-age conflict
- cdN caching review
- http caching
slug: cache-header-audit
summary: "按响应头 CSV 检查 Cache-Control 缺失或冲突、敏感路径可被缓存、静态资源 TTL 过短、缺验证器与 no-store 误用。"
tags: [cache, http-headers, cdn, performance, audit]
license: MIT
---

# Cache Header Audit

Parses Cache-Control into directives and compares them with URL shape and content type. It flags missing headers, contradictory directives, sensitive paths lacking private or no-store, static assets with too short or too long a TTL, absent validators and max-age zero without revalidation.

## When to use

- Reviewing response headers captured from staging or production.
- Before tuning CDN cache rules.
- Auditing a reverse proxy header template.

## Usage

```bash
python3 scripts/cache_header_audit.py responses.csv
python3 scripts/cache_header_audit.py headers.csv --json
python3 scripts/cache_header_audit.py responses.csv --json
```

## Output

`responses` counts rows; `findings` lists rule H001 to H009, severity, target URL, message and detail header values.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Single response header snapshot only; it does not test CDN or browser behaviour over time, follow redirects or evaluate Vary semantics.

## 中文速览

按响应头 CSV 检查 Cache-Control 缺失或冲突、敏感路径可被缓存、静态资源 TTL 过短、缺验证器与 no-store 误用。
