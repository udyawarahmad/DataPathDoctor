# Project Detection

Goal: understand the project before diagnosing it. Distinguish **CONFIRMED**
(manifest/file evidence) from **INFERRED** (source-pattern match).

## Automated step

```bash
python3 scripts/project_detect.py <project-root>
```

The script reports: languages, frameworks (frontend/backend/database/test),
package managers, entry points, API routes, env files, config files,
deployment signals, frontend/backend boundary, and git status. It is
read-only and stdlib-only.

## Manual fallback (no Python)

Inspect, in order:

1. `package.json` — dependencies, scripts, `"type"`, framework hints.
2. `requirements.txt` / `pyproject.toml` / `Pipfile` — Python deps.
3. Entry points: `index.*`, `main.*`, `app.*`, `server.*`, `manage.py`, `wsgi.py`.
4. Config: `tsconfig.json`, `vite.config.*`, `next.config.*`, `Dockerfile`,
   `docker-compose.yml`, `vercel.json`, `netlify.toml`, `wrangler.toml`,
   `render.yaml`, `railway.toml`, `fly.toml`, `Procfile`.
5. Env files: `.env*` (names only — never values).
6. Test setup: `jest`/`vitest`/`pytest`/`playwright` config and test dirs.
7. Source signals: framework imports, route definitions, DB clients.

## Frameworks to recognise

- Frontend: React, Next.js, Vite, Vue, Angular, Svelte, Nuxt, plain HTML/CSS/JS.
- Backend: Node.js, Express, Fastify, NestJS, Python, FastAPI, Flask, Django.
- Databases: PostgreSQL, MySQL, SQLite, MongoDB, Redis, Supabase, Firebase.

## Rules

- A dependency in a manifest is *declared*, not proof of active use.
  Cross-check with source signals before claiming it is used.
- If a framework is unsupported by the detector, still investigate the
  source generally — never refuse the task.
- Keep the project map concise: what exists, where the boundaries are,
  and which data sources are plausible. Do not dump the whole tree.
