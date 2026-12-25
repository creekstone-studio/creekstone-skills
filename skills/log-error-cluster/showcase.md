# Showcase — Two differing error lines collapse into one template

Timestamps, IPs and UUIDs are masked before grouping, so repeated incidents stand out.

```bash
cat app.log | python3 scripts/log_cluster.py -
```

```text
lines=3 templates=2 error_clusters=1
  x2 L1-2 <TS> ERROR connect failed host=<IP> id=<UUID>
```
