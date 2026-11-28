# Database Debugging

Default to **read-only**. Never run destructive SQL, migrations, bulk
updates, or deletes without explicit approval.

## Checklist

- **Empty results:** is the table actually empty, or is the query wrong?
  Check filters, joins, date ranges, tenant/owner scoping, soft-delete flags.
- **Wrong results:** incorrect joins (inner vs left), wrong WHERE,
  duplicate rows from fan-out joins, missing DISTINCT/GROUP BY.
- **Schema:** wrong table/column names, type mismatches, nullability,
  missing columns after a migration, ORM model drift.
- **Connection:** wrong host/port/credentials (presence only), pool
  exhaustion, SSL requirements, dev vs prod database confusion.
- **Transactions:** partial writes, uncommitted work, isolation surprises.
- **ORM pitfalls:** lazy-loading N+1, wrong relationship mapping,
  `find` vs `findOne` confusion, raw query escaping.

## Method

1. Read the query/model code. Write down the exact SQL/ORM call.
2. Run a **read-only** equivalent (SELECT with LIMIT, COUNT) against the
   dev database when authorised. Compare expected vs actual rows.
3. Distinguish "no rows exist" from "query excludes existing rows":
   run the query without filters, then add filters back one at a time.
4. Check migrations and schema for drift between environments.
5. Never "fix" empty results by inserting fake data.

## SQLite / PostgreSQL specifics

- SQLite: check file path (relative vs absolute), WAL mode, locked DB,
  `:memory:` vs file confusion.
- PostgreSQL: check schema search_path, case-sensitive identifiers,
  timezone handling for timestamps, connection pooling (PgBouncer).

## Verification

Read-only query before/after, plus a test with seeded fixture data that
proves the query returns the right rows. Report the exact query used.
