# Showcase — Added records, a TTL change and a CNAME conflict in the new zone

Compares two BIND zone files and checks the new zone for SOA, NS, CNAME and TTL issues.

```bash
python3 scripts/zone_diff.py old.zone new.zone
```

```text
records 4 -> 7: +5 -2 ttl_changes 1
+ api.example.com A 192.0.2.3
+ blog.example.com A 192.0.2.9
+ blog.example.com CNAME www.example.com
+ example.com SOA ns1.example.com. hostmaster.example.com. 2 7200 3600 1209600 3600
+ low.example.com A 192.0.2.4
- example.com SOA ns1.example.com. hostmaster.example.com. 1 7200 3600 1209600 3600
- mail.example.com A 192.0.2.2
~ www.example.com A 192.0.2.1: TTL 3600 -> 300
ISSUE CNAME_CONFLICT blog.example.com: CNAME coexists with other record types
ISSUE LOW_TTL low.example.com: A TTL 30s is below 60s
```
