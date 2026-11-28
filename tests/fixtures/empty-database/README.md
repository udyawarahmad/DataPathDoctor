# Fixture: Empty database results

API returns `[]` because the query filters on a wrong status value
(`status = 'ACTIVE'` while rows use `'active'`). The table is NOT empty.

Expected diagnosis: distinguish empty table from wrong query via read-only
COUNT without filters; never insert fake data automatically.
