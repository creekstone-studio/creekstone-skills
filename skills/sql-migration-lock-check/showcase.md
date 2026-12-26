# Showcase — Five risky statements in one migration file

Statically flags lock-heavy and destructive DDL and DML before deploy.

```bash
python3 scripts/migration_lock.py m.sql
```

```text
5 statements, risk HIGH (4 high / 1 medium / 0 low)
HIGH L001 stmt 1: CREATE INDEX without CONCURRENTLY blocks writes on the table (PostgreSQL)  | CREATE INDEX idx_users_email ON users(email);
HIGH L002 stmt 2: ALTER COLUMN TYPE rewrites the whole table under an ACCESS EXCLUSIVE lock  | ALTER TABLE users ALTER COLUMN age TYPE bigint;
HIGH L003 stmt 3: ADD CONSTRAINT validates existing rows under lock; add NOT VALID then VALIDATE CONSTRAINT  | ALTER TABLE orders ADD CONSTRAINT fk_x FOREIGN KEY (x) REFERENCES y(id);
HIGH L006 stmt 4: UPDATE/DELETE without WHERE touches every row  | UPDATE users SET active = false;
MEDIUM L007 stmt 5: ADD COLUMN with DEFAULT may rewrite the table on older PostgreSQL/MySQL versions  | ALTER TABLE users ADD COLUMN score int DEFAULT 0;
```
