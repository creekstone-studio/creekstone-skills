# Showcase — One healthy domain and one with duplicate SPF, 11 lookups and no DMARC

Checks SPF, DKIM, DMARC and MX per domain from a DNS record export.

```bash
python3 scripts/email_dns_check.py dns.csv
```

```text
domains: 2  findings: 6
[M002] HIGH   bad.example: more than one SPF record (RFC 7208 violation) (2 SPF records found)
[M003] HIGH   bad.example: SPF exceeds the 10 DNS lookup limit (11 DNS lookup mechanisms in SPF)
[M006] HIGH   bad.example: no DMARC record published (no _dmarc TXT record with v=DMARC1)
[M008] MEDIUM bad.example: no DKIM selector record found (no *_domainkey TXT record)
[M009] MEDIUM bad.example: no MX record found (no MX record)
[M005] LOW    bad.example: SPF ends with ~all (softfail) or ?all (neutral) (SPF ends with ~all)
```
