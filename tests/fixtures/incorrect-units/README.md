# Fixture: Incorrect financial units

Market cap is off by 10^7: API returns crores, UI treats values as rupees
without scaling. 2450 crore displays as 2450 instead of 24,500,000,000.

Expected diagnosis: identify unit mismatch (crores vs rupees), validate
calculation, never silently rewrite source data.
