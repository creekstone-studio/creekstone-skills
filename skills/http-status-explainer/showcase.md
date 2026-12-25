# Showcase — Retry and cache guidance for three common API statuses

Practical client-side next steps instead of a bare code-to-name lookup.

```bash
python3 scripts/http_status.py 404 429 503
```

```text
404  Not Found  [4xx | no-auto-retry]
   -> Resource does not exist or is hidden; verify the path and identifiers.
429  Too Many Requests  [4xx | retryable]
   -> Rate limited; honour Retry-After and use exponential backoff with jitter.
503  Service Unavailable  [5xx | retryable]
   -> Temporary overload or maintenance; honour Retry-After.
```
