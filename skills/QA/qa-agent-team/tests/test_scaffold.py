import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import scaffold  # noqa: E402


class ScaffoldTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = os.path.join(self.tmp.name, "my-repo")
        os.makedirs(self.repo)

    def tearDown(self):
        self.tmp.cleanup()

    def read(self, *parts):
        with open(os.path.join(self.repo, *parts), encoding="utf-8") as f:
            return f.read()

    def test_install_writes_the_kit_and_fills_the_placeholders(self):
        scaffold.install(self.repo, one_line="Runs the app tests.", test_command="pytest -q")
        agents = self.read("AGENTS.md")
        self.assertIn("# my-repo:", agents)
        self.assertIn("pytest -q", agents)
        self.assertNotIn("{{", agents)
        self.assertLessEqual(len(agents.splitlines()), 100)
        self.assertIn("AGENTS.md", self.read("CLAUDE.md"))
        for role in ("chief-of-staff", "author", "verifier", "reviewer", "gate-triage", "farm-doctor", "gardener"):
            self.assertTrue(os.path.exists(os.path.join(self.repo, "agents", role + ".md")), role)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "agents", "patent")))
        rules = json.loads(self.read("agents", "dispatch.json"))
        self.assertEqual(rules["max_review_rounds"], 3)
        self.assertEqual([t["tier"] for t in rules["risk_tiers"]], ["high", "low", "medium"])
        rows, ok = scaffold.check(self.repo)
        self.assertTrue(ok, rows)

    def test_install_never_overwrites(self):
        with open(os.path.join(self.repo, "AGENTS.md"), "w") as f:
            f.write("mine\n")
        log = scaffold.install(self.repo)
        self.assertEqual(self.read("AGENTS.md"), "mine\n")
        self.assertIn(("kept", os.path.join(self.repo, "AGENTS.md")), log)
        second = scaffold.install(self.repo)
        self.assertEqual(sum(action == "new" for action, _ in second), 0)

    def test_existing_claude_md_without_pointer_is_flagged_not_changed(self):
        with open(os.path.join(self.repo, "CLAUDE.md"), "w") as f:
            f.write("old rules\n")
        log = scaffold.install(self.repo)
        self.assertEqual(self.read("CLAUDE.md"), "old rules\n")
        self.assertTrue(any("points to AGENTS.md" in action for action, _ in log))

    def test_dry_run_writes_nothing(self):
        log = scaffold.install(self.repo, dry_run=True)
        self.assertTrue(log)
        self.assertEqual(os.listdir(self.repo), [])

    def test_custom_dirs_and_patent_roles(self):
        scaffold.install(self.repo, skills_dir=".devin/skills", agents_dir="docs/agents", with_patent=True)
        self.assertTrue(os.path.exists(os.path.join(self.repo, ".devin/skills/verify/SKILL.md")))
        self.assertTrue(os.path.exists(os.path.join(self.repo, "docs/agents/patent/examiner.md")))
        rows, ok = scaffold.check(self.repo, skills_dir=".devin/skills", agents_dir="docs/agents")
        self.assertTrue(ok, rows)

    def test_check_reports_what_is_missing(self):
        rows, ok = scaffold.check(self.repo)
        self.assertFalse(ok)
        self.assertIn(("AGENTS.md", False), rows)

    def test_brain_skeleton(self):
        brain = os.path.join(self.tmp.name, "brain")
        scaffold.brain(brain)
        self.assertTrue(os.path.exists(os.path.join(brain, "index.md")))
        self.assertTrue(os.path.exists(os.path.join(brain, "journal", "TEMPLATE.md")))
        self.assertFalse(os.path.exists(os.path.join(brain, "patents")))
        scaffold.brain(brain, with_patent=True)
        self.assertTrue(os.path.exists(os.path.join(brain, "agents", "patent", "searcher.md")))
        scaffold.install(self.repo)
        rows, ok = scaffold.check(self.repo, brain)
        self.assertTrue(ok, rows)

    def test_cli(self):
        self.assertEqual(scaffold.main(["install", "--repo", self.repo]), 0)
        self.assertEqual(scaffold.main(["check", "--repo", self.repo]), 0)
        self.assertEqual(scaffold.main(["check", "--repo", self.tmp.name]), 1)


if __name__ == "__main__":
    unittest.main()
