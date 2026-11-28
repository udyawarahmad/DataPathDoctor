"""Tests for report_generator.py — stdlib unittest."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "data-path-doctor" / "scripts" / "report_generator.py"


def run_report(data: dict) -> str:
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(data, f)
        path = f.name
    r = subprocess.run([sys.executable, str(SCRIPT), path],
                       capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    return r.stdout


class TestReportGenerator(unittest.TestCase):
    def test_renders_all_sections(self):
        out = run_report({
            "project": "Demo", "issue": "Prices missing", "status": "ROOT CAUSE IDENTIFIED",
            "severity": "high", "confidence": "HIGH",
            "root_cause": "Key mismatch", "affected_files": ["a.js"],
            "evidence": ["API returned stock_price"],
            "verification": [{"name": "API test", "status": "PASSED", "detail": "ok"}],
            "files_modified": 1, "remaining_risks": ["prod unverified"],
        })
        for needle in ("DATA PATH DOCTOR REPORT", "Prices missing", "Key mismatch",
                       "PASSED", "stock_price", "prod unverified"):
            self.assertIn(needle, out)

    def test_missing_status_defaults_to_not_run(self):
        out = run_report({"issue": "x", "verification": [{"name": "Build"}]})
        self.assertIn("NOT RUN", out)

    def test_invalid_status_normalised(self):
        out = run_report({"issue": "x", "verification": [{"name": "Build", "status": "banana"}]})
        self.assertIn("NOT RUN", out)
        self.assertNotIn("banana", out)

    def test_secrets_redacted_from_report(self):
        out = run_report({
            "issue": "leak test",
            "evidence": ["api_key=sk-1234567890abcdef"],
            "root_cause": "token: ghp_1234567890abcdef",
        })
        self.assertNotIn("sk-1234567890abcdef", out)
        self.assertNotIn("ghp_1234567890abcdef", out)
        self.assertIn("[REDACTED]", out)

    def test_demo_mode(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "--demo"],
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0)
        self.assertIn("Example Stock Screener", r.stdout)
        self.assertIn("NOT AVAILABLE", r.stdout)  # browser test honestly unavailable


if __name__ == "__main__":
    unittest.main()
