"""Tests for project_detect.py — stdlib unittest, no external deps."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "data-path-doctor" / "scripts" / "project_detect.py"
FIXTURES = ROOT / "tests" / "fixtures"


def run_detect(target: Path) -> dict:
    r = subprocess.run([sys.executable, str(SCRIPT), str(target)],
                       capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


class TestProjectDetect(unittest.TestCase):
    def test_detects_react_and_express_fixture(self):
        result = run_detect(FIXTURES / "schema-mismatch")
        names = {(f["category"], f["name"]) for f in result["findings"]}
        self.assertIn(("frontend", "React"), names)
        self.assertIn(("backend", "Express"), names)
        self.assertEqual(result["boundary"], "full-stack")

    def test_detects_flask_fixture(self):
        result = run_detect(FIXTURES / "empty-database")
        names = {(f["category"], f["name"]) for f in result["findings"]}
        self.assertIn(("backend", "Flask"), names)

    def test_detects_nextjs_fixture(self):
        result = run_detect(FIXTURES / "deployment-config")
        names = {(f["category"], f["name"]) for f in result["findings"]}
        self.assertIn(("frontend", "Next.js"), names)
        self.assertIn(("deployment", "Vercel"), names)

    def test_finding_levels_are_confirmed_or_inferred(self):
        result = run_detect(FIXTURES / "schema-mismatch")
        for f in result["findings"]:
            self.assertIn(f["level"], ("CONFIRMED", "INFERRED"))
            self.assertTrue(f["evidence"])

    def test_detects_api_routes(self):
        result = run_detect(FIXTURES / "schema-mismatch")
        routes = [r["route"] for r in result["api_routes"]]
        self.assertIn("/api/stocks", routes)

    def test_detects_env_files(self):
        result = run_detect(FIXTURES / "missing-env")
        self.assertIn(".env.example", result["env_files"])

    def test_empty_dir_is_safe(self):
        with tempfile.TemporaryDirectory() as td:
            result = run_detect(Path(td))
            self.assertEqual(result["findings"], [])
            self.assertEqual(result["boundary"], "unknown")

    def test_missing_path_errors(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "/nonexistent-xyz"],
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
