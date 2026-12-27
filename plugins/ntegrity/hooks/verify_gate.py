#!/usr/bin/env python3
"""Ask once for evidence when a turn changed code and no check ran afterwards.

Compares Git trees rather than watching the edit tools, so changes made from the
shell count too. Snapshots go to a private cache: the repository's index, objects
and files are never written. Any internal error lets the turn end normally.
"""
import fcntl
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

CACHE = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "ntegrity"
MAX_AGE = 7 * 24 * 3600
CODE = {
    ".c", ".cc", ".cpp", ".cs", ".css", ".dart", ".go", ".h", ".hpp", ".html",
    ".java", ".js", ".jsx", ".kt", ".mjs", ".cjs", ".php", ".py", ".rb", ".rs",
    ".scss", ".sh", ".sql", ".svelte", ".swift", ".ts", ".tsx", ".vue",
}

# A check only counts at the start of a command, so `grep pytest` does not.
CHECK = re.compile(
    r"""(?:^|[;&|(\n])\s*
    (?:\w+=(?:"[^"]*"|'[^']*'|\S*)\s+)*
    (?:(?:timeout\s+\S+|time|uv\s+run|poetry\s+run|npx|bunx|pnpm\s+exec|pnpm\s+dlx)\s+)*
    (?:
      (?:npm|pnpm|yarn|bun)\s+(?:-\S+\s+(?:[\w./@-]+\s+)?)*(?:run\s+)?(?:test|t|lint|check|typecheck|type-check|build|e2e)\b
      |(?:vitest|jest|playwright\s+test|tsc|eslint|biome|pytest|mypy|pyright|shellcheck)\b
      |ruff\s+check\b
      |python3?\s+(?:-\w\s+)*-m\s+(?:pytest|unittest)\b
      |node\s+--test\b
      |go\s+(?:test|vet|build)\b
      |cargo\s+(?:test|check|clippy|build)\b
      |(?:flutter|dart)\s+(?:test|analyze)\b
      |(?:\./)?gradlew?\s+\S*(?:test|check|build)
      |(?:make|just|mise\s+run)\s+\S*(?:test|check|lint|build)
    )""",
    re.VERBOSE | re.IGNORECASE,
)
# Pipes hide the exit code, so read the output for failures as well.
FAILED = re.compile(r"^\s*(?:--- )?FAIL|^not ok\b|\b[1-9]\d* (?:failed|failing|errors?)\b", re.MULTILINE)


def git(repo, *args, env=None, data=None):
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        input=data, capture_output=True, check=True, timeout=10,
        env={**os.environ, "GIT_OPTIONAL_LOCKS": "0", **(env or {})},
    ).stdout


def find_repos(cwd):
    """The repository of cwd or, from a plain folder, the ones directly inside."""
    try:
        return [git(cwd, "rev-parse", "--show-toplevel").decode().rstrip("\n")]
    except subprocess.CalledProcessError:
        return sorted(str(p.parent) for p in Path(cwd).glob("*/.git"))[:8]


def is_code(name):
    return os.path.splitext(name)[1].lower() in CODE


class Session:
    def __init__(self, session_id):
        self.dir = CACHE / re.sub(r"[^\w-]", "_", session_id)
        self.dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.objects = self.dir / "objects"
        self.objects.mkdir(exist_ok=True)
        self.lock = open(self.dir / "lock", "w")  # noqa: SIM115 - held until exit
        fcntl.flock(self.lock, fcntl.LOCK_EX)
        self.file = self.dir / "state.json"
        self.state = json.loads(self.file.read_text()) if self.file.exists() else {}

    def save(self):
        self.file.write_text(json.dumps(self.state))

    def env(self, repo):
        real = git(repo, "rev-parse", "--path-format=absolute", "--git-path", "objects")
        return {
            "GIT_OBJECT_DIRECTORY": str(self.objects),
            "GIT_ALTERNATE_OBJECT_DIRECTORIES": real.decode().rstrip("\n"),
            "GIT_LITERAL_PATHSPECS": "1",
        }

    def snapshot(self, repo):
        """Return the tree of the working copy, or None if Git cannot build one."""
        try:
            path = git(repo, "rev-parse", "--path-format=absolute", "--git-path", "index")
            index = self.dir / "index"
            index.unlink(missing_ok=True)
            source = Path(path.decode().rstrip("\n"))
            if source.exists():
                shutil.copy2(source, index)
            env = {**self.env(repo), "GIT_INDEX_FILE": str(index)}
            listed = git(repo, "ls-files", "-z", "-m", "-o", "-d", "--exclude-standard", env=env)
            names = {n for n in listed.split(b"\0") if n and is_code(os.fsdecode(n))}
            if names:
                git(repo, "add", "-A", "--pathspec-from-file=-", "--pathspec-file-nul",
                    env=env, data=b"\0".join(sorted(names)))
            return git(repo, "write-tree", env=env).decode().strip()
        except (subprocess.SubprocessError, OSError):
            return None

    def changed(self, repo, old, new):
        if old == new:
            return []
        out = git(repo, "diff", "--name-only", "--no-renames", "-z", old, new, env=self.env(repo))
        return [n for n in map(os.fsdecode, out.split(b"\0")) if n and is_code(n)]


def on_prompt(event):
    for old in CACHE.glob("*"):
        if time.time() - old.stat().st_mtime > MAX_AGE:
            shutil.rmtree(old, ignore_errors=True)
    session = Session(event["session_id"])
    session.state = {repo: {"base": session.snapshot(repo)} for repo in find_repos(event["cwd"])}
    session.save()


def on_bash(event):
    tool = event.get("tool_input") or {}
    if tool.get("run_in_background") or not CHECK.search(tool.get("command") or ""):
        return
    response = event.get("tool_response")
    if isinstance(response, dict):
        response = f"{response.get('stdout', '')}\n{response.get('stderr', '')}"
    if FAILED.search(str(response)):
        return
    session = Session(event["session_id"])
    for repo, seen in session.state.items():
        seen["verified"] = session.snapshot(repo)
    session.save()


def on_stop(event):
    if event.get("stop_hook_active") or event.get("background_tasks"):
        return
    session = Session(event["session_id"])
    pending = []
    for repo, seen in session.state.items():
        now = session.snapshot(repo)
        if not now or not seen.get("base"):
            continue
        files = session.changed(repo, seen["base"], now)
        if files and seen.get("verified"):
            files = session.changed(repo, seen["verified"], now)
        pending += files
    if not pending:
        return
    names = ", ".join(pending[:5]) + (f" and {len(pending) - 5} more" if len(pending) > 5 else "")
    print(json.dumps({
        "decision": "block",
        "reason": (
            f"Code changed in this turn and no passing check was seen after it: {names}. "
            "Run the tests, types or lint that cover the change and fix what they show. "
            "If you did not make the change, no check applies, or you already verified it "
            "another way, say so to the user in one line and finish."
        ),
    }))


def main():
    event = json.load(sys.stdin)
    name = event.get("hook_event_name")
    if name == "SessionEnd":
        shutil.rmtree(CACHE / re.sub(r"[^\w-]", "_", event["session_id"]), ignore_errors=True)
        return
    handler = {"UserPromptSubmit": on_prompt, "PostToolUse": on_bash, "Stop": on_stop}.get(name)
    if handler:
        handler(event)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # noqa: BLE001 - a broken gate must never trap a session.
        print(f"ntegrity gate skipped: {type(error).__name__}", file=sys.stderr)
