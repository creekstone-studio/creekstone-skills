# Showcase — 183-day threshold crossed, with a treaty tie-breaker candidate

Counts days per person, country and year and lists tie-breaker review cases.

```bash
python3 scripts/residency_days.py stays.csv
```

```text
Alice | Germany | 2026: 181 days
Bob | Germany | 2026: 183 days  OVER
Carol | France | 2026: 183 days  OVER
Carol | Germany | 2026: 214 days  OVER
TIE-BREAKER Carol 2026: France, Germany
```
