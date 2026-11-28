#!/usr/bin/env python3
"""Project intelligence for Data Path Doctor.

Scans a project directory and reports languages, frameworks, package
managers, databases, test frameworks, deployment config, entry points,
API routes and env files as machine-readable JSON.

Every finding is labelled CONFIRMED (direct file/dependency evidence) or
INFERRED (pattern found in source). A dependency listed in a manifest is
CONFIRMED as *declared*; whether it is actively used is only claimed when
source evidence supports it.

Usage:
    python3 project_detect.py [PROJECT_ROOT] [--pretty] [--out FILE]

Standard library only. Read-only: never modifies the target project.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from utilities import emit_json, git_status, iter_project_files, load_json_file, safe_read_text  # noqa: E402

# ---------------------------------------------------------------------------
# Detection tables
# ---------------------------------------------------------------------------

# dependency name (lowercase) -> (category, display name)
JS_DEPS: dict[str, tuple[str, str]] = {
    "react": ("frontend", "React"),
    "react-dom": ("frontend", "React DOM"),
    "next": ("frontend", "Next.js"),
    "vite": ("frontend", "Vite"),
    "vue": ("frontend", "Vue"),
    "@vue/compiler-sfc": ("frontend", "Vue"),
    "nuxt": ("frontend", "Nuxt"),
    "angular": ("frontend", "Angular"),
    "@angular/core": ("frontend", "Angular"),
    "svelte": ("frontend", "Svelte"),
    "sveltekit": ("frontend", "SvelteKit"),
    "@sveltejs/kit": ("frontend", "SvelteKit"),
    "express": ("backend", "Express"),
    "fastify": ("backend", "Fastify"),
    "@nestjs/core": ("backend", "NestJS"),
    "nestjs": ("backend", "NestJS"),
    "pg": ("database", "PostgreSQL (pg)"),
    "mysql2": ("database", "MySQL (mysql2)"),
    "mysql": ("database", "MySQL"),
    "sqlite3": ("database", "SQLite"),
    "better-sqlite3": ("database", "SQLite"),
    "mongodb": ("database", "MongoDB"),
    "mongoose": ("database", "MongoDB (Mongoose)"),
    "redis": ("database", "Redis"),
    "ioredis": ("database", "Redis (ioredis)"),
    "@supabase/supabase-js": ("database", "Supabase"),
    "firebase": ("database", "Firebase"),
    "firebase-admin": ("database", "Firebase Admin"),
    "prisma": ("database", "Prisma"),
    "@prisma/client": ("database", "Prisma Client"),
    "jest": ("test", "Jest"),
    "vitest": ("test", "Vitest"),
    "mocha": ("test", "Mocha"),
    "cypress": ("test", "Cypress"),
    "@playwright/test": ("test", "Playwright"),
    "playwright": ("test", "Playwright"),
    "testing-library": ("test", "Testing Library"),
    "@testing-library/react": ("test", "Testing Library"),
    "typescript": ("language", "TypeScript"),
    "webpack": ("build", "Webpack"),
    "esbuild": ("build", "esbuild"),
    "tailwindcss": ("frontend", "Tailwind CSS"),
}

PY_DEPS: dict[str, tuple[str, str]] = {
    "fastapi": ("backend", "FastAPI"),
    "flask": ("backend", "Flask"),
    "django": ("backend", "Django"),
    "uvicorn": ("backend", "Uvicorn"),
    "sqlalchemy": ("database", "SQLAlchemy"),
    "psycopg2": ("database", "PostgreSQL (psycopg2)"),
    "psycopg": ("database", "PostgreSQL (psycopg)"),
    "pymysql": ("database", "MySQL (PyMySQL)"),
    "mysqlclient": ("database", "MySQL (mysqlclient)"),
    "pymongo": ("database", "MongoDB (PyMongo)"),
    "redis": ("database", "Redis (redis-py)"),
    "supabase": ("database", "Supabase (Python)"),
    "firebase-admin": ("database", "Firebase Admin (Python)"),
    "pytest": ("test", "pytest"),
    "unittest": ("test", "unittest (stdlib)"),
    "httpx": ("api", "httpx"),
    "requests": ("api", "requests"),
    "pydantic": ("validation", "Pydantic"),
    "celery": ("queue", "Celery"),
}

FRAMEWORK_SOURCE_SIGNALS: list[tuple[str, str, str]] = [
    # (category, display, regex)
    ("frontend", "React", r"from\s+['\"]react['\"]|require\(['\"]react['\"]\)|React\.|useState|useEffect"),
    ("frontend", "Next.js", r"next/(?:router|link|image|font)|getServerSideProps|getStaticProps|app router"),
    ("frontend", "Vue", r"from\s+['\"]vue['\"]|defineComponent|createApp\("),
    ("frontend", "Angular", r"@angular/core|@Component|@Injectable"),
    ("frontend", "Svelte", r"from\s+['\"]svelte['\"]|svelte/store"),
    ("backend", "Express", r"express\(\)|app\.listen|require\(['\"]express['\"]\)"),
    ("backend", "Fastify", r"fastify\(\)|require\(['\"]fastify['\"]\)"),
    ("backend", "NestJS", r"@nestjs/core|@Controller|@Injectable"),
    ("backend", "FastAPI", r"FastAPI\(|from\s+fastapi|import\s+fastapi"),
    ("backend", "Flask", r"Flask\(|from\s+flask|import\s+flask"),
    ("backend", "Django", r"django\.|from\s+django|import\s+django"),
    ("database", "PostgreSQL", r"postgres|psycopg|pg\.|createPool|DATABASE_URL.*postgres"),
    ("database", "SQLite", r"sqlite3|sqlite|better-sqlite3"),
    ("database", "MongoDB", r"mongodb|mongoose|pymongo|MongoClient"),
    ("database", "Redis", r"redis|ioredis|createClient.*6379"),
    ("database", "Supabase", r"supabase|@supabase"),
    ("database", "Firebase", r"firebase|firestore"),
]

DEPLOY_SIGNALS: list[tuple[str, str]] = [
    ("Vercel", "vercel.json"),
    ("Netlify", "netlify.toml"),
    ("Cloudflare Pages/Workers", "wrangler.toml"),
    ("Render", "render.yaml"),
    ("Railway", "railway.toml"),
    ("Docker", "Dockerfile"),
    ("Docker Compose", "docker-compose.yml"),
    ("Docker Compose", "compose.yml"),
    ("GitHub Actions", ".github/workflows"),
    ("Fly.io", "fly.toml"),
    ("Heroku", "Procfile"),
    ("Nginx", "nginx.conf"),
]

ENTRY_POINT_NAMES = {
    "index.js", "index.ts", "index.jsx", "index.tsx", "main.js", "main.ts",
    "app.js", "app.ts", "server.js", "server.ts", "main.py", "app.py",
    "manage.py", "wsgi.py", "asgi.py", "index.html", "main.go", "main.rs",
}

ENV_FILE_NAMES = {".env", ".env.example", ".env.sample", ".env.local",
                  ".env.development", ".env.production", ".env.test"}

API_ROUTE_RE = re.compile(
    r"(?:app|router|server)\.(?:get|post|put|patch|delete|all|use)\s*\(\s*['\"`]([^'\"`]+)['\"`]"
    r"|@app\.(?:get|post|put|patch|delete|route)\s*\(\s*['\"]([^'\"]+)['\"]"
    r"|@router\.(?:get|post|put|patch|delete)\s*\(\s*['\"]([^'\"]+)['\"]"
    r"|path\s*:\s*['\"]([^'\"]+)['\"]"
)

LANG_BY_EXT = {
    ".py": "Python", ".js": "JavaScript", ".jsx": "JavaScript (JSX)",
    ".ts": "TypeScript", ".tsx": "TypeScript (TSX)", ".mjs": "JavaScript (ESM)",
    ".cjs": "JavaScript (CJS)", ".vue": "Vue SFC", ".svelte": "Svelte",
    ".html": "HTML", ".css": "CSS", ".go": "Go", ".rs": "Rust",
    ".java": "Java", ".rb": "Ruby", ".php": "PHP", ".cs": "C#",
    ".sql": "SQL", ".sh": "Shell",
}


def _finding(category: str, name: str, level: str, evidence: str) -> dict:
    return {"category": category, "name": name, "level": level, "evidence": evidence}


def detect(root: Path) -> dict:
    root = Path(root)
    findings: list[dict] = []
    languages: dict[str, int] = {}
    entry_points: list[str] = []
    api_routes: list[dict] = []
    env_files: list[str] = []
    test_files: list[str] = []
    config_files: list[str] = []

    files = list(iter_project_files(root))
    rel = lambda p: str(Path(p).relative_to(root)) if Path(p).is_relative_to(root) else str(p)  # noqa: E731

    # --- languages + structure -------------------------------------------------
    for p in files:
        ext = p.suffix.lower()
        if ext in LANG_BY_EXT:
            languages[LANG_BY_EXT[ext]] = languages.get(LANG_BY_EXT[ext], 0) + 1
        if p.name in ENTRY_POINT_NAMES:
            entry_points.append(rel(p))
        if p.name in ENV_FILE_NAMES:
            env_files.append(rel(p))
        if p.name in ("package.json", "requirements.txt", "pyproject.toml", "Pipfile",
                      "poetry.lock", "package-lock.json", "yarn.lock", "pnpm-lock.yaml",
                      "tsconfig.json", "vite.config.js", "vite.config.ts", "next.config.js",
                      "next.config.mjs", "webpack.config.js", "Dockerfile", "docker-compose.yml",
                      "vercel.json", "netlify.toml", "wrangler.toml", "render.yaml",
                      "railway.toml", "fly.toml", "Procfile", ".env.example"):
            config_files.append(rel(p))
        if re.search(r"(\.test\.|\.spec\.|test_.*\.py|_test\.py|.*_test\.go)$", p.name) or "/tests/" in str(p).replace("\\", "/") or "/__tests__/" in str(p).replace("\\", "/"):
            test_files.append(rel(p))

    for lang, count in sorted(languages.items(), key=lambda kv: -kv[1]):
        findings.append(_finding("language", lang, "CONFIRMED", f"{count} source file(s) with this extension"))

    # --- package managers ------------------------------------------------------
    pm = []
    if (root / "package.json").exists():
        pm.append("npm (package.json present)")
    if (root / "package-lock.json").exists():
        pm.append("npm (package-lock.json)")
    if (root / "yarn.lock").exists():
        pm.append("yarn (yarn.lock)")
    if (root / "pnpm-lock.yaml").exists():
        pm.append("pnpm (pnpm-lock.yaml)")
    if (root / "requirements.txt").exists():
        pm.append("pip (requirements.txt)")
    if (root / "pyproject.toml").exists():
        pm.append("pip/poetry (pyproject.toml)")
    if (root / "Pipfile").exists():
        pm.append("pipenv (Pipfile)")
    if (root / "poetry.lock").exists():
        pm.append("poetry (poetry.lock)")
    for m in pm:
        findings.append(_finding("package_manager", m, "CONFIRMED", "manifest/lockfile present"))

    # --- JS dependencies -------------------------------------------------------
    pkg = load_json_file(root / "package.json") or {}
    if isinstance(pkg, dict):
        deps: dict[str, str] = {}
        for section in ("dependencies", "devDependencies", "peerDependencies"):
            if isinstance(pkg.get(section), dict):
                deps.update(pkg[section])
        for dep_name, version in sorted(deps.items()):
            key = dep_name.lower()
            if key in JS_DEPS:
                cat, display = JS_DEPS[key]
                findings.append(_finding(cat, display, "CONFIRMED",
                                         f"package.json: {dep_name}@{version}"))
        if pkg.get("scripts"):
            findings.append(_finding("build", "npm scripts", "CONFIRMED",
                                     f"scripts: {', '.join(sorted(pkg['scripts'].keys())[:12])}"))
        if pkg.get("type") == "module":
            findings.append(_finding("language", "JavaScript ESM", "CONFIRMED", 'package.json "type": "module"'))

    # --- Python dependencies ---------------------------------------------------
    py_deps: dict[str, str] = {}
    req_text = safe_read_text(root / "requirements.txt")
    for line in req_text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("-"):
            continue
        name = re.split(r"[<>=!~;\s\[]", line)[0].strip().lower()
        if name:
            py_deps[name] = line
    pyproject_text = safe_read_text(root / "pyproject.toml")
    for m in re.finditer(r'"([A-Za-z0-9_.\-]+)\s*(?:[<>=!~][^"]*)?"', pyproject_text):
        cand = m.group(1).lower()
        if cand in PY_DEPS:
            py_deps.setdefault(cand, cand)
    for dep_name, raw in sorted(py_deps.items()):
        if dep_name in PY_DEPS:
            cat, display = PY_DEPS[dep_name]
            findings.append(_finding(cat, display, "CONFIRMED", f"requirements/pyproject: {raw}"))

    # --- source-signal inference (sample up to 200 source files) ---------------
    source_files = [p for p in files if p.suffix.lower() in LANG_BY_EXT][:200]
    signal_hits: dict[tuple[str, str], list[str]] = {}
    for p in source_files:
        text = safe_read_text(p)
        if not text:
            continue
        for cat, display, pattern in FRAMEWORK_SOURCE_SIGNALS:
            if re.search(pattern, text):
                signal_hits.setdefault((cat, display), []).append(rel(p))
        for m in API_ROUTE_RE.finditer(text):
            route = next((g for g in m.groups() if g), None)
            if route and route.startswith("/"):
                api_routes.append({"route": route, "file": rel(p)})
    for (cat, display), hits in sorted(signal_hits.items()):
        findings.append(_finding(cat, display, "INFERRED",
                                 f"pattern matched in {len(hits)} file(s), e.g. {hits[0]}"))

    # --- deployment ------------------------------------------------------------
    for display, fname in DEPLOY_SIGNALS:
        target = root / fname
        if target.exists():
            findings.append(_finding("deployment", display, "CONFIRMED", f"{fname} present"))
        elif fname.endswith("/workflows") and (root / fname).is_dir():
            findings.append(_finding("deployment", display, "CONFIRMED", f"{fname}/ present"))

    # --- databases from config hints -------------------------------------------
    for fname in ("prisma/schema.prisma", "drizzle.config.ts", "knexfile.js", "ormconfig.json"):
        if (root / fname).exists():
            findings.append(_finding("database", f"ORM config ({fname})", "CONFIRMED", f"{fname} present"))

    # --- frontend/backend boundary heuristic -----------------------------------
    has_frontend = any(f["category"] == "frontend" for f in findings)
    has_backend = any(f["category"] == "backend" for f in findings)
    boundary = "full-stack" if (has_frontend and has_backend) else (
        "frontend-only" if has_frontend else ("backend-only" if has_backend else "unknown"))

    # Deduplicate findings
    seen: set[tuple[str, str, str]] = set()
    unique: list[dict] = []
    for f in findings:
        key = (f["category"], f["name"], f["level"])
        if key not in seen:
            seen.add(key)
            unique.append(f)

    return {
        "project_root": str(root),
        "boundary": boundary,
        "findings": unique,
        "languages": languages,
        "package_managers": pm,
        "entry_points": sorted(set(entry_points))[:30],
        "api_routes": api_routes[:50],
        "env_files": sorted(set(env_files)),
        "config_files": sorted(set(config_files)),
        "test_files_sample": sorted(set(test_files))[:30],
        "test_file_count": len(set(test_files)),
        "git": git_status(root),
        "notes": [
            "CONFIRMED = direct manifest/file evidence. INFERRED = source-pattern match.",
            "A declared dependency is not proof of active use; cross-check source signals.",
        ],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Detect project structure (read-only).")
    ap.add_argument("root", nargs="?", default=".", help="Project root (default: cwd)")
    ap.add_argument("--out", help="Write JSON to this file instead of stdout")
    args = ap.parse_args()
    root = Path(args.root)
    if not root.exists():
        print(json.dumps({"error": f"Path does not exist: {root}"}), file=sys.stderr)
        return 2
    result = detect(root)
    if args.out:
        Path(args.out).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        emit_json(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
