#!/usr/bin/env python3
"""Prepare a new local input directory without modifying the owner's installation.
Run with python3 -I. Never prints or copies key text into reports.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

CORE = {
    'war3.exe': '28173101fcbeb4cdcac0f83e0e724aa444209b479a2ac1c1784e0d4310889909',
    'game.dll': '6d21bd9a0f9fbc8446f455c9e89ac994fed68174426fe608fcb9baefd4dec53c',
    'Storm.dll': 'eecc42b05a91413dee10588a654c6cca05836e7513af6c7c568a56124bf97d0a',
    'msvcr80.dll': '02bdde38e4c6bd795a092d496b8d6060cdbe71e22ef4d7a204e3050c1be44fa9',
    'Mss32.dll': '1f9a83f42de0e7899a7f6772e5cbad6ed10c16cc5f15246c8d80b9f4fe25fc4a',
}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--core-zip', type=Path, required=True)
    p.add_argument('--crt-zip', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    if a.out.exists():
        p.error('output must be a new directory; existing data is never replaced')
    selected = {}
    for archive, names in [(a.core_zip, ['war3.exe', 'game.dll', 'Storm.dll']),
                           (a.crt_zip, ['msvcr80.dll'])]:
        with zipfile.ZipFile(archive) as z:
            for name in names:
                matches = [n for n in z.namelist() if Path(n).name.lower() == name.lower()]
                if len(matches) != 1:
                    p.error(f'expected one {name} in archive')
                selected[name] = z.read(matches[0])
    selected['Mss32.dll'] = (a.source / 'Mss32.dll').read_bytes()
    for name, data in selected.items():
        if hashlib.sha256(data).hexdigest() != CORE[name]:
            p.error(f'{name}: wrong input hash')
    a.out.mkdir(parents=True)
    # Only runtime data and modules. Do not copy launchers, converters or readmes/keys.
    paths = [f for f in a.source.iterdir() if f.is_file() and f.suffix.lower() == '.mpq']
    paths += [a.source / 'ijl15.dll']
    for f in paths:
        shutil.copy2(f, a.out / f.name)
    for folder in ['redist', 'Maps']:
        shutil.copytree(a.source / folder, a.out / folder)
    for name, data in selected.items():
        (a.out / name).write_bytes(data)
    report = {'core_sha256': CORE, 'data_version': 'UNRESOLVED: core hashes verified; MPQ patch/key compatibility still requires validation',
              'files': {str(f.relative_to(a.out)): hashlib.sha256(f.read_bytes()).hexdigest()
                        for f in sorted(a.out.rglob('*')) if f.is_file()}}
    (a.out / 'input-manifest.json').write_text(json.dumps(report, indent=2) + '\n')
    print(f'Prepared {len(report["files"])} local files; core hashes verified; MPQs not version-certified.')

if __name__ == '__main__':
    main()
