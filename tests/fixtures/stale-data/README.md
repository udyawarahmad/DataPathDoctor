# Fixture: Stale data

UI shows old prices because the API caches responses for 3600s and the
frontend never refetches. Timestamps prove data age.

Expected diagnosis: inspect timestamps + cache TTL; identify stale-cache
cause without assuming old data is automatically invalid.
