---
name: url-query-inspect
version: 1.0.0
display_name_en: "URL Query Inspect"
displayName: "URL 结构与查询参数安全审计器"
description: "Decompose URLs and audit query strings offline without sending any network request. Reports scheme, host, port, path and query parameters while redacting sensitive values. Detects non-HTTPS URLs, credentials in userinfo, malformed or double percent-encoding, duplicate parameters, tracking parameters, empty values and sensitive tokens leaked in query strings."
description_en: "Offline URL decomposition and query-string safety audit with sensitive-value redaction."
examples_en:
- "Audit this URL for tracking parameters and leaked tokens"
- "Find duplicate or malformed query parameters in a list of URLs"
- "Inspect URL structure and redact API keys before sharing logs"
triggers:
- url inspect
- query parameter audit
- url security check
- tracking param finder
slug: url-query-inspect
summary: "拆解 URL 并检出重复参数、追踪参数、编码异常与查询串敏感信息。"
tags: [url, security, privacy, query]
license: MIT
---

# URL Query Inspect

A read-only, offline URL inspector built on `urllib.parse`. It never resolves a host or fetches a page; it only parses the string you provide.

## Rules

| code | severity | meaning |
|---|---|---|
| `U001` | MEDIUM | non-HTTPS scheme on a non-local host |
| `U002` | HIGH/MEDIUM | malformed percent-encoding or possible double encoding |
| `U003` | MEDIUM | duplicate query parameter name |
| `U004` | INFO | tracking parameter (`utm_*`, `fbclid`, `gclid`, `msclkid`, `_ga`, ...) |
| `U005` | HIGH | sensitive key in query string (`token`, `api_key`, `secret`, `password`, `session`, `sig`, ...) |
| `U006` | HIGH | credentials embedded in URL userinfo |
| `U007` | INFO | empty query parameter value |

Parameters matching `U005` are printed as `<redacted>` in the structured report so audit output can be shared safely. Multiple URLs can be passed in one invocation.

## When to use

- Sanitizing callback URLs and log lines before sharing bug reports.
- Reviewing redirect targets and marketing links for tracking clutter.
- CI checks that campaign or documentation URLs use HTTPS and avoid query-string secrets.

## Usage

```bash
python3 scripts/url_inspect.py 'https://example.com/p?utm_source=x&token=abc'
python3 scripts/url_inspect.py url1 url2 --json
```

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings across all URLs |
| 1 | at least one finding |
| 2 | malformed URL (missing scheme or host) or invalid port |

## Limits

Rule matching is name-based and heuristic: a custom secret parameter without a known keyword will not be flagged. Percent-decoding checks look for malformed and double encodings, not full RFC 3986 normalization.

## 中文速览

离线 URL 拆解与查询串安全审计：检出非 HTTPS、userinfo 内嵌凭据、畸形/双重百分号编码、重复参数、UTM/fbclid 等追踪参数、空值以及 token/api_key/secret 等敏感键；敏感值自动脱敏，支持多 URL 与 `--json`，退出码可接 CI。
