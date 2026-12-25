# Showcase — Overlapping VPC blocks summarized into one route

IPv4/IPv6 CIDR arithmetic using only ipaddress from the standard library.

```bash
python3 scripts/cidr_calc.py 10.0.1.0/24 10.0.0.0/16 --overlap --summarize
```

```text
networks=2 findings=1
  10.0.1.0/24 mask=255.255.255.0 addresses=256 range=10.0.1.0..10.0.1.255
  10.0.0.0/16 mask=255.255.0.0 addresses=65536 range=10.0.0.0..10.0.255.255
  summarized: 10.0.0.0/16
  [MEDIUM] I002 overlap 10.0.1.0/24 & 10.0.0.0/16 = 10.0.1.0/24
```
