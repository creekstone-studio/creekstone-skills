---
name: email-dns-auth-check
version: 1.0.0
display_name_en: "Email DNS Auth Check"
displayName: "邮件认证 DNS 记录检查器"
description: "Email authentication DNS record checker for ops and deliverability work. Use when you need to audit a DNS record export per domain for SPF presence and lookup limits, DKIM selector records, DMARC policy and MX records. Reads a CSV of DNS records offline with the Python standard library and reports missing or weak email authentication settings as text or JSON."
description_en: "Audit email authentication DNS records per domain: SPF lookup limits, DKIM, DMARC policy and MX."
examples_en:
- "Check SPF DKIM DMARC records in this DNS export"
- "Email deliverability audit for our sender domains"
- "Which domains are missing DMARC or exceed the SPF lookup limit?"
triggers:
- email dns check
- spf dmarc dkim
- email authentication
- spf lookup limit
- deliverability audit
slug: email-dns-auth-check
summary: "按域检查 SPF、DKIM、DMARC 与 MX：缺记录、多条 SPF、10 次 lookup 超限、all 机制过宽或过松、DMARC 策略为 none。"
tags: [email, dns, spf, dmarc, deliverability]
license: MIT
---

# Email DNS Auth Check

Groups records by domain, infers the domain from names like _dmarc.example.com when needed, then checks SPF syntax, lookup mechanisms, all qualifiers, duplicate SPF records, DMARC presence and policy, DKIM selector records and MX presence.

## When to use

- Onboarding a new sending domain.
- Debugging why email lands in spam.
- Quarterly deliverability review across several domains.

## Usage

```bash
python3 scripts/email_dns_check.py records.csv
python3 scripts/email_dns_check.py records.csv --json
python3 scripts/email_dns_check.py dns-export.csv --json
```

## Output

`domains` maps domain to record and finding counts; `findings` lists rule, severity, target domain, message and the detail value.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Does not query DNS live and does not follow SPF include chains recursively; the lookup count is the mechanism count in the main record only.

## 中文速览

按域检查 SPF、DKIM、DMARC 与 MX：缺记录、多条 SPF、10 次 lookup 超限、all 机制过宽或过松、DMARC 策略为 none。
