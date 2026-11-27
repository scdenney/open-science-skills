#!/usr/bin/env python3
"""Exercise the Antigravity driver's contract without sign-in, network access, or model spend."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
COPIES = sorted(p for tree in ('plugin/skills', 'codex', 'antigravity')
                for name in ('agy-peer.sh', 'gemini-member.sh')
                for p in (ROOT / tree).rglob(name))
WRAPPER = ROOT / 'antigravity/orchestrate/scripts/agy-peer.sh'
MOCK = '''#!/usr/bin/env python3
import json, os, pathlib, re, sys, time
args = sys.argv[1:]
if args == ['--version']:
    print('9.9.9-mock'); sys.exit(0)
if args == ['models']:
    print('Fetching available models...')
    print('gemini-4-carbon-high\\tGemini 4 Carbon (High)')
    print('gemini-4-neon-xhigh\\tGemini 4 Neon (XHigh)')
    sys.exit(0)
prompt = args[args.index('-p') + 1]
staged = re.search(r'Read the file (\\S+) completely', prompt).group(1)
record = {'args': args, 'cwd': os.getcwd(), 'staged': pathlib.Path(staged).read_text(),
          'stdin_is_tty_or_empty': sys.stdin.read() == ''}
pathlib.Path(os.environ['CALL_RECORD']).write_text(json.dumps(record))
mode = os.environ.get('MOCK_MODE', 'ok')
if mode == 'timeout':
    time.sleep(60)
if mode == 'exit':
    sys.exit(7)
envelope = {'conversation_id': 'c-1', 'status': 'SUCCESS', 'response': 'review complete\\n',
            'duration_seconds': 1.5, 'num_turns': 1, 'usage': {'total_tokens': 42}}
if mode == 'empty':
    envelope['response'] = ''
if mode == 'error':
    envelope.update(status='ERROR', response='', error='model unavailable')
if mode == 'planfile':
    envelope['response'] = 'I have created the implementation plan in [implementation_plan.md](file:///x/implementation_plan.md).'
if mode == 'garbage':
    print('not json'); sys.exit(0)
print(json.dumps(envelope))
'''


class Driver(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='oss-agy-test-')
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name)
        binary = self.work / 'agy'
        binary.write_text(MOCK)
        binary.chmod(0o755)
        self.brief = self.work / 'brief with spaces.md'
        self.brief.write_text('Keep literal `code` and $(text).\nSecond line.\n')
        self.record = self.work / 'call.json'
        self.env = dict(os.environ, PATH=f'{self.work}{os.pathsep}{os.environ["PATH"]}',
                        CALL_RECORD=str(self.record), TMPDIR=str(self.work))

    def invoke(self, *extra, mode=None, timeout=20):
        out = self.work / 'result with spaces.md'
        args = ['bash', str(WRAPPER), '--prompt-file', str(self.brief), '--out', str(out),
                '-C', str(self.work), *extra]
        env = dict(self.env)
        if mode:
            env['MOCK_MODE'] = mode
        return subprocess.run(args, env=env, capture_output=True, text=True, timeout=timeout), out

    def test_every_copy_is_the_tested_file(self):
        self.assertGreaterEqual(len(COPIES), 5)
        for copy in COPIES:
            self.assertEqual(copy.read_bytes(), WRAPPER.read_bytes(), copy)

    def test_success_is_read_only_pinned_and_recorded(self):
        result, out = self.invoke('--model', 'gemini-4-neon-xhigh', '--timeout', '30')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out.read_text(), 'review complete\n')
        call = json.loads(self.record.read_text())
        args = call['args']
        self.assertEqual(args[args.index('--model') + 1], 'gemini-4-neon-xhigh')
        self.assertEqual(args[args.index('--mode') + 1], 'plan')
        self.assertEqual(args[args.index('--print-timeout') + 1], '30s')
        self.assertEqual(args[args.index('--output-format') + 1], 'json')
        # Plan mode is a slash command; this flag would silently remove the read-only guard.
        self.assertNotIn('--disable-slash-commands', args)
        self.assertNotIn('--dangerously-skip-permissions', args)
        self.assertEqual(call['staged'], self.brief.read_text())
        self.assertTrue(call['stdin_is_tty_or_empty'])
        self.assertEqual(Path(call['cwd']).resolve(), self.work.resolve())
        meta = json.loads(Path(str(out) + '.meta.json').read_text())
        self.assertEqual(meta['requested_model'], 'gemini-4-neon-xhigh')
        self.assertEqual(meta['agy_version'], '9.9.9-mock')
        self.assertEqual(meta['usage'], {'total_tokens': 42})
        self.assertEqual(list(self.work.glob('agy-peer.*')), [], 'staging directory not removed')

    def test_existing_output_is_preserved_and_no_call_is_made(self):
        out = self.work / 'result with spaces.md'
        out.write_text('earlier run\n')
        result, _ = self.invoke()
        self.assertEqual(result.returncode, 2)
        self.assertEqual(out.read_text(), 'earlier run\n')
        self.assertFalse(self.record.exists())

    def test_unusable_runs_fail_closed_without_output(self):
        for mode, code in (('empty', 2), ('error', 2), ('planfile', 2), ('garbage', 2), ('exit', 7)):
            with self.subTest(mode=mode):
                result, out = self.invoke(mode=mode)
                self.assertEqual(result.returncode, code, result.stderr)
                self.assertFalse(out.exists())
                self.assertFalse(Path(str(out) + '.meta.json').exists())

    def test_timeout_returns_124(self):
        result, out = self.invoke('--timeout', '1', mode='timeout', timeout=60)
        self.assertEqual(result.returncode, 124, result.stderr)
        self.assertFalse(out.exists())

    def test_check_confirms_the_slug_without_a_model_turn(self):
        ok = subprocess.run(['bash', str(WRAPPER), '--check', '--model', 'gemini-4-carbon-high'],
                            env=self.env, capture_output=True, text=True)
        self.assertEqual(ok.returncode, 0, ok.stderr)
        bad = subprocess.run(['bash', str(WRAPPER), '--check', '--model', 'gemini-9-nope'],
                             env=self.env, capture_output=True, text=True)
        self.assertEqual(bad.returncode, 2)
        self.assertFalse(self.record.exists())

    def test_write_mode_and_bad_input_are_rejected(self):
        for extra in (['--mode', 'implement'], ['--model', 'bad slug;rm'], ['--timeout', '0']):
            with self.subTest(extra=extra):
                result, out = self.invoke(*extra)
                self.assertEqual(result.returncode, 2)
                self.assertFalse(self.record.exists())


if __name__ == '__main__':
    unittest.main()
