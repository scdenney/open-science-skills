#!/usr/bin/env python3
"""Guard how both orchestrate skills choose where work runs."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
CLAUDE = ROOT / "plugin" / "skills" / "orchestrate" / "SKILL.md"
CODEX = ROOT / "codex" / "orchestrate" / "SKILL.md"


class ClaudeTopologyTests(unittest.TestCase):
    """The lead keeps the work by default, and a worktree is not the starting point."""

    @classmethod
    def setUpClass(cls):
        text = CLAUDE.read_text(encoding="utf-8").split("## Run the loop", 1)[1]
        cls.section = text.split("### Topology", 1)[1].split("\n## ", 1)[0]

    def test_every_supported_topology_is_named(self):
        for needle in ("stays with the lead", "Agent", "Workflow", "codex-peer.sh"):
            with self.subTest(needle=needle):
                self.assertIn(needle, self.section)

    def test_the_lead_is_the_default_and_a_worktree_is_not(self):
        plain = self.section.replace("*", "")
        self.assertIn("the work stays with you", plain)
        self.assertIn("a worktree is not the starting point", plain)
        self.assertIn("Isolation alone is not a reason to leave the session", plain)

    def test_the_stated_decision_dimensions_are_all_present(self):
        for dimension in ("Coupling", "Duration", "Parallelism", "Isolation",
                          "Persistence", "Harness support"):
            with self.subTest(dimension=dimension):
                self.assertIn(f"**{dimension}**", self.section)
        self.assertIn("does this session actually have the mechanism", self.section)


class CodexTopologyTests(unittest.TestCase):
    def test_workflow_selects_topology_without_forcing_worktrees(self):
        text = CODEX.read_text(encoding="utf-8")
        self.assertIn("## Choose the execution topology", text)
        for option in ("native `spawn_agent` workers", "one-shot CLI call", "Keep work in the lead"):
            with self.subTest(option=option):
                self.assertIn(option, text)
        self.assertIn("A different model alone does not require a worktree", text)


if __name__ == "__main__":
    unittest.main()
