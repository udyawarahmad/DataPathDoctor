"""Tests for env_check.py — stdlib unittest."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "data-path-doctor" / "scripts" / "env_check.py"
FIXTURES = ROOT / "tests" / "fixtures"


def run_env(target: Path, extra=()) -> dict:
    r = subprocess.run([sys.executable, str(SCRIPT), str(target), *extra],
                       capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


class TestEnvCheck(unittest.TestCase):
    def test_missing_env_fixture_detects_missing_url(self):
        result = run_env(FIXTURES / "missing-env", ("--env-file", "placeholder.env"))
        self.assertIn("STOCK_API_URL", result["missing"])
        statuses = {v["name"]: v["status"] for v in result["variables"]}
        self.assertIn("STOCK_API_KEY", result["unused_candidates"])
        self.assertIn(statuses["STOCK_API_URL"], ("MISSING", "EXAMPLE_ONLY"))

    def test_never_reveals_values(self):
        result = run_env(FIXTURES / "missing-env", ("--env-file", "placeholder.env"))
        blob = json.dumps(result)
        self.assertNotIn("placeholder-not-a-real-key", blob)

    def test_deployment_fixture_detects_both_vars(self):
        result = run_env(FIXTURES / "deployment-config")
        names = {v["name"] for v in result["variables"]}
        self.assertIn("DATABASE_URL", names)
        self.assertIn("NEXT_PUBLIC_API_URL", names)

    def test_has_example_flag(self):
        result = run_env(FIXTURES / "missing-env", ("--env-file", "placeholder.env"))
        self.assertTrue(result["has_example_file"])

    def test_fail_on_missing_exit_code(self):
        r = subprocess.run(
            [sys.executable, str(SCRIPT), str(FIXTURES / "missing-env"), "--fail-on-missing"],
            capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 1)


if __name__ == "__main__":
    unittest.main()
