# Showcase — Inferred int, bool, float and null values with a conversion report

Converts CSV to JSON or NDJSON and reports column types and format findings.

```bash
python3 scripts/csv_to_json.py items.csv --json
```

```text
{
  "source": "items.csv",
  "columns": [
    "id",
    "name",
    "active",
    "price"
  ],
  "row_count": 2,
  "column_types": {
    "id": [
      "int"
    ],
    "name": [
      "str"
    ],
    "active": [
      "bool"
    ],
    "price": [
      "float",
      "null"
    ]
  },
  "rows": [
    {
      "id": 1,
      "name": "Ada",
      "active": true,
      "price": 9.5
    },
    {
      "id": 2,
      "name": "Lin",
      "active": false,
      "price": null
    }
  ],
  "findings": []
}
```
