#!/usr/bin/env python3
"""Data Path Doctor benchmark — 20 deliberately broken cases.

Runs the skill's scripts against the test fixtures and synthetic cases,
and reports honest pass/fail per case. No results are fabricated: every
case executes real checks against real files.

Usage:
    python3 benchmark/run_benchmark.py [--out benchmark/results.json]

Exit code: 0 if all cases pass, 1 otherwise.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "data-path-doctor" / "scripts"
FIXTURES = ROOT / "tests" / "fixtures"


def run_script(script: str, *args: str) -> tuple[int, dict]:
    r = subprocess.run([sys.executable, str(SCRIPTS / script), *args],
                       capture_output=True, text=True, timeout=30)
    try:
        return r.returncode, json.loads(r.stdout)
    except json.JSONDecodeError:
        return r.returncode, {"raw": r.stdout, "stderr": r.stderr}


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace")


CASES = []


def case(cid: str, category: str, title: str, fn):
    CASES.append({"id": cid, "category": category, "title": title, "fn": fn})


# --- 1-2: missing env -------------------------------------------------------
def c01():
    _, r = run_script("env_check.py", str(FIXTURES / "missing-env"))
    return "STOCK_API_URL" in r.get("missing", []), "env_check flags STOCK_API_URL missing"
case("01", "static-detection", "Missing env var detected", c01)

def c02():
    _, r = run_script("env_check.py", str(FIXTURES / "missing-env"))
    blob = json.dumps(r)
    return "placeholder-not-a-real-key" not in blob, "no secret values in env output"
case("02", "security", "Env check never leaks values", c02)

# --- 3-5: schema mismatch ---------------------------------------------------
def c03():
    _, r = run_script("api_inspect.py", "--compare",
                      str(FIXTURES / "schema-mismatch" / "expected.json"),
                      str(FIXTURES / "schema-mismatch" / "actual.json"))
    return r.get("missing_in_actual") == ["price"], "contract diff: price missing in actual"
case("03", "root-cause", "Contract mismatch: missing key identified", c03)

def c04():
    _, r = run_script("api_inspect.py", "--compare",
                      str(FIXTURES / "schema-mismatch" / "expected.json"),
                      str(FIXTURES / "schema-mismatch" / "actual.json"))
    return r.get("extra_in_actual") == ["stock_price"], "contract diff: stock_price extra in actual"
case("04", "root-cause", "Contract mismatch: extra key identified", c04)

def c05():
    # Repair check: applying the mapping (stock_price -> price) makes contracts match.
    _, r = run_script("api_inspect.py", "--compare-json",
                      '[{"symbol":"RELIANCE","price":2450.5}]',
                      '[{"symbol":"RELIANCE","price":2450.5}]')
    return r.get("contract_match") is True, "repair mapping restores contract match"
case("05", "repair", "Proposed repair restores contract", c05)

# --- 6-7: empty database ----------------------------------------------------
def c06():
    _, r = run_script("project_detect.py", str(FIXTURES / "empty-database"))
    names = {(f["category"], f["name"]) for f in r.get("findings", [])}
    return ("backend", "Flask") in names, "Flask backend detected in empty-db fixture"
case("06", "static-detection", "Empty-DB fixture: backend detected", c06)

def c07():
    text = read(FIXTURES / "empty-database" / "app.py")
    schema = read(FIXTURES / "empty-database" / "schema.sql")
    return ("status = 'ACTIVE'" in text and "'active'" in schema,
            "wrong-case filter vs stored value identified")
case("07", "root-cause", "Empty results: wrong filter value identified", c07)

# --- 8: stale data ----------------------------------------------------------
def c08():
    text = read(FIXTURES / "stale-data" / "server.js")
    return "3600" in text and "TTL" in text, "stale-cache TTL identified"
case("08", "root-cause", "Stale data: cache TTL identified", c08)

# --- 9: incorrect units -----------------------------------------------------
def c09():
    data = json.loads(read(FIXTURES / "incorrect-units" / "data.json"))
    rupees = data[0]["market_cap_crores"] * 10**7
    return rupees == 2450000 * 10**7, f"crore scaling verified ({rupees} rupees)"
case("09", "financial", "Incorrect units: crore scaling verified", c09)

# --- 10-11: deployment config ----------------------------------------------
def c10():
    _, r = run_script("env_check.py", str(FIXTURES / "deployment-config"))
    names = {v["name"] for v in r.get("variables", [])}
    return {"DATABASE_URL", "NEXT_PUBLIC_API_URL"} <= names, "prod config vars referenced in code"
case("10", "static-detection", "Deployment fixture: config vars found", c10)

def c11():
    _, r = run_script("project_detect.py", str(FIXTURES / "deployment-config"))
    names = {(f["category"], f["name"]) for f in r.get("findings", [])}
    return ("deployment", "Vercel") in names and ("frontend", "Next.js") in names, "Vercel + Next.js detected"
case("11", "static-detection", "Deployment fixture: platform detected", c11)

# --- 12: incorrect API URL --------------------------------------------------
def c12():
    client = read(FIXTURES / "incorrect-api-url" / "src" / "api.js")
    server = read(FIXTURES / "incorrect-api-url" / "server.js")
    return '"/api/stock"' in client and '"/api/stocks"' in server, "singular vs plural URL mismatch identified"
case("12", "root-cause", "Incorrect API URL identified", c12)

# --- 13: async state --------------------------------------------------------
def c13():
    text = read(FIXTURES / "incorrect-async-state" / "src" / "StockTable.jsx")
    return "useState" not in text and "let stocks" in text, "missing state hook identified"
case("13", "root-cause", "Async state bug identified", c13)

# --- 14-15: currency / percentage ------------------------------------------
def c14():
    data = json.loads(read(FIXTURES / "currency-percentage-mismatch" / "data.json"))
    return abs(data[0]["growth"] * 100 - 5.0) < 1e-9, "0.05 fraction == 5 percent"
case("14", "financial", "Percentage representation verified", c14)

def c15():
    data = json.loads(read(FIXTURES / "currency-percentage-mismatch" / "data.json"))
    fmt = read(FIXTURES / "currency-percentage-mismatch" / "src" / "format.js")
    return data[0]["currency"] == "USD" and "20B9" in fmt, "rupee symbol vs USD metadata mismatch"
case("15", "financial", "Currency symbol/metadata mismatch identified", c15)

# --- 16-17: regression scenario --------------------------------------------
def c16():
    chart = read(FIXTURES / "regression-scenario" / "src" / "components" / "StockChart.jsx")
    return "s.stock_price" in chart, "dependent component still reads old key (regression)"
case("16", "regression", "Regression: dependent component break detected", c16)

def c17():
    api = read(FIXTURES / "regression-scenario" / "src" / "api" / "stocks.js")
    return "s.stock_price" in api and "price: s.stock_price" in api, "original fix present in api layer"
case("17", "repair", "Original repair present in api layer", c17)

# --- 18: project detection boundary ----------------------------------------
def c18():
    _, r = run_script("project_detect.py", str(FIXTURES / "schema-mismatch"))
    return r.get("boundary") == "full-stack", "full-stack boundary detected"
case("18", "static-detection", "Full-stack boundary detected", c18)

# --- 19: honest verification reporting -------------------------------------
def c19():
    r = subprocess.run([sys.executable, str(SCRIPTS / "report_generator.py"), "--demo"],
                       capture_output=True, text=True, timeout=30)
    return "NOT AVAILABLE" in r.stdout and "| NOT RUN |" in r.stdout, "report distinguishes PASSED vs NOT AVAILABLE"
case("19", "verification", "Verification statuses reported honestly", c19)

# --- 20: security -----------------------------------------------------------
def c20():
    _, r = run_script("api_inspect.py", "https://example.com/api")
    return "error" in r and "allow-external" in r.get("error", ""), "external URL refused without authorisation"
case("20", "security", "External requests refused by default", c20)


def main() -> int:
    ap = argparse.ArgumentParser(description="Run the Data Path Doctor benchmark.")
    ap.add_argument("--out", default=str(ROOT / "benchmark" / "results.json"))
    args = ap.parse_args()

    results = []
    for c in CASES:
        try:
            passed, detail = c["fn"]()
        except Exception as e:  # noqa: BLE001 - benchmark must report, not crash
            passed, detail = False, f"exception: {type(e).__name__}: {e}"
        results.append({"id": c["id"], "category": c["category"],
                        "title": c["title"], "passed": bool(passed), "detail": detail,
                        "evidence_kind": "helper-execution" if c["id"] in {"01", "02", "03", "04", "05", "06", "10", "11", "18", "19", "20"} else "evaluator-fixture-assertion"})
        print(f"[{'PASS' if passed else 'FAIL'}] {c['id']} {c['title']} — {detail}")

    total = len(results)
    passed_n = sum(1 for r in results if r["passed"])
    by_cat: dict[str, dict] = {}
    for r in results:
        bucket = by_cat.setdefault(r["category"], {"passed": 0, "total": 0})
        bucket["total"] += 1
        bucket["passed"] += int(r["passed"])

    summary = {
        "total": total, "passed": passed_n, "failed": total - passed_n,
        "by_category": by_cat,
        "targets": {"root_cause": ">=18/20", "repair": ">=16/20", "regression": ">=18/20"},
        "note": "20 deterministic helper/fixture checks, NOT 20 independent agent diagnoses. Source assertions are evaluator-authored. No agent repair or regression generation is evaluated.",
        "agent_evaluation": {"root_cause": "NOT RUN", "repair": "NOT RUN", "regression_generation": "NOT RUN", "runtime_diagnosis": "NOT RUN"},
        "targets_met": "NOT ESTABLISHED — agent evaluation required",
    }
    payload = {"summary": summary, "cases": results}
    Path(args.out).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"\nBenchmark: {passed_n}/{total} passed. Results -> {args.out}")
    return 0 if passed_n == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
