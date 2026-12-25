---
name: http-status-explainer
version: 1.0.0
display_name_en: "HTTP Status Explainer"
displayName: "HTTP 状态码解释器"
description: "Explain HTTP status codes with retry, caching and troubleshooting guidance before you write retry logic or debug an API. Covers 60+ common 1xx-5xx codes with their official name, category, safe-to-retry flag, default cacheability and a concrete next step. Supports batch lookup, category listing and JSON output, all from a local built-in table."
description_en: "Offline HTTP status code reference with retry, caching and debugging guidance."
examples_en:
- "What should I do when an API returns 503?"
- "Is 429 safe to retry automatically?"
- "List all 4xx status codes with guidance"
triggers:
- http status code
- explain 503
- retry status code
- what does 429 mean
slug: http-status-explainer
summary: "解释 60+ HTTP 状态码：分类、是否可自动重试、默认能否缓存与排查建议。"
tags: [http, api, debugging, reference]
license: MIT
---

# HTTP Status Explainer

A self-contained HTTP status reference for debugging APIs and designing clients. Instead of a bare code-to-name table, each entry includes the status category (`1xx`-`5xx`), whether an automatic retry is safe, whether responses are cacheable by default, and a short troubleshooting action — for example honouring `Retry-After` on 429/503, re-fetching the ETag on 412, or not retrying 401/403 without fixing credentials.

## When to use

- When an API call fails and you need the correct client-side reaction.
- When implementing retry/backoff rules and deciding which statuses qualify.
- When teaching or documenting HTTP semantics without browsing the RFCs.

## Usage

```bash
# explain several codes at once
python3 scripts/http_status.py 404 429 503

# list all 5xx codes as JSON
python3 scripts/http_status.py --list --category 5xx --json
```

## Output

Plain mode prints `CODE Name [category | retryable/cacheable flags]` and one guidance line per code. `--json` returns `count`, `unknown` and a `statuses` array.

## Exit codes

| code | meaning |
|---|---|
| 0 | all requested codes are known |
| 1 | at least one unassigned or unknown code |
| 2 | no codes supplied and `--list` not used |

## Limits

The table covers commonly registered status codes, not every extension registered with IANA. Retry and cacheability flags are practical defaults for HTTP clients: application-specific semantics, `Retry-After` headers and explicit `Cache-Control` overrides always take precedence.

## 中文速览

内置 60+ HTTP 状态码的离线解释器：给出正式名称、分类、是否可自动重试、默认是否可缓存以及具体排查建议；支持批量查询、`--list --category 5xx` 与 `--json`，出现未定义状态码时退出码 1。
