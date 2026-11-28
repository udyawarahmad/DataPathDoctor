# Deployment Debugging

"Works locally, fails in production" is almost always configuration drift.

## Platforms to recognise

Vercel (`vercel.json`), Netlify (`netlify.toml`), Cloudflare Pages/Workers
(`wrangler.toml`), Render (`render.yaml`), Railway (`railway.toml`),
Docker (`Dockerfile`, `docker-compose.yml`), Fly.io (`fly.toml`),
traditional VPS (nginx, systemd, PM2).

## Checklist

1. **Build:** correct build command? Output directory? Node/Python version
   pinned? Dependencies installed in the build environment?
2. **Env vars:** all required variables set in production? Compare the
   reference list (`env_check.py`) against production settings — names only.
3. **URLs:** production API URL correct? Client-side code pointing at
   `localhost`? Mixed-content (https page, http API)? CORS origins?
4. **Ports/paths:** app listening on the platform's expected port?
   Static assets served? SPA fallback routing?
5. **Database:** production connection string set? SSL required? Migrations
   run? Seed data present?
6. **Runtime:** version incompatibilities, missing native modules,
   memory limits, timeouts.
7. **Logs:** read user-provided or locally available logs. Never claim
   access to hosting dashboards or remote logs you do not have.

## Method

1. Diff local vs production config (names and non-secret settings only).
2. Reproduce the production build locally (`npm run build`, `python -m ...`)
   and run it with production-like env (names only).
3. Check the first failing step: build → start → first request.
4. Fix config, not code, when the code is correct.

## Rules

- Never deploy automatically. Never change production settings without
  explicit approval.
- Never claim production behaviour is verified from a local build.
- Mark production verification as NOT RUN unless actually tested.
