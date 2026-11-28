# Fixture: Incorrect API URL

Frontend requests `/api/stock` (singular) but the backend route is
`/api/stocks` (plural). Every request 404s.

Expected diagnosis: identify actual request path vs intended route;
propose minimal URL fix.
