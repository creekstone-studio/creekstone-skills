# Showcase — Added column, new table and new index produce a migration sketch

Read-only comparison that prints an ALTER TABLE sketch plus a manual note for destructive steps.

```bash
python3 scripts/schema_diff.py old.db new.db --sql
```

```text
tables: 1 -> 2
added tables: orders
changed table users:
  + email TEXT
indexes added: idx_email

-- migration sketch
CREATE TABLE orders (id INTEGER PRIMARY KEY, total REAL NOT NULL);
ALTER TABLE "users" ADD COLUMN "email" TEXT DEFAULT '';
CREATE INDEX idx_email ON users(email);
```
