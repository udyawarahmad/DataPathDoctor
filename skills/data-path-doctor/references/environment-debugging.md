# Environment Debugging

## Automated audit

```bash
python3 scripts/env_check.py <project-root>
```

Reports each referenced variable as `PRESENT`, `MISSING`, or
`EXAMPLE_ONLY`, plus unused candidates and naming inconsistencies.
**Values are never printed.** Do not override this by catting `.env` files
into reports or terminal output.

## Checklist

1. **References:** find every `process.env.X`, `os.getenv("X")`,
   `import.meta.env.X`, `os.environ["X"]`, `${X}` in compose/shell.
2. **Presence:** is each required variable set in the current environment?
3. **Example file:** does `.env.example` exist and list all required vars
   (names only, placeholder values)?
4. **Naming:** consistent prefixes (`NEXT_PUBLIC_`, `VITE_`, `REACT_APP_`),
   no typos, no case drift (`API_URL` vs `ApiUrl`).
5. **Hardcoded config:** secrets or environment-specific values baked into
   source instead of env vars.
6. **Dev vs prod:** which variables differ between environments? Which are
   missing in production (see deployment guide)?
7. **Unused:** declared but never referenced (candidate cleanup — verify
   before removing; dynamic lookups may hide usage).

## Safe fix patterns

- Missing variable → add it to `.env.example` (name + placeholder) and
  tell the user to set it locally. Never invent a real secret.
- Typo/mismatch → fix the reference or the declaration, whichever is
  wrong; add a startup check that fails fast with the variable *name*.
- Hardcoded secret → move to env var, rotate the exposed secret, and
  remove it from git history if it was committed.

## Security

- Never print, log, commit, or upload `.env` contents.
- Never overwrite a user's existing env configuration.
- Reports show `NAME: PRESENT/MISSING` only.
