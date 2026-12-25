# Showcase — Price list diff on a composite key

One row added, one removed and one changed on a composite `sku,region` key.

```bash
python3 scripts/csv_diff.py old.csv new.csv --key sku,region
```

```text
key: sku, region  rows: 3 -> 3
added: 1  removed: 1  changed: 1

ADDED:
  + {'sku': 'B-2', 'region': 'US'}

REMOVED:
  - {'sku': 'B-1', 'region': 'US'}

CHANGED:
  ~ {'sku': 'A-2', 'region': 'EU'}  price: '12' -> '13'
```
