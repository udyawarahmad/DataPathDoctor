# API Debugging

Supports REST primarily; GraphQL/WebSocket/third-party APIs with the same
evidence discipline.

## Automated inspection

```bash
# Live localhost inspection (structure only, no body dump)
python3 scripts/api_inspect.py http://localhost:3000/api/stocks --expected-keys symbol,price

# Contract comparison without network
python3 scripts/api_inspect.py --compare expected.json actual.json
```

## Checklist

1. **Discovery:** list routes from code (`project_detect.py` API routes).
2. **Method/path:** is the client calling the route that exists?
3. **Params/payload:** query vs body, naming (snake_case vs camelCase),
   required fields, types.
4. **Headers:** content-type, auth (presence only — never values), CORS.
5. **Status:** 2xx/4xx/5xx meaning; 401 vs 403 vs 404 vs 422.
6. **Body:** JSON valid? Envelope shape? Error shape consistent?
7. **Schema:** expected keys vs actual keys; missing/extra/type changes.
8. **Behaviour:** pagination (page size, cursor, total), rate limits
   (429 + Retry-After), timeouts, retries (idempotency!), redirects.
9. **Regression:** did a recent change alter the contract? Check git log
   for the route and the client.

## Rules

- Never print auth headers, tokens, or sensitive response fields.
- Never send requests to production/external APIs without explicit
  authorisation. Localhost and known dev endpoints only by default.
- Do not follow redirects to a different host (the script refuses).
- A 200 with an error-shaped body is still a failure — check the body.

## Contract mismatch workflow

1. Capture the actual response shape (keys + types).
2. Capture what the consumer expects (read the client code).
3. Diff key-by-key. Name the exact mismatched keys.
4. Decide the fix side: change producer, consumer, or add an adapter —
   smallest change that preserves the public contract.
5. Add a contract/regression test pinning the agreed shape.
