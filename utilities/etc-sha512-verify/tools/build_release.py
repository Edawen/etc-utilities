# Copyright © 2026 Edward Teach Computing. All rights reserved.
# SPDX-License-Identifier: GPL-3.0-only
# Licensed under GNU GPL version 3 only; see LICENSE.
# Modified 2026-12-10: reorganized from standalone v0.1.4.

"""Build allowlisted runtime, source, and documentation archives and their checksum manifests."""
from pathlib import Path
import hashlib
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from etc_sha512_verify.version import __version__

def main():
    """Package only known project files, then hash the completed archives."""
    dist = ROOT / 'dist'; dist.mkdir(exist_ok=True)
    common = [ROOT / n for n in ('etc-sha512-verify.pyw', 'LICENSE', 'README.md', 'CHANGELOG.md')]
    common += sorted((ROOT/'etc_sha512_verify').glob('*.py'))
    common += [ROOT/'docs/USER_GUIDE.md']
    source = list(dict.fromkeys(common + [ROOT/n for n in ('.gitignore','pyproject.toml','TODO.md')] + sorted((ROOT/'docs').glob('*.md')) + sorted((ROOT/'tests').glob('*.py')) + sorted((ROOT/'tools').glob('*.py'))))
    documentation = [ROOT / name for name in ('LICENSE', 'README.md', 'CHANGELOG.md', 'TODO.md')]
    documentation += sorted((ROOT / 'docs').glob('*.md'))
    archives = []
    for suffix, files in [('', common), ('-source', source), ('-docs', documentation)]:
        path = dist / f'ETC-SHA512-Verify-v{__version__}{suffix}.zip'
        with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
            for f in files:
                z.write(f, f.relative_to(ROOT))
        archives.append(path)
    for algorithm in ('sha256','sha512'):
        rows = [f'{hashlib.new(algorithm, p.read_bytes()).hexdigest()} *{p.name}\n' for p in archives]
        (dist / (algorithm.upper()+'SUMS.txt')).write_text(''.join(rows), encoding='ascii')

if __name__ == '__main__':
    main()
