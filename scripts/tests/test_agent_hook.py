"""Tests for scripts/agent_hook.py, run through the hook commands each tool ships with."""

import json
import os
import shutil
import subprocess
import tempfile
import tomllib
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def load(name: str) -> dict:
    return json.loads((REPO / name).read_text(encoding="utf-8"))["hooks"]


CLAUDE, CURSOR, GROK = load(".claude/settings.json"), load(".cursor/hooks.json"), load(".grok/hooks/governance.json")
GUARDS = {
    "claude": (CLAUDE["PreToolUse"][0]["hooks"][0]["command"], lambda c: {"tool_input": {"command": c}}),
    "cursor": (CURSOR["beforeShellExecution"][0]["command"], lambda c: {"command": c}),
    "grok": (GROK["PreToolUse"][0]["hooks"][0]["command"], lambda c: {"toolInput": {"command": c}}),
}


def run(command: str, payload: dict, cwd: Path = REPO) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_PROJECT_DIR", "GROK_WORKSPACE_ROOT")}
    return subprocess.run(["sh", "-c", command], input=json.dumps(payload), cwd=cwd, env=env, capture_output=True,
                          text=True)


class GuardTest(unittest.TestCase):
    def test_blocks_approvals_and_merges(self) -> None:
        for vendor, (hook, payload) in GUARDS.items():
            for command in ("gh pr merge 3 --squash", "make test && gh -R a/b pr review 3 --approve", "glab mr approve 3",
                            "gh pr review -a 3", "gh api -X PUT repos/a/b/pulls/3/merge", "ls\ngh pr merge 3",
                            "bash -c 'cd x; gh pr merge 3'", "echo $(gh pr merge 3)",
                            "GH_HOST=x /usr/bin/gh pr merge 3", "bash <<E\ngh pr merge 3\nE",
                            "echo it's; gh pr merge 3", "gh pr \\\n  merge 3", 'echo "$(gh pr merge 3)"',
                            "cat <<E | /bin/bash\ngh pr merge 3\nE", "cat <<E\nx\nE\ngh pr merge 3",
                            'gh pr review 3 --body "looks good" --approve'):
                with self.subTest(vendor=vendor, command=command):
                    done = run(hook, payload(command))
                    self.assertEqual(done.returncode, 2)
                    self.assertIn("00-no-self-approval", done.stderr)

    def test_lets_other_commands_through(self) -> None:
        for vendor, (hook, payload) in GUARDS.items():
            for command in ("gh pr view 3", "gh pr review 3 --comment -b ok", "git merge main", "ls",
                            'git commit -m "docs: why gh pr merge is blocked"', "grep -rn 'gh pr merge' .agents",
                            "git commit -F - <<'E'\ngh pr merge is blocked; don't use it\nE\n",
                            "cat > notes.md <<'E'\nbash -c 'gh pr merge 3'\nE", "cat > x.sh <<E\ngh pr merge 3\nE"):
                with self.subTest(vendor=vendor, command=command):
                    done = run(hook, payload(command))
                    self.assertEqual((done.returncode, done.stdout), (0, ""))

    def test_cursor_asks_before_a_push(self) -> None:
        hook, payload = GUARDS["cursor"]
        self.assertEqual(json.loads(run(hook, payload("git push origin x")).stdout)["permission"], "ask")

    def test_a_missing_script_does_not_block_every_command(self) -> None:
        with tempfile.TemporaryDirectory() as empty:
            for vendor, (hook, payload) in GUARDS.items():
                with self.subTest(vendor=vendor):
                    self.assertEqual(run(hook, payload("ls"), Path(empty)).returncode, 0)

    def test_grok_and_claude_share_permission_rules(self) -> None:
        grok = tomllib.loads((REPO / ".grok/config.toml").read_text(encoding="utf-8"))["permission"]
        claude = json.loads((REPO / ".claude/settings.json").read_text(encoding="utf-8"))["permissions"]
        self.assertEqual(grok, claude)


class StopCheckTest(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        for folder in ("docs", "scripts", ".agents/skills"):
            shutil.copytree(REPO / folder, self.root / folder)
        shutil.copy(REPO / ".agents/AGENTS.md", self.root / ".agents/AGENTS.md")
        for args in (("init", "-q"), ("add", "-A"),
                     ("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qm", "x")):
            subprocess.run(["git", *args], cwd=self.root, check=True)
        self.claude = CLAUDE["Stop"][0]["hooks"][0]["command"]
        self.cursor = CURSOR["stop"][0]["command"]

    def test_silent_when_docs_are_unchanged(self) -> None:
        for hook in (self.claude, self.cursor):
            done = run(hook, {}, self.root)
            self.assertEqual((done.returncode, done.stdout), (0, ""))

    def test_findings_reach_the_agent_once(self) -> None:
        (self.root / "docs/adrs/0001-x.md").write_text("# No front matter\n", encoding="utf-8")
        done = run(self.claude, {}, self.root)
        self.assertEqual(done.returncode, 2)
        self.assertIn("GOV-01", done.stderr)
        self.assertEqual(run(self.claude, {"stop_hook_active": True}, self.root).returncode, 0)
        done = run(self.cursor, {"status": "completed"}, self.root)
        self.assertIn("GOV-01", json.loads(done.stdout)["followup_message"])


if __name__ == "__main__":
    unittest.main()
