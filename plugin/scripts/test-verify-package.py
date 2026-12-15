#!/usr/bin/env python3
"""Check the replication-package verifier on small throwaway packages."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / 'plugin/skills/replication-package/scripts/verify_package.py'
TWIN = ROOT / 'codex/replication-package/scripts/verify_package.py'
HEAD = '| # | Label / Caption (short) | Script | Output path |\n|---|---|---|---|\n'


class Verifier(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / 'package'
        self.write('requirements.txt', 'numpy==2.0\n')

    def write(self, path, text):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)

    def verify(self, *args):
        result = subprocess.run([sys.executable, str(SCRIPT), '--root', str(self.root), '--json', *args],
                                capture_output=True, text=True)
        self.assertIn(result.returncode, (0, 1), result.stderr)
        report = json.loads(result.stdout)
        return report, {f['check']: f for f in report['findings']}

    def test_twins_match(self):
        self.assertEqual(SCRIPT.read_bytes(), TWIN.read_bytes())

    def test_checks_not_made_are_not_passes(self):
        self.write('master.py', 'import random\nrandom.seed(1)\n')
        report, found = self.verify()
        self.assertEqual(report['verdict'], 'pass')
        self.assertEqual(report['not_checked'], ['data-manifest', 'clean-room-run'])
        self.assertEqual(found['clean-room-run']['status'], 'not_checked')

    def test_shipped_outputs_count_when_rewritten(self):
        self.write('outputs/tab01.tex', 'old')
        self.write('master.py', "open('outputs/tab01.tex', 'w').write('new')\n")
        self.write('docs/crosswalk.md', HEAD + '| 1 | From `paper/main.tex` | `master.py` | `outputs/tab01.tex` |\n')
        self.assertEqual(self.verify('--run')[1]['crosswalk']['status'], 'pass')

    def test_output_must_be_written_where_the_crosswalk_says(self):
        self.write('outputs/tab01.tex', 'never rewritten')
        self.write('master.py', "import os\nos.mkdir('tmp')\nopen('tmp/tab01.tex', 'w').write('x')\n")
        self.write('docs/crosswalk.md', HEAD + '| 1 | Main | `master.py` | `outputs/tab01.tex` |\n')
        self.assertEqual(self.verify('--run')[1]['crosswalk']['status'], 'fail')

    def test_items_made_by_hand_must_exist_but_need_no_script(self):
        row = '| 1 | Concept | — | `docs/concept.pdf` (hand-drawn; not generated) |\n'
        self.write('master.py', "open('log.txt', 'w').write('x')\n")
        self.write('docs/crosswalk.md', HEAD + row)
        self.assertEqual(self.verify('--run')[1]['crosswalk']['status'], 'fail')
        self.write('docs/concept.pdf', 'drawing')
        self.assertEqual(self.verify('--run')[1]['crosswalk']['status'], 'pass')

    def test_a_caption_does_not_make_an_item_hand_made(self):
        self.write('docs/fig01.pdf', 'never rewritten')
        self.write('master.py', "open('log.txt', 'w').write('x')\n")
        for caption in ('Conceptual framework', 'Respondents drawn in three waves'):
            self.write('docs/crosswalk.md', HEAD + f'| 1 | {caption} | `code/fig01.R` | `docs/fig01.pdf` |\n')
            self.assertEqual(self.verify('--run')[1]['crosswalk']['status'], 'fail')
        self.write('docs/crosswalk.md', HEAD + '| Figure 1 (conceptual) | Framework | — | `docs/fig01.pdf` |\n')
        self.assertEqual(self.verify('--run')[1]['crosswalk']['status'], 'pass')

    def test_build_analyze_layout(self):
        self.write('build/data/raw.csv', 'x')
        self.write('analyze/data/clean.csv', 'x')
        self.write('master.sh', 'mkdir -p analyze/figures && echo x > analyze/figures/fig01.pdf\n')
        self.write('analyze/docs/crosswalk.md', HEAD + '| 1 | Main | `x.R` | `analyze/figures/fig01.pdf` |\n')
        report, found = self.verify('--run')
        self.assertEqual(sorted(report['data_manifest']), ['analyze/data/clean.csv', 'build/data/raw.csv'])
        self.assertEqual(found['crosswalk']['status'], 'pass')

    def test_timeout_stops_child_processes(self):
        self.write('master.sh', 'sleep 30 &\nwait\n')
        start = time.monotonic()
        found = self.verify('--run', '--timeout', '1')[1]
        self.assertIn('timed out', found['clean-room-run']['detail'])
        self.assertLess(time.monotonic() - start, 15)


if __name__ == '__main__':
    unittest.main()
