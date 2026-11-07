#!/usr/bin/env python3
"""Synthetic fixture: mismatched native input must never be stamped as usable."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/ios/stamp_game_inputs.py'
RECORD = ROOT / 'scripts/ios/record_lift_provenance.py'
NAMES = ['war3.exe', 'game.dll', 'Storm.dll', 'Mss32.dll', 'msvcr80.dll', 'ijl15.dll',
         'redist/miles/Mp3dec.asi', 'redist/miles/Mssfast.m3d', 'redist/miles/Msseax2.m3d',
         'redist/miles/Mssdolby.m3d', 'redist/miles/Reverb3.flt',
         'war3.mpq', 'War3x.mpq', 'War3xLocal.mpq', 'War3Patch.mpq']

class Stamp(unittest.TestCase):
    def test_hash_and_certificate_binding(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            hashes = {}
            for name in NAMES:
                path = folder / name
                path.parent.mkdir(parents=True, exist_ok=True)
                data = ('synthetic:' + name).encode()
                path.write_bytes(data)
                hashes[name] = hashlib.sha256(data).hexdigest()
            (folder / 'input-manifest.json').write_text(json.dumps({'files': hashes, 'core_sha256': {}}))
            generated = folder / 'generated'
            generated.mkdir()
            (generated / 'table.cpp').write_text('synthetic generated code')
            (generated / 'validate.txt').write_text('all 11 modules checked\nHARD: PASS\n')
            record = [sys.executable, '-I', str(RECORD), str(folder), '--generated', str(generated), '--mode', 'adopted-cache']
            subprocess.run(record, check=True, capture_output=True)
            self.assertEqual(json.loads((generated / 'lift-provenance.json').read_text())['mode'], 'adopted-cache')
            out = folder / 'stamp.json'
            cmd = [sys.executable, '-I', str(SCRIPT), str(folder), str(out), '--generated', str(generated)]
            subprocess.run(cmd, check=True, capture_output=True)
            self.assertFalse(json.loads(out.read_text())['host_preflight_passed'])
            cert = folder / 'certificate.json'
            cert.write_text(json.dumps({'launch_allowed': True, 'sha256': hashes}))
            subprocess.run(cmd + ['--certificate', str(cert)], check=True, capture_output=True)
            self.assertTrue(json.loads(out.read_text())['host_preflight_passed'])
            (generated / 'table.cpp').write_text('tampered code')
            result = subprocess.run(cmd, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b'generated code differs', result.stderr)
            (generated / 'table.cpp').write_text('synthetic generated code')
            (generated / 'extra.cpp').write_text('unexpected additional code')
            result = subprocess.run(cmd, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b'generated code differs', result.stderr)
            (generated / 'extra.cpp').unlink()
            (generated / 'validate.txt').write_text('changed audit\nHARD: PASS\n')
            result = subprocess.run(cmd, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b'validator report differs', result.stderr)
            (generated / 'validate.txt').write_text('all 11 modules checked\nHARD: PASS\n')
            (folder / 'game.dll').write_bytes(b'wrong input')
            result = subprocess.run(cmd + ['--certificate', str(cert)], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b'input differs', result.stderr)
            hashes['game.dll'] = hashlib.sha256(b'wrong input').hexdigest()
            (folder / 'input-manifest.json').write_text(json.dumps({'files': hashes, 'core_sha256': {}}))
            cert.write_text(json.dumps({'launch_allowed': True, 'sha256': hashes}))
            result = subprocess.run(cmd + ['--certificate', str(cert)], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b'lift module input differs', result.stderr)
            (generated / 'validate.txt').write_text('HARD: FAIL\n')
            result = subprocess.run(record, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b'HARD: PASS', result.stderr)

if __name__ == '__main__':
    unittest.main()
