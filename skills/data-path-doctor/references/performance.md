# Performance and Caching Diagnostics

Never call an operation "slow" without measurement or a stated limitation.
Performance work is separate from the primary repair unless requested.

## Checklist

- **Requests:** duplicate API calls, refetch loops, missing debounce,
  waterfall requests that could be parallel.
- **Queries:** N+1 patterns, missing indexes, over-fetching (SELECT *),
  unbounded result sets, missing pagination.
- **Payloads:** oversized responses, uncompressed JSON, images unoptimised.
- **Caching:** wrong cache keys (missing user/param dimension), stale
  results (TTL too long), cache never invalidated, cache stampede.
- **Frontend:** unnecessary rerenders (missing memo/deps), large lists
  without virtualisation, expensive transforms on every render.
- **Compute:** duplicate calculations, repeated parsing/serialisation.

## Method

1. Measure first: timings from logs, DevTools, query plans, or simple
   timestamps. Record numbers.
2. Identify the bottleneck with evidence (which request/query/render?).
3. Propose the smallest optimisation; keep it separate from the bug fix.
4. Re-measure after. Report before/after numbers or state the limitation.

## Caching specifics

- Check TTL, key composition, and invalidation triggers.
- Stale UI data: is it the API, the cache, or the frontend state?
  Bisect by bypassing one layer at a time (with authorisation).
- Never "fix" staleness by disabling cache globally without discussion.
