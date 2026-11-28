# Worked example: response mismatch

Fixture: `tests/fixtures/schema-mismatch`. This example describes static
inspection, not a live server session or an applied fix.

## Symptom and path

Expected: stock prices appear. Static path:

`server.js` returns `stock_price` → `src/api/stocks.js` reads `s.price` →
UI receives an absent value.

Run from the repository root:

```sh
python3 skills/data-path-doctor/scripts/api_inspect.py --compare tests/fixtures/schema-mismatch/expected.json tests/fixtures/schema-mismatch/actual.json
```

Observed contract comparison:

- `missing_in_actual`: `["price"]`
- `extra_in_actual`: `["stock_price"]`
- `contract_match`: `false`

## Diagnosis

HIGH confidence in a static contract mismatch: the producer and consumer
use different property names. No HTTP success or browser rendering is
inferred from reading JSON files.

## Suggested repair (not applied)

Map `price: s.stock_price` in the frontend adapter. Preserve the UI's internal
shape; inspect all dependent consumers before editing. Add a regression
using the actual adapter and the project's test framework, asserting a
nonzero known fixture price and handling absent prices explicitly.

| Verification | Status | Evidence |
|---|---|---|
| JSON contract comparison | PASSED | Script executed; correctly reported mismatch |
| Application regression | NOT RUN | Proposed, not generated/executed here |
| Application build | NOT RUN | No dependencies installed |
| Browser | NOT AVAILABLE | No browser session used |

Files modified by this example: **0**. Runtime and production behaviour
remain unverified. `report_generator.py --demo` is explicitly illustrative,
not verification evidence.
