# Fixture: Regression scenario

The original bug (price mapping) was fixed in `stocks.js`, but a dependent
component `StockChart.jsx` still reads the old key `price` from a different
shape and now breaks. The fix is incomplete without updating the dependent.

Expected diagnosis: detect downstream failure, identify the relationship,
report the regression, do NOT claim the repair is complete.
