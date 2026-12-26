# Showcase — Removed field, nullable change, required argument and enum removal

Classifies breaking schema changes and lists additions separately.

```bash
python3 scripts/graphql_diff.py old.graphql new.graphql
```

```text
types: 5 -> 6  breaking: 5  additions: 3
[G003] HIGH   User.email: field email removed
[G004] HIGH   User.name: field type changed from String! to String
[G005] HIGH   Query.user(includeDeleted): required argument includeDeleted: Boolean! added
[G008] HIGH   Role.GUEST: enum value GUEST removed
[G009] MEDIUM SearchResult|Order: union member Order removed
[ADD] Product: type Product added
[ADD] Query.orders(cursor): optional argument cursor: String added
[ADD] Query.products: field products: [Product!]! added
```
