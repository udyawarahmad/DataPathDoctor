# Fixture: Production configuration mismatch

App works locally but fails in production: `DATABASE_URL` and
`NEXT_PUBLIC_API_URL` are referenced in code but missing from production
config (only present locally). No secret values are stored here.

Expected diagnosis: compare code references vs production config names;
identify missing settings; protect sensitive values.
