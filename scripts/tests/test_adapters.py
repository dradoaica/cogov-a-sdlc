"""Tests for the vendor adapters as shipped. Framework repository only: adopters may change these files."""

import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ADR_PATH = "docs/adrs/0001-use-a-datastore.md"


class PersonaTest(unittest.TestCase):
    def test_every_persona_has_subagent_settings(self) -> None:
        for path in (REPO / ".agents/agents").glob("*.md"):
            text = path.read_text(encoding="utf-8")
            if path.stem in ("README", "orchestrator"):  # not subagents
                self.assertFalse(text.startswith("---"), path.name)
                continue
            self.assertTrue(text.startswith("---\n"), path.name)
            front = dict(line.split(": ", 1) for line in text.split("---\n")[1].splitlines())  # has camelCase keys
            self.assertEqual(front["name"], path.stem)
            self.assertLessEqual({"description", "model", "effort"}, set(front), path.name)
            expected_model = {"most-capable": "opus", "standard": "sonnet"}[front["model-class"]]
            self.assertEqual(front["model"], expected_model, path.name)
            if path.stem == "independent-reviewer":
                self.assertEqual(front["tools"], "Read, Grep, Glob")


class RulesTest(unittest.TestCase):
    def test_every_rule_has_a_trigger_in_the_contract(self) -> None:
        contract = (REPO / ".agents/AGENTS.md").read_text(encoding="utf-8")
        for path in (REPO / ".agents/rules").glob("[0-9]*.md"):
            self.assertRegex(contract, rf"(?m)^\| .+ \| `\.agents/rules/{re.escape(path.name)}` \|$")


class AdapterLinkTest(unittest.TestCase):
    def test_local_links_in_agent_adapters_resolve(self) -> None:
        docs = (
            REPO / ".agents/protocols/vendor-adapters.md",
            REPO / ".github/copilot-instructions.md",
        )
        for doc in docs:
            with self.subTest(path=doc.relative_to(REPO)):
                text = doc.read_text(encoding="utf-8")
                links = re.findall(r"\[[^\]]+\]\(([^)]+)\)", text)
                local_links = [
                    link for link in links
                    if not link.startswith(("https://", "http://", "mailto:"))
                ]
                self.assertTrue(local_links, f"no local links in {doc.relative_to(REPO)}")
                for link in local_links:
                    target = link.split("#", 1)[0]
                    self.assertTrue((doc.parent / target).is_file(), f"{doc.relative_to(REPO)}: {link}")


class HookTest(unittest.TestCase):
    """Run the shipped hook commands with a sample payload, from a clean workspace, on a separate worktree."""

    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.workspace, self.worktree = (Path(temp.name).resolve() / name for name in ("main", "worktree"))
        for root in (self.workspace, self.worktree):
            for folder in ("docs", "scripts", ".agents/skills"):
                shutil.copytree(REPO / folder, root / folder)
        (self.worktree / ADR_PATH).write_text("# No front matter\n", encoding="utf-8")

    def run_hook(self, command: str, payload: dict, folder: str = ".") -> str:
        done = subprocess.run(command, shell=True, cwd=self.workspace / folder, input=json.dumps(payload),
                              capture_output=True, text=True, check=True)
        return done.stdout.strip()

    def test_kiro_hook(self) -> None:
        hook = json.loads((REPO / ".kiro/hooks/govern-check.json").read_text(encoding="utf-8"))
        command = hook["hooks"][0]["action"]["command"]
        bad = self.run_hook(command, {"tool_input": {"path": str(self.worktree / ADR_PATH)}})
        self.assertIn("GOV-01", json.loads(bad)["hookSpecificOutput"]["additionalContext"])
        for path in ("docs/README.md", str(self.worktree / "README.md")):
            self.assertEqual(self.run_hook(command, {"tool_input": {"path": path}}), "")

    def test_antigravity_hook(self) -> None:
        hook = json.loads((REPO / ".agents/hooks.json").read_text(encoding="utf-8"))
        command = hook["govern-check-on-docs-write"]["PostToolUse"][0]["hooks"][0]["command"]
        payload = {"cwd": str(self.workspace), "result": "original result",
                   "toolCall": {"args": {"Path": str(self.worktree / ADR_PATH)}}}
        output = json.loads(self.run_hook(command, payload, ".agents"))["overwriteResult"]
        self.assertTrue(output.startswith("original result"))
        self.assertIn("GOV-01", output)
        self.assertEqual(self.run_hook(command, payload | {"error": "Target not found"}, ".agents"), "{}")
        clean = payload | {"toolCall": {"args": {"Path": "docs/README.md"}}}
        self.assertEqual(self.run_hook(command, clean, ".agents"), "{}")


if __name__ == "__main__":
    unittest.main()
