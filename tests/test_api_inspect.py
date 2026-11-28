"""Tests for api_inspect.py — stdlib unittest (no live server needed)."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "data-path-doctor" / "scripts" / "api_inspect.py"
FIXTURES = ROOT / "tests" / "fixtures"


def run_api(*args) -> tuple[int, dict]:
    r = subprocess.run([sys.executable, str(SCRIPT), *args],
                       capture_output=True, text=True, timeout=30)
    try:
        return r.returncode, json.loads(r.stdout)
    except json.JSONDecodeError:
        return r.returncode, {"raw": r.stdout, "stderr": r.stderr}


class TestApiInspect(unittest.TestCase):
    def test_contract_mismatch_detected(self):
        code, result = run_api("--compare",
                               str(FIXTURES / "schema-mismatch" / "expected.json"),
                               str(FIXTURES / "schema-mismatch" / "actual.json"))
        self.assertEqual(code, 0)
        self.assertFalse(result["contract_match"])
        self.assertIn("price", result["missing_in_actual"])
        self.assertIn("stock_price", result["extra_in_actual"])

    def test_contract_match_when_identical(self):
        code, result = run_api("--compare-json", '{"a":1,"b":2}', '{"b":3,"a":4}')
        self.assertEqual(code, 0)
        self.assertTrue(result["contract_match"])

    def test_refuses_external_url_without_flag(self):
        code, result = run_api("https://example.com/api/stocks")
        self.assertEqual(code, 0)
        self.assertIn("error", result)
        self.assertIn("allow-external", result["error"])

    def test_localhost_connection_refused_is_reported_not_crash(self):
        code, result = run_api("http://localhost:59999/api/stocks", "--timeout", "2")
        self.assertEqual(code, 0)
        self.assertIn("error", result)
        self.assertIsNone(result.get("status"))

    def test_rejects_non_http_url(self):
        code, result = run_api("ftp://localhost/file")
        self.assertIn("error", result)

    def test_no_args_shows_help_and_errors(self):
        r = subprocess.run([sys.executable, str(SCRIPT)],
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
