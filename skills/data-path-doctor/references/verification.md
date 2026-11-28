# Verification

A repair is not complete because the code changed. Prove it.

## Verification ladder (run what exists, in order)

1. **Existing tests** — unit + integration for the affected area.
2. **Lint** — project's configured linter.
3. **Type check** — `tsc`, `mypy`, etc., if configured.
4. **Build** — production build command from `package.json`/docs.
5. **API checks** — localhost responses + contract comparison.
6. **Database checks** — read-only queries proving correct rows.
7. **Browser checks** — Playwright/browser tooling when available
   (see `browser-testing.md`).
8. **Regression test** — new test that fails on the old code, passes on
   the fix. Follow the project's existing framework.

## Status vocabulary (use exactly)

| Status | Meaning |
|---|---|
| `PASSED` | Actually executed and succeeded. |
| `FAILED` | Actually executed and failed. |
| `NOT RUN` | Not executed (say why). |
| `BLOCKED` | Could not run (missing tool/permission/dependency). |
| `NOT AVAILABLE` | Capability does not exist in this environment. |

## Rules

- Never mark a check PASSED unless it ran. Never mark a browser test
  PASSED from source inspection alone.
- Never claim production is verified from a local build.
- Do not install test dependencies without user permission.
- If no tests exist, recommend the smallest appropriate setup instead of
  silently skipping verification.
- Report failures honestly — a failed check after a fix means the fix is
  incomplete or the fix caused a regression. Investigate, don't hide it.
- Check that previously passing tests still pass (no regressions).

## Test discovery

Look for: `package.json` scripts (`test`, `test:unit`, `test:e2e`),
`pytest`/`unittest` config, `playwright.config.*`, `jest`/`vitest` config,
`Makefile` targets, CI workflow commands (`.github/workflows/`).
