"""Structural validation: SKILL.md frontmatter, required files, links."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "data-path-doctor"

REQUIRED_REFERENCES = [
    "project-detection.md", "data-flow-tracing.md", "frontend-debugging.md",
    "backend-debugging.md", "api-debugging.md", "database-debugging.md",
    "environment-debugging.md", "deployment-debugging.md",
    "root-cause-analysis.md", "verification.md", "browser-testing.md",
    "financial-data.md", "performance.md", "security.md",
]
REQUIRED_SCRIPTS = ["project_detect.py", "env_check.py", "api_inspect.py",
                    "report_generator.py", "utilities.py"]


def parse_frontmatter(text: str) -> dict:
    assert text.startswith("---\n"), "SKILL.md must start with --- frontmatter"
    end = text.index("\n---\n", 4)
    block = text[4:end]
    data = {}
    for line in block.splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            data[k.strip()] = v.strip()
    return data


class TestSkillStructure(unittest.TestCase):
    def test_skill_md_exists_with_valid_frontmatter(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        fm = parse_frontmatter(text)
        self.assertEqual(fm["name"], "data-path-doctor")
        self.assertRegex(fm["name"], r"^[a-z0-9-]+$")
        self.assertIn("description", fm)
        self.assertGreater(len(fm["description"]), 50)

    def test_skill_mentions_modes_and_slash_command(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        for needle in ("Diagnose", "Suggest", "Fix", "/data-path-doctor"):
            self.assertIn(needle, text)

    def test_all_references_exist(self):
        for name in REQUIRED_REFERENCES:
            self.assertTrue((SKILL / "references" / name).exists(), f"missing {name}")

    def test_all_scripts_exist_and_nonempty(self):
        for name in REQUIRED_SCRIPTS:
            p = SKILL / "scripts" / name
            self.assertTrue(p.exists(), f"missing {name}")
            self.assertGreater(p.stat().st_size, 500, f"{name} looks like a placeholder")

    def test_template_exists(self):
        self.assertTrue((SKILL / "templates" / "diagnostic-report.md").exists())

    def test_skill_links_resolve(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        for m in re.finditer(r"`(references/[^`]+)`", text):
            self.assertTrue((SKILL / m.group(1)).exists(), f"broken link {m.group(1)}")

    def test_scripts_compile(self):
        import py_compile
        for name in REQUIRED_SCRIPTS:
            py_compile.compile(str(SKILL / "scripts" / name), doraise=True)

    def test_fixtures_cover_ten_scenarios(self):
        expected = ["missing-env", "schema-mismatch", "empty-database", "stale-data",
                    "incorrect-units", "deployment-config", "incorrect-api-url",
                    "incorrect-async-state", "currency-percentage-mismatch",
                    "regression-scenario"]
        for name in expected:
            self.assertTrue((ROOT / "tests" / "fixtures" / name).is_dir(), f"missing fixture {name}")


if __name__ == "__main__":
    unittest.main()
