#!/usr/bin/env python3
"""Exercise the deliverable lint scripts on small manifests. No network, model, or build."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parents[1] / 'tools/deliverable/scripts'
DONE = {'clarity': True, 'claim_source': True, 'consistency': True}
GLOBAL = {'order': True, 'spec': True, 'repetition': True, 'release': True}


class DeliverableLint(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='oss-deliverable-test-')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve() / 'paper'
        self.root.mkdir()

    def write(self, manifest, files):
        for name, text in {'deliverable.yml': 'id: d\ntitle: T\n' + manifest, 'HANDOFF.md': '## 2026-01-01\n', **files}.items():
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            (self.root / name).write_text(text)

    def call(self, script, *args, code=0):
        r = subprocess.run([sys.executable, '-B', str(TOOLS / script), *args, '--root', str(self.root)],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout.strip()

    def prepare(self, *args):
        return Path(self.call('lint_prepare.py', *args))

    def adjudicate(self, run, sections):
        (run / 'finders/global.json').write_text(json.dumps({'coverage': GLOBAL, 'findings': []}))
        for name, findings in sections.items():
            (run / f'finders/section-{name}.json').write_text(json.dumps({'coverage': DONE, 'findings': findings}))
        self.call('lint_adjudicate.py', '--run', str(run))
        return json.loads((run / 'findings.json').read_text())

    def test_explicit_sections_need_no_line_numbers(self):
        self.write('kind: module\nsections_from: explicit\nsections:\n  - {id: w1, title: One, file: a.md}\n'
                   '  - {id: w2, title: Two, file: b.md}\n', {'a.md': '# One\nfirst text\n', 'b.md': '# Two\n'})
        text = (self.prepare('--skip-fast') / 'inputs/section-w1.md').read_text()
        self.assertIn('first text', text)
        self.assertIn('# Two', text)

    def test_every_listed_file_is_a_section_or_not_checked(self):
        self.write('kind: talk\nsections_from: latex\nsections_files: [main.tex, part.tex, gone.tex]\n',
                   {'main.tex': '\\begin{abstract}\nA\n\\end{abstract}\n\\section[Short]{Long}\nB\n', 'part.tex': '\\begin{frame}\nC\n'})
        out = self.adjudicate(self.prepare('--no-build'), {'s01': [], 's02': [], 's03': []})
        self.assertEqual([(c['title'], c['status']) for c in out['coverage']['sections']],
                         [('abstract', 'checked'), ('Long', 'checked'), ('part', 'checked'), ('gone', 'NOT CHECKED')])
        self.assertEqual(out['meta']['verdict'], {'may_ship': False, 'fast_gate': 'passed', 'coverage_complete': False,
                                                  'stale': False, 'open_p0': 0})

    def test_a_manifest_without_sections_starts_no_run(self):
        self.write('kind: module\nsections_from: explicit\n', {})
        self.call('lint_prepare.py', '--skip-fast', code=1)
        self.assertFalse((self.root / 'checks').exists())

    def test_quotes_anchor_where_they_start_or_not_at_all(self):
        self.write('kind: review\nsections_from: latex\nsections_files: [main.tex]\n',
                   {'main.tex': '\\section{Intro}\n}\nWe conclude that the treatment raised turnout by twelve\n'
                                'percentage points among first-time voters.\n'})
        quotes = {'wrapped': 'the treatment raised turnout by twelve percentage points among',
                  'invented': 'no sentence in this file says } anything like this at all'}
        out = self.adjudicate(self.prepare('--skip-fast'), {'s01': [
            {'severity': 'P1', 'dimension': 'clarity', 'rule': k, 'line': '3-4', 'quote': q} for k, q in quotes.items()]})
        self.assertEqual([(f['rule'], f['line']) for f in out['findings']], [('wrapped', 3)])

    def test_support_is_answerable_without_citations(self):
        self.write('kind: chapter\nknowledge_base: kb\nsections_files: [ch.md]\n', {'kb/smith2020-title.md': '# Smith\n',
                   'ch.md': '# Claim\nText [@smith2020, p. 3].\n# Data\nWrite to a@b.org.\n# Gap\n@jones2021 argues.\n'})
        run = self.prepare('--skip-fast')
        said = [(run / f'inputs/section-s0{i}.md').read_text() for i in (1, 2, 3)]
        self.assertIn('smith2020-title.md', said[0])
        self.assertIn('no citation keys in this section', said[1])
        self.assertNotIn('NOT CHECKED', said[0] + said[1])
        self.assertIn('no file named after jones2021', said[2])
        self.assertIn('support is NOT CHECKED', said[2])
        self.assertIn('gate did not check citations', said[0])

    def test_hash_covers_every_linted_file(self):
        files = {'specs/a.yaml': '1', 'report.md': '# R\n', 'n1.tex': '1', 'n2b.tex': '2'}
        self.write('kind: review\nsources_of_truth: [specs]\nsections_files: [report.md]\n'
                   'checks: {numbers: {source: [n1.tex, "n2*.tex"]}}\n', files)
        seen = {self.call('check_deliverable.py', 'hash')}
        for name in files:
            (self.root / name).write_text('changed')
            seen.add(self.call('check_deliverable.py', 'hash'))
        self.assertEqual(len(seen), 5)

    def test_ship_needs_a_lint_with_a_passing_gate(self):
        self.write('kind: paper\nsections_files: [p.md]\n', {'p.md': '# P\ntext\n'})
        for args, code in ((['--skip-fast'], 1), ([], 0)):
            self.adjudicate(self.prepare(*args), {'s01': []})
            self.assertEqual('without a passing fast gate' in self.call('check_deliverable.py', 'ship', code=code), bool(code))

    def test_exclusions_match_whole_folder_names(self):
        token = 'ghp_' + 'a' * 30
        self.write('kind: paper\n', {'checks/skip.md': token, 'robustness_checks/a.md': token, 'field_site.md': token})
        out = self.call('check_deliverable.py', code=1)
        self.assertNotIn('skip.md', out)
        self.assertIn('robustness_checks/a.md', out)
        self.assertIn('field_site.md', out)


if __name__ == '__main__':
    unittest.main()
