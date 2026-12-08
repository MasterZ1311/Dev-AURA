# SQL and PostgreSQL Complete Reference

This manual is a complete, practical reference for PostgreSQL and standard SQL—covering Data Definition Language (DDL), Data Manipulation Language (DML), joins, Common Table Expressions (CTEs), window functions, ACID transactions, indexing, query profiling with `EXPLAIN`, and `psql` CLI meta-commands.

## Table of Contents

1. [DDL: Tables and Constraints](#ddl-tables-and-constraints)
2. [DML: Querying and Modifying Data](#dml-querying-and-modifying-data)
3. [Filtering, Grouping, and Joins](#filtering-grouping-and-joins)
4. [Advanced SQL: CTEs and Window Functions](#advanced-sql-ctes-and-window-functions)
5. [Transactions, ACID, and Isolation Levels](#transactions-acid-and-isolation-levels)
6. [Indexes and Query Performance (`EXPLAIN`)](#indexes-and-query-performance-explain)
7. [`psql` Meta-Commands Reference](#psql-meta-commands-reference)

---

## DDL: Tables and Constraints

Data Definition Language (DDL) defines and alters database structure.

### `CREATE TABLE` and Constraints

```sql
CREATE TABLE users (
  id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  email       TEXT NOT NULL UNIQUE,
  status      TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'suspended')),
  created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE orders (
  id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id     BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  total_cents INTEGER NOT NULL CHECK (total_cents >= 0),
  metadata    JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

**Constraint Reference:**
- `PRIMARY KEY`: Uniquely identifies each row (`UNIQUE` + `NOT NULL`).
- `FOREIGN KEY` (`REFERENCES`): Enforces referential integrity against another table's primary/unique key (`ON DELETE CASCADE` deletes child rows automatically; `ON DELETE RESTRICT` blocks parent deletion).
- `UNIQUE`: Prevents duplicate values in a column or column group.
- `CHECK (...)`: Enforces a boolean condition on every insert or update.
- `NOT NULL`: Disallows `NULL` values.

### `ALTER TABLE` and `DROP TABLE`

```sql
-- Add a column
ALTER TABLE users ADD COLUMN full_name TEXT;

-- Add a constraint
ALTER TABLE users ADD CONSTRAINT users_email_lowercase CHECK (email = LOWER(email));

-- Drop a column
ALTER TABLE users DROP COLUMN full_name;
```

> **Destructive Warning (`DROP TABLE`):** `DROP TABLE orders;` permanently deletes the table and all its data. In production, use `DROP TABLE IF EXISTS orders;` carefully and only after backups. Adding `CASCADE` (`DROP TABLE users CASCADE;`) also drops dependent foreign keys or views.

---

## DML: Querying and Modifying Data

Data Manipulation Language (DML) reads and modifies rows.

### `INSERT ... ON CONFLICT` (Upsert) and `RETURNING`

`ON CONFLICT` handles unique-key collisions atomically without race conditions. `RETURNING` returns the inserted/updated/deleted rows in a single round trip.

```sql
-- Insert a new user, or update timestamp if email already exists
INSERT INTO users (email, status)
VALUES ('alice@example.com', 'active')
ON CONFLICT (email)
DO UPDATE SET status = EXCLUDED.status
RETURNING id, email, created_at;
```

- `ON CONFLICT DO NOTHING`: Silently skips conflicting rows instead of raising an error.
- `EXCLUDED`: Special PostgreSQL alias referencing the row that *would* have been inserted.

### `UPDATE` and `DELETE`

```sql
-- Update specific rows and return updated IDs
UPDATE orders
SET total_cents = 2500
WHERE id = 42
RETURNING id, total_cents;

-- Delete specific rows
DELETE FROM orders
WHERE status = 'cancelled' AND created_at < NOW() - INTERVAL '90 days';
```

> **Destructive Warning (`UPDATE` / `DELETE` without `WHERE`):** Running `DELETE FROM orders;` or `UPDATE users SET status = 'suspended';` without a `WHERE` clause modifies or deletes **every row in the table**. Always wrap risky manual writes in `BEGIN; ...` so you can verify row counts and `ROLLBACK;` if needed.

---

## Filtering, Grouping, and Joins

### Logical SQL Execution Order

Understanding execution order explains why `WHERE` cannot reference `SELECT` aliases or aggregates, while `HAVING` and `ORDER BY` can:

1. `FROM` / `JOIN`
2. `WHERE` (filters individual rows before grouping)
3. `GROUP BY`
4. `HAVING` (filters grouped aggregates)
5. `SELECT` (computes expressions and aliases)
6. `ORDER BY`
7. `LIMIT` / `OFFSET`

### `WHERE`, `GROUP BY`, `HAVING`, `ORDER BY`, `LIMIT`

```sql
SELECT
  user_id,
  COUNT(*) AS order_count,
  SUM(total_cents) AS total_spent_cents
FROM orders
WHERE created_at >= '2026-01-01'
GROUP BY user_id
HAVING COUNT(*) >= 3
ORDER BY total_spent_cents DESC
LIMIT 20 OFFSET 0;
```

### Joins (`INNER`, `LEFT`, `RIGHT`, `FULL`)

| Join Type | What It Returns |
| :--- | :--- |
| `INNER JOIN` | Only rows where the join condition matches in **both** tables. |
| `LEFT JOIN` | All rows from the **left** table, plus matching rows from the right (`NULL` if no match). |
| `RIGHT JOIN` | All rows from the **right** table, plus matching rows from the left (`NULL` if no match). |
| `FULL OUTER JOIN` | All rows from **both** tables, filling `NULL` wherever a side has no match. |

```sql
-- Find all users and their order counts (including users with 0 orders)
SELECT u.id, u.email, COUNT(o.id) AS order_count
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
GROUP BY u.id, u.email;
```

---

## Advanced SQL: CTEs and Window Functions

### Common Table Expressions (`WITH`)

CTEs break complex queries into readable, named temporary result sets for the duration of a single statement.

```sql
WITH high_value_users AS (
  SELECT user_id, SUM(total_cents) AS lifetime_cents
  FROM orders
  GROUP BY user_id
  HAVING SUM(total_cents) > 100000
)
SELECT u.email, h.lifetime_cents
FROM high_value_users h
JOIN users u ON u.id = h.user_id;
```

### Window Functions (`OVER`)

Unlike `GROUP BY` (which collapses rows), window functions compute aggregates or rankings **across a window of rows** while keeping every individual row intact.

| Function | Behavior |
| :--- | :--- |
| `ROW_NUMBER()` | Unique sequential integer per row (`1, 2, 3, 4`). |
| `RANK()` | Ties get the same rank, leaving gaps (`1, 2, 2, 4`). |
| `DENSE_RANK()` | Ties get the same rank, with no gaps (`1, 2, 2, 3`). |
| `SUM(col) OVER (...)` | Running total or partition total without collapsing rows. |

```sql
-- Rank each user's orders by amount and compute a running total per user
SELECT
  id,
  user_id,
  total_cents,
  ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY total_cents DESC) AS order_rank,
  SUM(total_cents) OVER (PARTITION BY user_id ORDER BY created_at) AS running_total_cents
FROM orders;
```

---

## Transactions, ACID, and Isolation Levels

### `BEGIN`, `COMMIT`, `ROLLBACK`

```sql
BEGIN;

UPDATE accounts SET balance_cents = balance_cents - 5000 WHERE id = 1;
UPDATE accounts SET balance_cents = balance_cents + 5000 WHERE id = 2;

-- If everything succeeded:
COMMIT;
-- Or if an error occurred:
-- ROLLBACK;
```

### ACID Properties

- **Atomicity:** All operations in a transaction succeed together or roll back together.
- **Consistency:** Every committed transaction leaves the database satisfying all constraints (`CHECK`, `FOREIGN KEY`, `UNIQUE`).
- **Isolation:** Concurrent transactions do not corrupt each other's intermediate state.
- **Durability:** Once `COMMIT` returns, data is persisted to disk (Write-Ahead Log) even if power fails immediately.

### Isolation Levels

| Level | Dirty Reads | Non-Repeatable Reads | Phantom Reads | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `READ COMMITTED` | Prevented | Possible | Possible | PostgreSQL **default**. Each statement sees data committed before it started. |
| `REPEATABLE READ` | Prevented | Prevented | Prevented (in PG) | Transaction sees a consistent snapshot from its start; may throw serialization errors on write conflicts. |
| `SERIALIZABLE` | Prevented | Prevented | Prevented | Strictest; behaves as if transactions ran one after another. Requires retry logic on `40001` serialization failures. |

---

## Indexes and Query Performance (`EXPLAIN`)

### Index Types

1. **B-Tree (Default):** Best for equality (`=`), range queries (`<`, `>`, `BETWEEN`), sorting (`ORDER BY`), and prefix `LIKE 'abc%'`.
2. **GIN (Generalized Inverted Index):** Best for `JSONB`, arrays (`TEXT[]`), and full-text search (`tsvector`).
3. **Partial Index:** Indexes only a subset of rows matching a `WHERE` predicate—smaller and faster.
4. **`CREATE INDEX CONCURRENTLY`:** Builds an index without locking writes (`INSERT`/`UPDATE`/`DELETE`) on production tables.

```sql
-- Standard B-Tree index (non-blocking in production)
CREATE INDEX CONCURRENTLY idx_orders_user_created
ON orders (user_id, created_at DESC);

-- GIN index for fast JSONB containment queries (@>)
CREATE INDEX CONCURRENTLY idx_orders_metadata_gin
ON orders USING GIN (metadata);

-- Partial index for active users only
CREATE INDEX CONCURRENTLY idx_users_active_email
ON users (email)
WHERE status = 'active';
```

> **Note:** `CREATE INDEX CONCURRENTLY` cannot be run inside a transaction block (`BEGIN ... COMMIT`).

### Profiling with `EXPLAIN (ANALYZE, BUFFERS)`

- `EXPLAIN`: Shows the query planner's **estimated** plan without executing the query.
- `EXPLAIN (ANALYZE, BUFFERS)`: **Actually executes** the query, showing real row counts, execution time, and shared buffer hits/reads.

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM orders WHERE user_id = 42 ORDER BY created_at DESC LIMIT 10;
```

> **Warning:** Because `EXPLAIN ANALYZE` executes the statement, wrap `INSERT`, `UPDATE`, or `DELETE` inside `BEGIN; EXPLAIN ANALYZE ...; ROLLBACK;` when profiling writes.

---

## `psql` Meta-Commands Reference

`psql` is PostgreSQL's interactive terminal client. Meta-commands start with a backslash (`\`) and do not require a trailing semicolon.

```bash
# Connect to a PostgreSQL database
psql "postgres://user:password@localhost:5432/mydb"
```

| Meta-Command | What It Does |
| :--- | :--- |
| `\l` | List all databases on the server. |
| `\c <dbname>` | Switch connection to another database. |
| `\dt` | List all tables in the current schema (`\dt+` includes table sizes). |
| `\d <table>` | Describe a table's columns, types, constraints, and indexes. |
| `\du` | List all database roles and their privileges. |
| `\di` | List all indexes. |
| `\x` | Toggle expanded display (vertical key-value output for wide tables). |
| `\timing` | Toggle execution time reporting (in ms) after every SQL query. |
| `\i <file.sql>` | Execute SQL statements from a local file. |
| `\e` | Open the last query in your default text editor (`$EDITOR`). |
| `\?` | Show help for all `psql` meta-commands. |
| `\q` | Quit `psql`. |
