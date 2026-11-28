# Fixture: Currency / percentage mismatch

Growth is stored as a fraction (0.05 = 5%) but the UI formats it as if it
were already a percent, showing 0.05% instead of 5%. Currency symbol (₹)
disagrees with the USD metadata.

Expected diagnosis: identify representation mismatch; explain expected
representation; test the correction.
