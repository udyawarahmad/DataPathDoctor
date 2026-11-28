# Backend Debugging

Trace the execution path: route → controller → service → data access.

## Checklist

- **Routing:** wrong path, wrong HTTP method, missing route, route order
  shadowing (e.g. `/:id` before `/list`).
- **Requests:** wrong params/payload, missing validation, content-type
  mismatch, body parser not applied.
- **Responses:** wrong shape, wrong status code, missing fields,
  inconsistent envelope (`{data}` vs bare), serialization errors.
- **Middleware/auth:** auth rejecting valid requests, CORS misconfig,
  middleware order, missing headers.
- **Logic:** swallowed exceptions (empty catch), un-awaited promises,
  wrong async handling, timeouts, rate limiting, pagination bugs.
- **Data access:** wrong query, wrong table/column, bad joins/filters,
  N+1 queries, connection failures, pool exhaustion.
- **Contracts:** backend/frontend shape mismatch — compare both sides
  key-by-key with `scripts/api_inspect.py --compare`.

## Method

1. Reproduce with a direct request (curl / test client) to localhost.
2. Read the route handler top-to-bottom. Note every transformation.
3. Check logs for the actual error — do not guess from the symptom.
4. Compare the live response shape against the frontend's expectation.
5. Bisect: which layer first produces wrong data?

## Error handling

- Never swallow errors silently; log with context (route, input shape —
  never secrets).
- Return meaningful status codes: 400 validation, 401/403 auth, 404
  missing, 502/504 upstream, 500 unexpected.
- Distinguish "no data" (empty result, 200) from "failed" (error status).

## Verification

Endpoint tests with realistic payloads, contract tests against the
frontend's expected shape, and a regression test for the fixed path.
