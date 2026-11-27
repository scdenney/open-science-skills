#!/usr/bin/env python3
"""Fail on relative Markdown links in a SKILL.md that resolve nowhere from its skill directory."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
LINK = re.compile(r'(?<!\!)\[[^\]]*\]\(([^)\s]+)(?:\s+"[^"]*")?\)|<img[^>]+src="([^"]+)"')
FENCE = re.compile(r'^(```|~~~)')


def targets(text):
    fenced = False
    for line in text.splitlines():
        if FENCE.match(line.strip()):
            fenced = not fenced
            continue
        if fenced:
            continue
        # Inline code spans hold example syntax, not links.
        line = re.sub(r'`[^`]*`', '', line)
        for match in LINK.finditer(line):
            yield match.group(1) or match.group(2)


def main():
    dead = []
    skills = [p for tree in ('plugin/skills', 'codex', 'antigravity') for p in sorted((ROOT / tree).glob('*/SKILL.md'))]
    for skill in skills:
        for target in targets(skill.read_text(encoding='utf-8')):
            if re.match(r'^[a-z][a-z0-9+.-]*:', target) or target.startswith('#'):
                continue
            path = target.split('#', 1)[0].split('?', 1)[0]
            if not path or '<' in path or '$' in path:
                continue
            if not (skill.parent / path).exists():
                dead.append(f'{skill.relative_to(ROOT)}: {target}')
    if dead:
        print('dead relative links:', *dead, sep='\n  ', file=sys.stderr)
        return 1
    print(f'relative links ok: {len(skills)} SKILL.md files')
    return 0


if __name__ == '__main__':
    sys.exit(main())
