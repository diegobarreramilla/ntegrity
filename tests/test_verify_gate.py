import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GATE = Path(__file__).parents[1] / "plugins/ntegrity/hooks/verify_gate.py"
sys.path.insert(0, str(GATE.parent))
import verify_gate


class GateTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.repo = self.root / "work" / "repo"
        self.repo.mkdir(parents=True)
        self.git("init", "-q")
        (self.repo / "a.py").write_text("x = 1\n")
        self.commit()

    def git(self, *args):
        config = ["-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "core.hooksPath=/dev/null"]
        return subprocess.run(["git", *config, *args], cwd=self.repo, check=True, capture_output=True).stdout

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "c")

    def send(self, name, cwd=None, **fields):
        event = {"hook_event_name": name, "session_id": "s", "cwd": str(cwd or self.repo), **fields}
        run = subprocess.run([sys.executable, str(GATE)], input=json.dumps(event), text=True, capture_output=True, check=False,
                             env={**os.environ, "XDG_CACHE_HOME": str(self.root / "cache")})
        self.assertEqual((run.returncode, run.stderr), (0, ""))
        return json.loads(run.stdout) if run.stdout else None

    def check(self, command="pytest -q", stdout="3 passed", **extra):
        self.send("PostToolUse", tool_name="Bash", tool_input={"command": command, **extra},
                  tool_response={"stdout": stdout, "stderr": ""})

    def edit(self, text="x = 2\n", name="a.py"):
        (self.repo / name).write_text(text)

    def test_blocks_unverified_change(self):
        self.send("UserPromptSubmit")
        self.edit()
        self.assertIn("a.py", self.send("Stop")["reason"])

    def test_blocks_only_once(self):
        self.send("UserPromptSubmit")
        self.edit()
        self.assertIsNone(self.send("Stop", stop_hook_active=True))

    def test_waits_for_background_work(self):
        self.send("UserPromptSubmit")
        self.edit()
        self.assertIsNone(self.send("Stop", background_tasks=[{"id": "1"}]))

    def test_passing_check_clears_it_and_a_commit_keeps_it_clear(self):
        self.send("UserPromptSubmit")
        self.edit()
        self.check()
        self.commit()
        self.assertIsNone(self.send("Stop"))

    def test_edit_after_check_blocks(self):
        self.send("UserPromptSubmit")
        self.edit()
        self.check()
        self.edit("x = 3\n")
        self.assertIsNotNone(self.send("Stop"))

    def test_failed_or_background_check_does_not_count(self):
        for fields in ({"stdout": "1 failed, 2 passed"}, {"run_in_background": True}):
            with self.subTest(fields):
                self.edit("x = 1\n")
                self.send("UserPromptSubmit")
                self.edit()
                self.check(**fields)
                self.assertIsNotNone(self.send("Stop"))

    def test_committed_and_untracked_changes_count(self):
        self.send("UserPromptSubmit")
        self.edit(name="new file.ts")
        self.commit()
        self.edit(name="[odd].go")
        reason = self.send("Stop")["reason"]
        self.assertIn("new file.ts", reason)
        self.assertIn("[odd].go", reason)

    def test_earlier_changes_and_docs_do_not_count(self):
        self.edit()
        self.send("UserPromptSubmit")
        self.edit(name="notes.md")
        self.assertIsNone(self.send("Stop"))

    def test_parent_folder_finds_its_repositories(self):
        self.send("UserPromptSubmit", cwd=self.root / "work")
        self.edit()
        self.assertIsNotNone(self.send("Stop", cwd=self.root / "work"))

    def test_repository_is_not_written(self):
        self.edit()
        self.edit(name="b.py")

        def state():
            return {p: p.stat().st_mtime_ns for p in (self.repo / ".git").rglob("*") if p.is_file()}

        before = state()
        self.send("UserPromptSubmit")
        self.edit("x = 9\n")
        self.send("Stop")
        self.assertEqual(state(), before)

    def test_session_end_removes_the_cache(self):
        self.send("UserPromptSubmit")
        self.send("SessionEnd")
        self.assertFalse((self.root / "cache/ntegrity/s").exists())

    def test_check_commands(self):
        for command in ("npm test", "cd app && CI=1 npm run lint", "npm run test:unit", "timeout 60 npx vitest run",
                        "go test ./... | tail", "npm --prefix web run build", "uv run pytest", "python3 -m unittest",
                        "S=/tmp; npx tsc --noEmit"):
            self.assertRegex(command, verify_gate.CHECK)
        for command in ("grep -r pytest .", "cat jest.config.js", "npm install", "echo go test", "git commit -m 'npm test'"):
            self.assertNotRegex(command, verify_gate.CHECK)


if __name__ == "__main__":
    unittest.main()
