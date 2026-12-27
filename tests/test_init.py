import subprocess
import tempfile
import unittest
from pathlib import Path

INIT = Path(__file__).parents[1] / "plugins/ntegrity/skills/iniciar/init.sh"


class InitTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "new app"

    def run_init(self, target=None):
        return subprocess.run([str(INIT), str(target or self.root)], check=True, capture_output=True, text=True).stdout

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.root), *args], check=False, capture_output=True, text=True).stdout.strip()

    def test_new_project(self):
        self.run_init()
        for name in ("mise.toml", "AGENTS.md", "CLAUDE.md", ".gitignore", ".githooks/pre-commit",
                     ".github/workflows/check.yml", "docs/specs/README.md"):
            self.assertTrue((self.root / name).is_file(), name)
        self.assertEqual(self.git("config", "core.hooksPath"), ".githooks")

    def test_keeps_existing_files_and_can_run_twice(self):
        self.root.mkdir()
        (self.root / "AGENTS.md").write_text("mine")
        self.assertIn("exists   AGENTS.md", self.run_init())
        self.assertNotIn("created", self.run_init())
        self.assertEqual((self.root / "AGENTS.md").read_text(), "mine")

    def test_keeps_existing_hooks(self):
        self.root.mkdir()
        self.git("init", "-q")
        self.git("config", "core.hooksPath", ".husky")
        self.assertIn("already has its own", self.run_init())
        self.assertEqual(self.git("config", "core.hooksPath"), ".husky")

    def test_subfolder_does_not_change_the_parent_repository(self):
        self.root.mkdir()
        self.git("init", "-q")
        self.assertIn("inside another repository", self.run_init(self.root / "sub"))
        self.assertFalse((self.root / "sub/.git").exists())
        self.assertNotEqual(self.git("config", "--local", "core.hooksPath"), ".githooks")


if __name__ == "__main__":
    unittest.main()
