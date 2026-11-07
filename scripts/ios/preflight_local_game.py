#!/usr/bin/env python3
"""Read-only local MPQ/core checks. Never print decrypted key material."""
import argparse
import hashlib
import json
import re
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import font_keydata as fk
import native_install as ni
import importlib.util
spec = importlib.util.spec_from_file_location('input_pins', Path(__file__).with_name('prepare_local_game.py'))
pins = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pins)
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('input', type=Path)
p.add_argument('--report', type=Path)
a = p.parse_args()
failed = False
for name, digest in pins.CORE.items():
    ok = hashlib.sha256((a.input / name).read_bytes()).hexdigest() == digest
    print(f'{name}: core hash {"PASS" if ok else "FAIL"}')
    failed |= not ok
for archive, names in [('war3.mpq', ['font\\font.gid', 'font\\font.clh', 'font\\font.ccd']),
                       ('War3x.mpq', ['font\\font.exp', 'font\\font.ccd']),
                       ('War3Patch.mpq', ['Scripts\\common.j', 'Scripts\\Blizzard.j'])]:
    m = ni.Mpq(str(a.input / archive))
    try:
        for name in names:
            raw = m.read(name)
            if name.endswith(('.gid', '.exp', '.clh')):
                decoded = None if raw is None else fk.decode(raw)
                ok = decoded is not None and decoded.endswith(b'\0')
                if name.endswith(('.gid', '.exp')):
                    ok = ok and len(decoded) == 27
                print(f'{archive}/{name}: installed key/owner checksum {"PASS" if ok else "FAIL"}')
            else:
                ok = raw is not None and len(raw) > 0
                print(f'{archive}/{name}: present {"PASS" if ok else "FAIL"}')
            failed |= not ok
    finally:
        m.close()
m = ni.Mpq(str(a.input / 'War3Patch.mpq'))
try:
    common = m.read('Scripts\\common.j') or b''
finally:
    m.close()
natives = re.findall(rb'(?m)^\s*(?:constant\s+)?native\s+(\w+)', common)
game = (a.input / 'game.dll').read_bytes()
missing = sum(name + b'\0' not in game for name in natives)
print(f'patch native names: {len(natives)} declarations, {missing} absent from pinned game')
failed |= not natives or missing != 0
if a.report:
    report = {'verdict': 'FAIL' if failed else 'PARTIAL', 'core_key_structural_checks': not failed,
              'patch_native_declarations': len(natives), 'missing_native_names': missing,
              'launch_accepted': False, 'remaining_gate': 'Exact MPQ version and runtime compatibility not certified',
              'files': {str(f.relative_to(a.input)): hashlib.sha256(f.read_bytes()).hexdigest()
                        for f in sorted(a.input.rglob('*')) if f.is_file() and f.name != 'input-manifest.json'}}
    a.report.write_text(json.dumps(report, indent=2) + '\n')
print('PREFLIGHT: FAIL' if failed else 'PREFLIGHT: structural checks PASS; ownership/version certification still required')
sys.exit(1 if failed else 2)
