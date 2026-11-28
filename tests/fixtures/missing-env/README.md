# Fixture: Missing environment variable

Scenario: app cannot reach its API because `STOCK_API_URL` is referenced in
code but absent from `.env` (present only in `.env.example`).

Expected diagnosis: env_check reports STOCK_API_URL as EXAMPLE_ONLY/MISSING,
never reveals other values, suggests adding it to `.env.example` + local `.env`.
