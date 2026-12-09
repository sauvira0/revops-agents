"""python3 -m unittest discover tests   (from the top of the repository)

Checks the pack hangs together: every skill points at files that exist, and every agent runs.
"""
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = sorted(p.parent.name for p in (ROOT / ".claude" / "skills").glob("*/SKILL.md"))
AGENTS = sorted(p.parent.name for p in ROOT.glob("*-agent/agent.py"))
TEXT = [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts
        and p.suffix in {".md", ".py", ".json", ".csv", ".yml"}]


def skill(name: str) -> str:
    return (ROOT / ".claude" / "skills" / name / "SKILL.md").read_text()


class SkillsTest(unittest.TestCase):
    def test_there_are_eight_roles(self):
        self.assertEqual(len(SKILLS), 8)

    def test_each_skill_is_named_for_its_folder_and_says_when_to_use_it(self):
        for name in SKILLS:
            text = skill(name)
            self.assertIn(f"\nname: {name}\n", text, name)
            self.assertRegex(text, r"\ndescription: Use when ", name)

    def test_every_command_in_a_skill_runs_a_file_that_exists(self):
        for name in SKILLS:
            paths = re.findall(r"python3 (\S+\.py)", skill(name))
            self.assertTrue(paths, name)
            for path in paths:
                self.assertTrue((ROOT / path).exists(), f"{name}: {path}")

    def test_every_template_a_skill_names_exists(self):
        for name in SKILLS:
            names = re.findall(r"templates/([\w-]+\.md)", skill(name))
            self.assertTrue(names, name)
            for t in names:
                self.assertTrue((ROOT / "templates" / t).exists(), f"{name}: {t}")

    def test_each_skill_has_a_prompt_and_stops_for_the_user(self):
        for name in SKILLS:
            self.assertTrue((ROOT / "prompts" / f"{name}.md").exists(), name)
            self.assertIn("## Stop", skill(name), name)

    def test_the_operator_file_names_every_skill(self):
        text = (ROOT / "CLAUDE.md").read_text()
        for name in SKILLS:
            self.assertIn(f"`{name}`", text)


class AgentsTest(unittest.TestCase):
    def test_every_agent_runs_and_leaves_the_decision_to_a_person(self):
        self.assertEqual(len(AGENTS), 7)
        for name in AGENTS:
            args = ["--no-model"] if name == "salescomp-agent" else []
            run = subprocess.run([sys.executable, "agent.py", *args], cwd=ROOT / name, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, f"{name}: {run.stderr}")
            last = [line for line in run.stdout.splitlines() if line.strip()][-1]
            self.assertTrue(last.startswith("A person still decides:"), f"{name}: {last}")

    def test_a_folder_with_a_missing_column_is_named_not_traced(self):
        import shutil
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copytree(ROOT / "company", Path(tmp) / "c")
            deals = Path(tmp) / "c" / "deals.csv"
            deals.write_text(deals.read_text().replace("amount", "value", 1))
            run = subprocess.run([sys.executable, "forecast-agent/agent.py", str(Path(tmp) / "c")], cwd=ROOT, capture_output=True, text=True)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn("deals.csv: missing column amount", run.stderr)
            self.assertNotIn("Traceback", run.stderr)


class NothingRealTest(unittest.TestCase):
    def test_no_employer_is_named_anywhere(self):
        names = ["del" + "phix", "dre" + "mio"]
        for path in TEXT:
            text = path.read_text(errors="ignore").lower()
            for word in names:
                self.assertNotIn(word, text, str(path.relative_to(ROOT)))


if __name__ == "__main__":
    unittest.main()
