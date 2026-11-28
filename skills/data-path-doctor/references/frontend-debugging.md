# Frontend Debugging

Investigate the UI only after checking upstream data. An empty component
is usually a data problem, not a rendering problem.

## Checklist

- **Values:** `undefined`, `null`, wrong types, NaN, empty strings.
- **Extraction:** wrong response property, wrong nesting (`data.data`),
  array-vs-object confusion, renamed API keys.
- **Props/state:** wrong prop names, missing props, stale state, state
  updated in the wrong place, derived state that never refreshes.
- **Hooks (React):** missing/incorrect `useEffect` deps, fetch in render,
  no cleanup, double-invocation in StrictMode, async setState after unmount.
- **Lifecycle:** rendering before data arrives, missing loading state,
  missing error state, conditional rendering that hides valid data.
- **Requests:** duplicate requests, race conditions (last response wins
  regardless of order), requests fired with stale params, wrong URL/method.
- **Formatting:** date parsing, timezone shifts, currency formatting,
  number precision, chart config (labels/series mismatch).
- **SSR/hydration (Next.js):** server/client markup mismatch, data fetched
  on server but read on client under a different key.

## Method

1. Confirm what the API actually returns (runtime > assumption).
2. Find where the frontend reads it. Compare key-by-key.
3. Trace state: request → state setter → render. Check for stale closures
   and missing dependency arrays.
4. Check the console and network tab when browser tooling exists.
5. Reproduce with a minimal component/test before changing code.

## Common root causes

- `response.price` vs actual `response.stock_price` (contract mismatch).
- Fetch completes after first render; no re-render because state was set
  on a stale object or the effect never re-ran.
- `useEffect` with `[]` deps reading props that change later.
- List keyed incorrectly, so React reuses stale rows.

## Verification

Component/unit test with a realistic API payload, plus a browser check
(console clean, network 200, UI shows expected values) when available.
