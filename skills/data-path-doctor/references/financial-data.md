# Financial Data Integrity

Specialist checks for financial dashboards, stock screeners, and analytics.
An unusual value triggers investigation — never automatic correction.
A zero may be legitimate. Never silently rewrite source data.

## Price integrity

- Zero/negative/missing prices where the source should have them.
- Stale prices (timestamps far behind market close / last update).
- Wrong field mapping (e.g. `price` vs `stock_price` vs `close`).
- Unit errors (paise vs rupees, cents vs dollars).
- Precision loss from premature rounding.

## Currency integrity

- INR/USD conversion applied twice or not at all.
- Currency symbol vs metadata mismatch (₹ with USD data).
- Mixed currencies across related records without conversion.
- Exchange rate stale or inverted (USD/INR vs INR/USD).

## Units and scaling

Recognise: units, thousands, millions, lakhs (10^5), crores (10^7),
billions (10^9). A value off by exactly 10/100/1000/10^5/10^7 is a
scaling bug until proven otherwise. Check whether the API returns raw
values and the UI scales them (or vice versa).

## Percentages

- `5` vs `0.05` representation confusion (5% vs 0.05%).
- Growth/return formulas: `(new - old) / old`, not `/ new`.
- Percentage points vs percent change.
- Formatting multiplying by 100 twice.

## Dates and staleness

- Timezone shifts (IST vs UTC) moving a value to the wrong day.
- Reporting-period mismatches (quarter vs month).
- Missing historical periods, wrong sort order (oldest first vs newest).
- Data older than the expected refresh cadence — check cache/TTL first.

## Calculations (validate, don't assume)

Market cap = price × shares outstanding. P/E = price / EPS.
Margins = profit / revenue. Recompute from raw inputs and compare.
Distinguish raw source values from calculated values in the report.

## Method

1. Get the raw API payload. Recompute key figures by hand/script.
2. Compare raw → transformed → displayed at each step.
3. Flag anomalies with evidence; propose fixes only with user approval.
4. Add regression tests pinning the conversion/formula.
