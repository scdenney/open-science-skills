#!/usr/bin/env python3
"""Check repeatable, non-overwriting Antigravity skill installation and override precedence."""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / 'plugin/scripts/install-antigravity.py'
SHARED = {p.parent.name for p in (ROOT / 'codex').glob('*/SKILL.md')}
OVERRIDES = {p.parent.name for p in (ROOT / 'antigravity').glob('*/SKILL.md')}


class Installer(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.target = Path(self.temp.name) / 'skills'

    def run_install(self, *args):
        return subprocess.run(['python3', str(SCRIPT), '--target', str(self.target), *args],
                              capture_output=True, text=True)

    def test_overrides_are_a_subset_of_the_shared_tree(self):
        self.assertTrue(OVERRIDES, 'no Antigravity overrides found')
        self.assertLessEqual(OVERRIDES, SHARED)

    def test_override_wins_and_shared_skill_links_to_the_shared_tree(self):
        args = ['--skill', 'orchestrate', 'citation-check']
        self.assertEqual(self.run_install(*args, '--dry-run').returncode, 0)
        self.assertFalse(self.target.exists())
        for _ in range(2):
            result = self.run_install(*args)
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.target / 'orchestrate').resolve(), ROOT / 'antigravity/orchestrate')
        self.assertEqual((self.target / 'citation-check').resolve(), ROOT / 'codex/citation-check')

    def test_all_matches_shared_catalog_and_overrides_only_matches_overlay(self):
        result = self.run_install('--all')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual({p.name for p in self.target.iterdir()}, SHARED)
        for name in OVERRIDES:
            self.assertEqual((self.target / name).resolve(), ROOT / 'antigravity' / name)
        other = Path(self.temp.name) / 'overrides'
        result = subprocess.run(['python3', str(SCRIPT), '--target', str(other), '--overrides-only'],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual({p.name for p in other.iterdir()}, OVERRIDES)

    def test_conflicts_preserved(self):
        self.target.mkdir()
        (self.target / 'orchestrate').mkdir()
        marker = self.target / 'orchestrate/custom.md'
        marker.write_text('custom work')
        result = self.run_install('--skill', 'orchestrate', 'advisor')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(marker.read_text(), 'custom work')
        self.assertTrue((self.target / 'advisor/SKILL.md').is_file())

    def test_links_to_retired_skills_are_removed(self):
        self.target.mkdir()
        (self.target / 'retired-skill').symlink_to(ROOT / 'codex/retired-skill')
        (self.target / 'citation-check').symlink_to(ROOT / 'antigravity/citation-check')     # an override that is gone
        (self.target / 'elsewhere').symlink_to(self.target.parent / 'retired-skill')
        result = self.run_install('--skill', 'citation-check')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual({p.name for p in self.target.iterdir()}, {'citation-check', 'elsewhere'})
        self.assertEqual((self.target / 'citation-check').resolve(), ROOT / 'codex/citation-check')

    def test_invalid_selection_is_rejected_before_writing(self):
        result = self.run_install('--skill', 'orchestrate', '../escape')
        self.assertEqual(result.returncode, 2)
        self.assertFalse(self.target.exists())


if __name__ == '__main__':
    unittest.main()
