"""Security regression tests — secrets must never leak through any script."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "data-path-doctor" / "scripts"
FIXTURES = ROOT / "tests" / "fixtures"

FAKE_SECRET = "FAKE-SECRET-VALUE-12345"


class TestSecurity(unittest.TestCase):
    def test_env_check_never_prints_secret_values(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            (td / ".env").write_text(f"MY_API_KEY={FAKE_SECRET}\nOTHER=hello\n")
            (td / "app.js").write_text("const k = process.env.MY_API_KEY;\n")
            r = subprocess.run([sys.executable, str(SCRIPTS / "env_check.py"), str(td)],
                               capture_output=True, text=True, timeout=30)
            self.assertEqual(r.returncode, 0)
            self.assertNotIn(FAKE_SECRET, r.stdout)
            self.assertNotIn(FAKE_SECRET, r.stderr)
            data = json.loads(r.stdout)
            statuses = {v["name"]: v["status"] for v in data["variables"]}
            self.assertEqual(statuses["MY_API_KEY"], "PRESENT")

    def test_report_generator_redacts_secrets(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            payload = {"issue": f"key is {FAKE_SECRET}", "evidence": [f"token={FAKE_SECRET}"]}
            (td / "d.json").write_text(json.dumps(payload))
            r = subprocess.run([sys.executable, str(SCRIPTS / "report_generator.py"), str(td / "d.json")],
                               capture_output=True, text=True, timeout=30)
            self.assertNotIn(FAKE_SECRET, r.stdout)

    def test_api_inspect_refuses_external_without_authorisation(self):
        r = subprocess.run([sys.executable, str(SCRIPTS / "api_inspect.py"),
                            "https://example.com/secret-endpoint"],
                           capture_output=True, text=True, timeout=30)
        data = json.loads(r.stdout)
        self.assertIn("error", data)

    def test_no_fixture_contains_real_looking_secrets(self):
        # Fixtures must use obvious placeholders only.
        banned = ("sk-", "ghp_", "AKIA", "xoxb-")
        for p in FIXTURES.rglob("*"):
            if p.is_file():
                text = p.read_text(encoding="utf-8", errors="replace")
                for token in banned:
                    # Allow the word "placeholder" context; flag only long tokens.
                    if token in text:
                        self.fail(f"Fixture {p} contains suspicious token {token!r}")

    def test_scripts_use_only_stdlib(self):
        import ast
        stdlib = set(getattr(sys, "stdlib_module_names", ()))
        if not stdlib:
            self.skipTest("stdlib module inventory requires Python 3.10+")
        stdlib.update(p.stem for p in SCRIPTS.glob("*.py"))
        for script in SCRIPTS.glob("*.py"):
            tree = ast.parse(script.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        top = alias.name.split(".")[0]
                        self.assertIn(top, stdlib, f"{script.name} imports non-stdlib {top}")
                elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                    top = node.module.split(".")[0]
                    self.assertIn(top, stdlib, f"{script.name} imports non-stdlib {top}")


if __name__ == "__main__":
    unittest.main()
