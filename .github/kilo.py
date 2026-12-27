"""Validate the catalog generator against a strict two-file pin replacement."""
import os
import re
import subprocess
import sys
from pathlib import Path


def sync(root, mode, version):
    if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', version):
        raise ValueError('Expected a stable release')
    listing = root / 'mcps/mcp-telegram-agent/MCP.yaml'
    catalog = root / 'mcps/marketplace.yaml'
    files = {}
    for path in (listing, catalog):
        if path.resolve() != path.absolute() or not path.is_file():
            raise ValueError(f'Invalid path: {path}')
        files[path] = path.read_bytes()
    old, = re.findall(rb'"mcp-telegram-agent==([0-9]+\.[0-9]+\.[0-9]+)"', files[listing])
    if tuple(map(int, old.split(b'.'))) >= tuple(map(int, version.split('.'))):
        if mode != 'check':
            raise ValueError('Not an upgrade')
        return 'skip'
    before = b'"mcp-telegram-agent==' + old + b'"'
    after = b'"mcp-telegram-agent==' + version.encode() + b'"'
    if any(data.count(before) != 1 for data in files.values()):
        raise ValueError('Missing, duplicate or inconsistent pin')
    expected = {p: data.replace(before, after) for p, data in files.items()}
    if mode == 'check':
        return 'update'
    listing.write_bytes(expected[listing])
    if mode == 'generate':
        pnpm = ['corepack.cmd', 'pnpm'] if os.name == 'nt' else ['pnpm']
        subprocess.run([*pnpm, 'exec', 'tsx', 'generate-mcps-marketplace.ts'],
                       cwd=root / 'bin', check=True, timeout=120)
    else:
        catalog.write_bytes(expected[catalog])
    changed = subprocess.check_output(['git', '--no-pager', 'status', '--porcelain'], cwd=root, text=True)
    if set(changed.splitlines()) != {' M ' + p.relative_to(root).as_posix() for p in files}:
        raise ValueError('Unexpected marketplace changes')
    for path, data in expected.items():
        if path.read_bytes() != data:
            raise ValueError(f'Unexpected contents: {path}')
    return 'verified'


if __name__ == '__main__':
    print(sync(Path('kilo'), *sys.argv[1:]))
