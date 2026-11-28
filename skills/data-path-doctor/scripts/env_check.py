#!/usr/bin/env python3
"""Environment-variable doctor for Data Path Doctor.

Finds env-var references in source code, compares them against .env /
.env.example files, and reports PRESENT / MISSING / EXAMPLE_ONLY /
UNUSED_CANDIDATE — never values.

Security contract:
  * Secret values are never printed, logged, or written to output files.
  * Only variable NAMES and presence status leave this script.
  * Malformed files are handled safely (bad lines are skipped, not fatal).

Usage:
    python3 env_check.py [PROJECT_ROOT] [--env-file .env] [--example .env.example]
                         [--out FILE] [--fail-on-missing]

Exit codes: 0 ok, 1 missing vars found (only with --fail-on-missing),
            2 usage/IO error.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from utilities import emit_json, iter_project_files, parse_env_file, safe_read_text  # noqa: E402

# Reference patterns: (regex, group_index_of_name)
_REF_PATTERNS: list[tuple[re.Pattern, int]] = [
    (re.compile(r"process\.env\.([A-Za-z_][A-Za-z0-9_]*)"), 1),
    (re.compile(r"import\.meta\.env\.([A-Za-z_][A-Za-z0-9_]*)"), 1),
    (re.compile(r"os\.(?:getenv|environ\.get)\s*\(\s*['\"]([A-Za-z_][A-Za-z0-9_]*)['\"]"), 1),
    (re.compile(r"os\.environ\s*\[\s*['\"]([A-Za-z_][A-Za-z0-9_]*)['\"]\s*\]"), 1),
    (re.compile(r"environ\s*\[\s*['\"]([A-Za-z_][A-Za-z0-9_]*)['\"]\s*\]"), 1),
    (re.compile(r"getenv\s*\(\s*['\"]([A-Za-z_][A-Za-z0-9_]*)['\"]"), 1),
    (re.compile(r"env\s*\(\s*['\"]([A-Za-z_][A-Za-z0-9_]*)['\"]"), 1),          # Laravel-style
    (re.compile(r"Config::getenv\s*\(\s*['\"]([A-Za-z_][A-Za-z0-9_]*)['\"]"), 1),
    (re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}"), 1),                            # shell / compose
    (re.compile(r"\$([A-Za-z_][A-Za-z0-9_]*)"), 1),                                # shell bare (noisy; filtered below)
    (re.compile(r"settings\.([A-Z][A-Z0-9_]{2,})"), 1),                            # Django-ish
    (re.compile(r"config\.([A-Z][A-Z0-9_]{2,})"), 1),
]

_SOURCE_EXTS = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".py", ".rb",
                ".go", ".java", ".php", ".cs", ".vue", ".svelte", ".html",
                ".sh", ".yml", ".yaml", ".toml", ".json", ".md", ".env"}
_SHELL_NOISE = {"HOME", "PATH", "PWD", "USER", "SHELL", "TERM", "LANG", "LC_ALL",
                "IFS", "RANDOM", "HOSTNAME", "PPID", "UID", "EUID", "OPTIND"}


def find_references(root: Path, max_files: int = 2000) -> dict[str, list[str]]:
    """Map env var name -> list of files referencing it (relative paths)."""
    refs: dict[str, list[str]] = {}
    for p in iter_project_files(root, max_files=max_files):
        if p.suffix.lower() not in _SOURCE_EXTS:
            continue
        if p.name.startswith(".env"):
            continue
        text = safe_read_text(p)
        if not text:
            continue
        rel = str(p.relative_to(root)) if p.is_relative_to(root) else str(p)
        for pattern, group in _REF_PATTERNS:
            for m in pattern.finditer(text):
                name = m.group(group)
                if name in _SHELL_NOISE and pattern.pattern.startswith(r"\$"):
                    continue
                refs.setdefault(name, [])
                if rel not in refs[name]:
                    refs[name].append(rel)
    return {k: sorted(v)[:10] for k, v in sorted(refs.items())}


def check(root: Path, env_file: str | None, example_file: str | None) -> dict:
    root = Path(root)
    refs = find_references(root)

    # Resolve env / example files
    env_path = Path(env_file) if env_file else None
    if env_path is None:
        for cand in (".env", ".env.local", ".env.development"):
            if (root / cand).exists():
                env_path = root / cand
                break
    elif not env_path.is_absolute():
        env_path = root / env_path

    example_path = Path(example_file) if example_file else None
    if example_path is None:
        for cand in (".env.example", ".env.sample"):
            if (root / cand).exists():
                example_path = root / cand
                break
    elif not example_path.is_absolute():
        example_path = root / example_path

    present: dict[str, str] = {}
    if env_path and env_path.exists():
        present = parse_env_file(env_path)
    example_names: set[str] = set()
    if example_path and example_path.exists():
        example_names = set(parse_env_file(example_path).keys())

    variables = []
    missing = []
    for name, files in sorted(refs.items()):
        if name in present:
            status = "PRESENT"
        elif name in example_names:
            status = "EXAMPLE_ONLY"
            missing.append(name)
        else:
            status = "MISSING"
            missing.append(name)
        variables.append({"name": name, "status": status, "referenced_in": files})

    # Declared in .env but never referenced in code (candidate unused vars)
    unused_candidates = sorted(set(present.keys()) - set(refs.keys()))

    # Declared in example but missing from .env
    example_missing = sorted(example_names - set(present.keys()))

    # Inconsistent naming: same base with different prefixes/suffixes
    naming_groups: dict[str, list[str]] = {}
    for name in list(refs.keys()) + list(present.keys()):
        base = re.sub(r"^(NEXT_PUBLIC_|VITE_|REACT_APP_|PUBLIC_|APP_)", "", name)
        naming_groups.setdefault(base, []).append(name)
    inconsistent = [
        {"base": base, "variants": sorted(set(v))}
        for base, v in sorted(naming_groups.items()) if len(set(v)) > 1
    ]

    return {
        "project_root": str(root),
        "env_file": str(env_path) if env_path and env_path.exists() else None,
        "example_file": str(example_path) if example_path and example_path.exists() else None,
        "has_example_file": bool(example_path and example_path.exists()),
        "variables": variables,
        "missing": sorted(missing),
        "unused_candidates": unused_candidates,
        "example_missing_from_env": example_missing,
        "inconsistent_naming": inconsistent,
        "counts": {
            "referenced": len(refs),
            "present": sum(1 for v in variables if v["status"] == "PRESENT"),
            "missing": len(missing),
        },
        "security_note": "Values are never included in this output. Only names + presence status.",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Check env vars without revealing values.")
    ap.add_argument("root", nargs="?", default=".", help="Project root (default: cwd)")
    ap.add_argument("--env-file", help="Path to .env file (default: auto-detect)")
    ap.add_argument("--example", help="Path to .env.example (default: auto-detect)")
    ap.add_argument("--out", help="Write JSON to this file instead of stdout")
    ap.add_argument("--fail-on-missing", action="store_true",
                    help="Exit 1 when any referenced variable is missing")
    args = ap.parse_args()
    root = Path(args.root)
    if not root.exists():
        print(json.dumps({"error": f"Path does not exist: {root}"}), file=sys.stderr)
        return 2
    result = check(root, args.env_file, args.example)
    if args.out:
        Path(args.out).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        emit_json(result)
    if args.fail_on_missing and result["missing"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
