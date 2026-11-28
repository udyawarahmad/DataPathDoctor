#!/usr/bin/env python3
"""Shared utilities for Data Path Doctor scripts.

Standard-library only. All helpers are defensive: they never print secret
values, never follow unsafe paths, and degrade gracefully on malformed input.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Iterable, Optional

# ---------------------------------------------------------------------------
# Secret redaction
# ---------------------------------------------------------------------------

_SECRET_KEY_RE = re.compile(
    r"(?i)(api[_-]?key|secret|password|passwd|pwd|token|auth|credential|private[_-]?key|access[_-]?key|session[_-]?key|bearer)"
)
_SECRET_VALUE_RE = re.compile(
    r"(?i)(sk-[A-Za-z0-9_\-]{8,}|ghp_[A-Za-z0-9]{8,}|gho_[A-Za-z0-9]{8,}|AKIA[A-Z0-9]{16}|xox[baprs]-[A-Za-z0-9\-]{8,}|AIza[A-Za-z0-9_\-]{10,})"
)
_BEARER_RE = re.compile(r"(?i)(bearer\s+)[A-Za-z0-9_\-\.]+")
_KV_SECRET_RE = re.compile(
    r"(?i)((?:api[_-]?key|secret|password|token|credential)\s*[:=]\s*)([^\s,;\"']+)"
)
# "key is <token>" / "secret is <token>" forms (token must look secret-like:
# contains a hyphen/underscore/digit and is reasonably long, so ordinary
# words like "key is missing" are not redacted).
_IS_SECRET_RE = re.compile(
    r"(?i)((?:api[_-]?key|key|secret|password|token|credential)\s+is\s+)"
    r"([A-Za-z0-9_\-]{8,}(?:[\-_.][A-Za-z0-9_\-]{2,})+)"
)


def is_secret_key(name: str) -> bool:
    """Return True if an env/config key name looks sensitive."""
    return bool(_SECRET_KEY_RE.search(name or ""))


def redact_text(text: str) -> str:
    """Replace likely secret values in free text with [REDACTED]."""
    if not isinstance(text, str):
        return text
    text = _SECRET_VALUE_RE.sub("[REDACTED]", text)
    text = _BEARER_RE.sub(r"\1[REDACTED]", text)
    text = _KV_SECRET_RE.sub(r"\1[REDACTED]", text)
    text = _IS_SECRET_RE.sub(r"\1[REDACTED]", text)
    return text


def redact_obj(obj: Any) -> Any:
    """Recursively redact values whose keys look sensitive."""
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if is_secret_key(str(k)):
                out[k] = "[REDACTED]"
            else:
                out[k] = redact_obj(v)
        return out
    if isinstance(obj, list):
        return [redact_obj(v) for v in obj]
    if isinstance(obj, str):
        return redact_text(obj)
    return obj


def sanitize_for_report(obj: Any) -> Any:
    """Alias used by report_generator: redact + stringify safely."""
    return redact_obj(obj)


# ---------------------------------------------------------------------------
# Safe filesystem helpers
# ---------------------------------------------------------------------------

_SKIP_DIRS = {
    ".git", ".hg", ".svn", "__pycache__", "node_modules", ".venv", "venv",
    ".next", "dist", "build", "out", "target", ".cache", ".mypy_cache",
    ".pytest_cache", ".ruff_cache", ".turbo", ".parcel-cache", "coverage",
    ".playwright", "vendor", ".idea", ".vscode",
}

_SOURCE_EXTS = {
    ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".py", ".rb", ".go",
    ".java", ".php", ".cs", ".vue", ".svelte", ".html", ".json", ".yaml",
    ".yml", ".toml", ".ini", ".cfg", ".env", ".sh", ".sql", ".graphql",
    ".gql", ".prisma",
}


def safe_read_text(path: Path, max_bytes: int = 262_144) -> str:
    """Read a text file safely; return '' on any error. Never raises."""
    try:
        with path.open("rb") as handle:
            data = handle.read(max_bytes)
        return data.decode("utf-8", errors="replace")
    except Exception:
        return ""


def iter_project_files(root: Path, max_files: int = 5000) -> Iterable[Path]:
    """Yield files under root, skipping VCS/build/dependency dirs."""
    root = Path(root)
    if not root.exists():
        return
    count = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in _SKIP_DIRS and not d.startswith(".git")]
        for fn in filenames:
            count += 1
            if count > max_files:
                return
            candidate = Path(dirpath) / fn
            if not candidate.is_symlink() and is_within(root, candidate):
                yield candidate


def is_within(root: Path, candidate: Path) -> bool:
    """True if candidate resolves inside root (symlink-safe check)."""
    try:
        root_r = Path(root).resolve()
        cand_r = Path(candidate).resolve()
        return cand_r == root_r or root_r in cand_r.parents
    except Exception:
        return False


# ---------------------------------------------------------------------------
# JSON / output helpers
# ---------------------------------------------------------------------------

def emit_json(obj: Any, pretty: bool = True) -> None:
    sys.stdout.write(json.dumps(redact_obj(obj), indent=2 if pretty else None, ensure_ascii=False) + "\n")


def load_json_file(path: Path) -> Optional[Any]:
    try:
        return json.loads(safe_read_text(Path(path)))
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Git helpers (read-only)
# ---------------------------------------------------------------------------

def git_status(root: Path) -> dict:
    """Return read-only git working-tree info. Never modifies anything."""
    info: dict[str, Any] = {"is_git_repo": False, "branch": None, "dirty": False, "changed_files": []}
    try:
        r = subprocess.run(
            ["git", "-C", str(root), "status", "--porcelain"],
            capture_output=True, text=True, timeout=10,
        )
        if r.returncode != 0:
            return info
        info["is_git_repo"] = True
        info["dirty"] = bool(r.stdout.strip())
        changed = [ln[3:].strip() for ln in r.stdout.splitlines() if len(ln) > 3]
        info["changed_files"] = changed[:100]
        b = subprocess.run(
            ["git", "-C", str(root), "branch", "--show-current"],
            capture_output=True, text=True, timeout=10,
        )
        if b.returncode == 0:
            info["branch"] = b.stdout.strip() or None
    except Exception:
        pass
    return info


# ---------------------------------------------------------------------------
# Env-file parsing (values are never returned to callers that only need names)
# ---------------------------------------------------------------------------

_ENV_LINE_RE = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)\s*$")


def parse_env_file(path: Path) -> dict[str, str]:
    """Parse a .env-style file into {NAME: value}. Malformed lines are skipped.

    Callers MUST NOT print the values. Use parse_env_names() when only names
    are needed.
    """
    result: dict[str, str] = {}
    text = safe_read_text(Path(path))
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = _ENV_LINE_RE.match(line)
        if not m:
            continue
        name, value = m.group(1), m.group(2).strip()
        # Strip surrounding quotes
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        result[name] = value
    return result


def parse_env_names(path: Path) -> list[str]:
    return sorted(parse_env_file(path).keys())


# ---------------------------------------------------------------------------
# Verification status vocabulary (shared contract)
# ---------------------------------------------------------------------------

VERIFICATION_STATUSES = ("PASSED", "FAILED", "NOT RUN", "BLOCKED", "NOT AVAILABLE")
CONFIDENCE_LEVELS = ("HIGH", "MEDIUM", "LOW")


def normalize_status(status: str) -> str:
    s = (status or "NOT RUN").strip().upper()
    return s if s in VERIFICATION_STATUSES else "NOT RUN"


def normalize_confidence(level: str) -> str:
    s = (level or "LOW").strip().upper()
    return s if s in CONFIDENCE_LEVELS else "LOW"
