#!/usr/bin/env python3
"""Bundle hashes only, tying the native App to its local lift inputs."""
import argparse
import hashlib
import json
import importlib.util
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('input', type=Path)
p.add_argument('output', type=Path)
p.add_argument('--certificate', type=Path)
p.add_argument('--guest-locale', choices=['en-US','zh-CN'], default='en-US')
p.add_argument('--generated', type=Path, required=True)
a = p.parse_args()
manifest = json.loads((a.input / 'input-manifest.json').read_text())
names = ['war3.exe', 'game.dll', 'Storm.dll', 'Mss32.dll', 'msvcr80.dll', 'ijl15.dll',
         'redist/miles/Mp3dec.asi', 'redist/miles/Mssfast.m3d', 'redist/miles/Msseax2.m3d',
         'redist/miles/Mssdolby.m3d', 'redist/miles/Reverb3.flt',
         'war3.mpq', 'War3x.mpq', 'War3xLocal.mpq', 'War3Patch.mpq']
hashes = {}
for name in names:
    with (a.input / name).open('rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
    expected = manifest['files'].get(name, manifest['core_sha256'].get(name))
    if expected != digest:
        p.error('input differs from lift preparation manifest: ' + name)
    hashes[name] = digest
spec = importlib.util.spec_from_file_location('lift_provenance', Path(__file__).with_name('record_lift_provenance.py'))
provenance = importlib.util.module_from_spec(spec)
spec.loader.exec_module(provenance)
try:
    provenance.verify(a.input, a.generated)
except (OSError, ValueError, TypeError) as error:
    p.error(str(error))
certificate = json.loads(a.certificate.read_text()) if a.certificate else {}
allowed = certificate.get('launch_allowed') is True and certificate.get('sha256') == hashes
stamp = {'host_preflight_scope': certificate.get('scope', 'unspecified') if allowed else 'pending', 'schema': 1, 'guest_locale': a.guest_locale, 'sha256': hashes, 'host_preflight_passed': allowed,
         'runtime_exception_gate': 'pending optimized device validation'}
a.output.parent.mkdir(parents=True, exist_ok=True)
a.output.write_text(json.dumps(stamp, indent=2) + '\n')
print('App input stamp written; host launch gate ' + ('PASS' if allowed else 'PENDING'))
