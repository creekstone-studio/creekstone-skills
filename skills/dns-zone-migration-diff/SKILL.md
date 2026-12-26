---
name: dns-zone-migration-diff
version: 1.0.0
display_name_en: "DNS Zone Migration Diff"
displayName: "DNS 区文件迁移差异检查器"
description: "DNS zone file diff for DNS migrations and zone reviews. Use when you need to compare two BIND-style zone files before or after a migration and list added, removed and TTL-changed records, plus issues like missing SOA or NS, CNAME conflicts and very low TTLs. Parses both files offline with the Python standard library and outputs the diff and issues as text or JSON."
description_en: "Diff two BIND zone files and flag SOA, NS, CNAME and TTL issues."
examples_en:
- "Diff these two BIND zone files before cutover"
- "What DNS records changed in the migration?"
- "Check the new zone file for CNAME conflicts"
triggers:
- dns zone diff
- bind zone compare
- dns migration check
- zone file audit
- cname conflict
slug: dns-zone-migration-diff
summary: "对比两个 BIND 区文件，列出新增、删除、TTL 变更的记录并检查 CNAME 冲突与缺 SOA/NS。"
tags: [dns, networking, migration, bind, diff]
license: MIT
---

# DNS Zone Migration Diff

Expands `$ORIGIN`, `$TTL`, `@` and relative names, then indexes records by name, type and RDATA. The tool lists records added or removed between the two files and TTL-only changes for matched records. On the new zone it also reports missing SOA and NS records, multiple CNAMEs at one name, CNAME coexisting with other record types and TTLs below 60 seconds.

## When to use

- Before moving a zone from one provider to another.
- Reviewing a zone change pull request.
- Verifying a zone export after a registrar switch.

## Usage

```bash
python3 scripts/zone_diff.py old.zone new.zone
python3 scripts/zone_diff.py old.zone new.zone --json
python3 scripts/zone_diff.py current.zone proposed.zone
```

## Output

`added`, `removed` and `ttl_changes` describe the delta; `issues` lists SOA/NS/CNAME/TTL problems on the new zone.

## Exit codes

| code | meaning |
|---|---|
| 0 | no findings, nothing to flag |
| 1 | at least one finding |
| 2 | unreadable or invalid input |

## Limits

Handles everyday BIND syntax including parentheses and comments, not DNSSEC signing chains, wildcard matching semantics or provider-specific record types outside the listed set. RDATA text is compared after simple normalisation.

## 中文速览

对比两个 BIND 区文件，列出新增、删除、TTL 变更的记录并检查 CNAME 冲突与缺 SOA/NS。
