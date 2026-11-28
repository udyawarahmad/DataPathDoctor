#!/usr/bin/env python3
"""Safe API inspection for Data Path Doctor.

Two modes:

  1. Live inspection (default): GET a localhost URL and report status,
     content-type, JSON validity, top-level keys, and — when --expected-keys
     is given — which expected keys are present/missing. Response bodies are
     summarised by structure (keys/types), never dumped wholesale, and
     sensitive headers/fields are redacted.

  2. Contract comparison: compare two JSON documents (files or inline) and
     report key-level differences. Useful for frontend/backend contract
     mismatches without any network call.

Safety:
  * Only localhost/127.0.0.1/::1 URLs are allowed unless --allow-external is
    passed explicitly.
  * Redirects are NOT followed to a different host.
  * Authorization/Cookie headers are never printed.
  * No request is sent to a URL the user did not explicitly provide.

Usage:
    python3 api_inspect.py http://localhost:3000/api/stocks --expected-keys symbol,price
    python3 api_inspect.py --compare expected.json actual.json
    python3 api_inspect.py --compare-json '{"a":1}' '{"b":2}'
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from utilities import emit_json, is_secret_key, load_json_file, redact_obj  # noqa: E402

_LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1", "[::1]"}
_MAX_BODY_BYTES = 1_000_000


def _is_local(url: str) -> bool:
    host = (urlparse(url).hostname or "").lower()
    return host in _LOCAL_HOSTS


def _summarise_value(value: Any, depth: int = 0) -> Any:
    """Structural summary: keys + types, no raw payload dump."""
    if depth > 3:
        return f"<{type(value).__name__}>"
    if isinstance(value, dict):
        return {k: _summarise_value(v, depth + 1) for k, v in list(value.items())[:50]}
    if isinstance(value, list):
        if not value:
            return []
        return [_summarise_value(value[0], depth + 1), f"... ({len(value)} items)"]
    return f"<{type(value).__name__}>"


def _top_level_keys(body: Any) -> list[str]:
    if isinstance(body, dict):
        return sorted(body.keys())
    if isinstance(body, list) and body and isinstance(body[0], dict):
        return sorted(body[0].keys())
    return []


def inspect_url(url: str, timeout: float, expected_keys: list[str],
                allow_external: bool) -> dict:
    if not url.startswith(("http://", "https://")):
        return {"error": "URL must start with http:// or https://", "url": "[URL omitted: may contain credentials]"}
    if not _is_local(url) and not allow_external:
        return {
            "error": "Refusing non-localhost URL without --allow-external",
            "url": "[URL omitted: may contain credentials]",
            "hint": "Pass --allow-external only for endpoints you are authorised to test.",
        }
    req = urllib.request.Request(url, headers={"Accept": "application/json",
                                                "User-Agent": "data-path-doctor/1.0"})
    result: dict[str, Any] = {"url": "[URL omitted: may contain credentials]", "method": "GET"}
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirectToOtherHost())
        with opener.open(req, timeout=timeout) as resp:
            raw = resp.read(_MAX_BODY_BYTES)
            result["status"] = resp.status
            result["content_type"] = resp.headers.get("Content-Type", "")
            result["headers_present"] = sorted(
                h for h in resp.headers.keys() if not is_secret_key(h))
            body_text = raw.decode("utf-8", errors="replace")
            try:
                body = json.loads(body_text)
                result["json_valid"] = True
                result["structure"] = _summarise_value(body)
                result["top_level_keys"] = _top_level_keys(body)
            except json.JSONDecodeError:
                result["json_valid"] = False
                result["body_omitted"] = "Non-JSON body withheld"
    except urllib.error.HTTPError as e:
        result["status"] = e.code
        result["http_error"] = True
        try:
            body_text = e.read(_MAX_BODY_BYTES).decode("utf-8", errors="replace")
            try:
                result["error_body_structure"] = _summarise_value(json.loads(body_text))
            except json.JSONDecodeError:
                result["error_body_omitted"] = "Non-JSON body withheld"
        except Exception:
            pass
    except Exception as e:  # connection refused, timeout, DNS, ...
        result["error"] = f"{type(e).__name__}: request failed (details withheld)"
        result["status"] = None

    if expected_keys and "top_level_keys" in result:
        actual = set(result["top_level_keys"])
        expected = set(expected_keys)
        result["expected_keys"] = sorted(expected)
        result["missing_keys"] = sorted(expected - actual)
        result["unexpected_keys"] = sorted(actual - expected)
        result["contract_match"] = not (expected - actual)
    return redact_obj(result)


class NoRedirectToOtherHost(urllib.request.HTTPRedirectHandler):
    """Refuse redirects that leave the original host."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        orig = urlparse(req.full_url)
        new = urlparse(newurl)
        if (orig.scheme, orig.hostname, orig.port) != (new.scheme, new.hostname, new.port):
            return None  # urllib will raise HTTPError for the redirect
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def compare_contracts(expected: Any, actual: Any) -> dict:
    """Key-level diff between two JSON documents (first list item if list)."""
    def keys_of(doc: Any) -> set[str]:
        if isinstance(doc, dict):
            return set(doc.keys())
        if isinstance(doc, list) and doc and isinstance(doc[0], dict):
            return set(doc[0].keys())
        return set()

    exp_keys, act_keys = keys_of(expected), keys_of(actual)
    return {
        "expected_keys": sorted(exp_keys),
        "actual_keys": sorted(act_keys),
        "missing_in_actual": sorted(exp_keys - act_keys),
        "extra_in_actual": sorted(act_keys - exp_keys),
        "contract_match": exp_keys == act_keys,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Safe API inspection / contract comparison.")
    ap.add_argument("url", nargs="?", help="Localhost URL to GET")
    ap.add_argument("--expected-keys", help="Comma-separated expected top-level keys")
    ap.add_argument("--timeout", type=float, default=10.0)
    ap.add_argument("--allow-external", action="store_true",
                    help="Allow non-localhost URLs (only for authorised endpoints)")
    ap.add_argument("--compare", nargs=2, metavar=("EXPECTED_JSON", "ACTUAL_JSON"),
                    help="Compare two JSON files instead of making a request")
    ap.add_argument("--compare-json", nargs=2, metavar=("EXPECTED", "ACTUAL"),
                    help="Compare two inline JSON strings")
    ap.add_argument("--out", help="Write JSON to this file instead of stdout")
    args = ap.parse_args()

    if args.compare:
        expected = load_json_file(Path(args.compare[0]))
        actual = load_json_file(Path(args.compare[1]))
        if expected is None or actual is None:
            print(json.dumps({"error": "Could not parse one of the JSON files"}), file=sys.stderr)
            return 2
        result = compare_contracts(expected, actual)
    elif args.compare_json:
        try:
            expected = json.loads(args.compare_json[0])
            actual = json.loads(args.compare_json[1])
        except json.JSONDecodeError as e:
            print(json.dumps({"error": f"Invalid JSON: {e}"}), file=sys.stderr)
            return 2
        result = compare_contracts(expected, actual)
    elif args.url:
        expected_keys = [k.strip() for k in (args.expected_keys or "").split(",") if k.strip()]
        result = inspect_url(args.url, args.timeout, expected_keys, args.allow_external)
    else:
        ap.print_help()
        return 2

    if args.out:
        Path(args.out).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    else:
        emit_json(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
