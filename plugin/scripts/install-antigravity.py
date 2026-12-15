#!/usr/bin/env python3
"""Link skills for Google Antigravity without replacing existing user-managed paths.

Antigravity shares the open Agent Skills tree in codex/. A skill whose body must
differ has an override in antigravity/<name>/, which this installer links instead.
The default target, ~/.gemini/config/skills, takes precedence in Antigravity over
~/.agents/skills, so the overrides win even where the Codex links are installed.
Links to skills that this checkout no longer has are removed.
"""
import argparse
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
SHARED = ROOT / 'codex'
OVERLAY = ROOT / 'antigravity'


def source_for(name):
    override = OVERLAY / name
    return override if (override / 'SKILL.md').is_file() else SHARED / name


def prune(target, dry_run=False):
    """Remove links to skills that this checkout no longer has. Every other path stays."""
    for link in sorted(target.iterdir()) if target.is_dir() else []:
        if not link.is_symlink():
            continue
        source = target / os.readlink(link)
        if source.parent.resolve() in (SHARED, OVERLAY) and not (source / 'SKILL.md').is_file():
            print(f'{"WOULD REMOVE" if dry_run else "REMOVED"} {link.name}: the skill is retired')
            if not dry_run:
                link.unlink()


def install(names, target, dry_run=False):
    conflicts = 0
    for name in names:
        source = source_for(name)
        kind = 'override' if source.parent == OVERLAY else 'shared'
        destination = target / name
        if destination.is_symlink() and destination.resolve() == source.resolve():
            print(f'OK {name} ({kind}): already linked')
            continue
        if destination.exists() or destination.is_symlink():
            print(f'CONFLICT {name}: preserving {destination}', file=sys.stderr)
            conflicts += 1
            continue
        if dry_run:
            print(f'WOULD LINK {name} ({kind}): {destination} -> {source}')
            continue
        target.mkdir(parents=True, exist_ok=True)
        try:
            destination.symlink_to(source, target_is_directory=True)
        except FileExistsError:
            print(f'CONFLICT {name}: path appeared; preserving {destination}', file=sys.stderr)
            conflicts += 1
        else:
            print(f'LINKED {name} ({kind}): {destination} -> {source}')
    return 1 if conflicts else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument('--all', action='store_true')
    selection.add_argument('--overrides-only', action='store_true',
                           help='link only the Antigravity overrides (the shared skills already come from ~/.agents/skills)')
    selection.add_argument('--skill', nargs='+', metavar='NAME')
    parser.add_argument('--target', type=Path, default=Path.home() / '.gemini/config/skills')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    available = {p.parent.name for p in SHARED.glob('*/SKILL.md')}
    overrides = {p.parent.name for p in OVERLAY.glob('*/SKILL.md')}
    if args.all:
        names = sorted(available)
    elif args.overrides_only:
        names = sorted(overrides)
    else:
        names = list(dict.fromkeys(args.skill))
    unknown = set(names) - available
    if unknown:
        parser.error('unknown skills: ' + ', '.join(sorted(unknown)))
    try:
        target = args.target.expanduser().absolute()
        prune(target, args.dry_run)
        return install(names, target, args.dry_run)
    except OSError as exc:
        print(f'Installation failed: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
