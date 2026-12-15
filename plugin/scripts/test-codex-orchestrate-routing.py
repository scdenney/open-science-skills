#!/usr/bin/env python3
"""Guard the Codex orchestrate topology and opt-in Jev routing surface."""

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "codex" / "orchestrate" / "SKILL.md"
RUNTIME = "${JEV_VERIFIER_HOME:-$HOME/.local/share/oss-experiments/jev-verifier/current}"
ROUTE = ROOT / "experiments" / "jev-verifier" / "ROUTE.md"
HEADING = "## Optional Jev routing (--route) and verification (--verify)"


class CodexOrchestrateRoutingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = SKILL.read_text(encoding="utf-8")
        cls.section = cls.text.split(HEADING, 1)[1].split("\n## ", 1)[0]
        # Rules that apply only after opting in live in the shared runtime file.
        cls.route = ROUTE.read_text(encoding="utf-8").replace("*", "")

    def test_route_is_opt_in_and_jev_is_the_default_provider(self):
        self.assertIn("$orchestrate --route <task>", self.section)
        self.assertIn("--route jev <task>", self.section)
        self.assertIn("$orchestrate --route --verify <task>", self.section)
        self.assertIn("no Jev call", self.section.replace("*", ""))
        self.assertIn(f"{RUNTIME}/ROUTE.md", self.section)

    def test_verify_is_independent_and_composable(self):
        self.assertIn("$orchestrate --verify <task>", self.section)
        self.assertIn("independent and composable", self.section)
        self.assertIn(f"{RUNTIME}/ORCHESTRATE.md", self.section)
        self.assertIn("Apply only `proposed` items", self.route)

    def test_normal_workflow_selects_topology_without_forcing_worktrees(self):
        self.assertIn("## Choose the execution topology", self.text)
        for option in ("native `spawn_agent` workers", "one-shot CLI call", "Keep work in the lead"):
            with self.subTest(option=option):
                self.assertIn(option, self.text)
        self.assertIn("A different model alone does not require a worktree", self.text)

    def test_router_cannot_claim_unavailable_models_or_override_user_pins(self):
        self.assertIn("`--model` and `--effort` take precedence over a recommendation", self.section)
        self.assertIn("report that option as **blocked** and do the work without it", self.section)
        self.assertIn("Nothing about models is sent", self.route)
        self.assertIn("never launch an `unavailable` one under another executor's name", self.route)


if __name__ == "__main__":
    unittest.main()
