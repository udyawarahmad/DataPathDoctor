# Fixture: Incorrect async state handling

Component renders before the request finishes and never updates: the fetch
result is stored in a local variable instead of state, and the effect has
no dependency array guard.

Expected diagnosis: inspect request lifecycle + state updates; propose a
tested correction (proper state + loading/error states).
