# Data Flow Tracing

The core skill: follow one value from its origin to the screen and find
where it stops behaving as expected.

## Canonical path

```
External API / DB / file / env
  -> API client / query
  -> backend service / controller
  -> processing / transformation
  -> database / cache
  -> backend endpoint (response shape)
  -> frontend request
  -> frontend state
  -> component / props
  -> rendered UI
```

## Method

1. **Name the value.** Which field/record/number is wrong or missing?
2. **Find the origin.** Where does it first enter the app (API, DB, env,
   file, user input)? Record file + line.
3. **Walk hop by hop.** For each hop record: file, function/component,
   operation (fetch, map, filter, transform, store, render), and the
   shape of the data before/after.
4. **Compare shapes at every boundary.** Producer shape vs consumer
   expectation. Most data-path bugs are contract mismatches at a boundary:
   renamed keys, wrapped/unwrapped responses (`{data: [...]}` vs `[...]`),
   type changes, unit/scale changes.
5. **Check the failure point.** The first hop where observed behaviour
   diverges from expected is the prime suspect. Verify with evidence
   (logs, API responses, test output) — not by intuition.
6. **Check error propagation.** Does a failed request get swallowed
   (empty catch, default value, silent `null`)? Trace what the UI shows
   when upstream fails.

## Static vs runtime — label honestly

- **Static analysis:** source reading, grep, contract comparison.
- **Runtime observation:** actual HTTP responses, test runs, browser
  console/network data, DB query results.

Never claim dynamic tracing when only static analysis was done.

## Useful tools

- `scripts/api_inspect.py` for localhost response shapes and contract diffs.
- `scripts/project_detect.py` for entry points and API routes.
- Browser DevTools Network/Console when browser tooling is available.
- `curl` / project HTTP clients for authorised localhost endpoints only.

## Output

A hop-by-hop table: hop, file:line, operation, expected, observed,
evidence type (static/runtime). End with the single most likely break
point and its confidence.
