# Fixture: API response mismatch

Backend returns `stock_price`; frontend reads `price`. Prices render undefined.

Expected diagnosis: contract comparison shows missing `price`, extra
`stock_price`; root cause is the frontend mapping; fix maps `stock_price`.
