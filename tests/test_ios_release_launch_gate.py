#!/usr/bin/env python3
"""Packaging must reject the same pending stamp that SDL_main rejects.

Synthetic hashes only; bounded observation permission is not SEH acceptance.
"""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'scripts/ios/package_testflight.py'
spec = importlib.util.spec_from_file_location('package_testflight', SCRIPT)
package = importlib.util.module_from_spec(spec)
spec.loader.exec_module(package)


class LaunchGate(unittest.TestCase):
    def test_pending_package_rejected_before_tools_or_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = Path(tmp) / 'Game.app'
            app.mkdir()
            (app / 'compiled-inputs.json').write_text(json.dumps({
                'schema': 1, 'host_preflight_passed': False,
                'host_preflight_scope': 'pending'}))
            output = Path(tmp) / 'release'
            result = subprocess.run([
                sys.executable, '-I', str(SCRIPT), '--app', str(app),
                '--profile', str(Path(tmp) / 'no-profile'), '--identity', 'unused',
                '--output', str(output), '--build', '6'], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('launch preflight is pending', result.stderr,
                          'FAIL release-pending-before-tools')
            self.assertFalse(output.exists())

    def test_valid_observation_stamp_and_invalid_variants(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = Path(tmp)
            stamp = {'schema': 1, 'host_preflight_passed': True,
                     'host_preflight_scope': 'bounded-startup-observation',
                     'runtime_exception_gate': 'pending optimized device validation',
                     'sha256': {'war3.exe': 'a' * 64, 'game.dll': 'b' * 64}}
            path = app / 'compiled-inputs.json'
            path.write_text(json.dumps(stamp))
            self.assertEqual(package.validate_launch_stamp(app), stamp)
            for field, bad in [('host_preflight_passed', False),
                               ('host_preflight_passed', 1),
                               ('host_preflight_passed', 'true'),
                               ('host_preflight_scope', 'pending'),
                               ('host_preflight_scope', ''), ('schema', 2),
                               ('sha256', {}), ('sha256', {'game.dll': 'bad'})]:
                with self.subTest(field=field, value=bad):
                    path.write_text(json.dumps(dict(stamp, **{field: bad})))
                    with self.assertRaises(ValueError, msg='FAIL release-stamp-' + field):
                        package.validate_launch_stamp(app)
            for data in ['[]', 'null', '{broken']:
                path.write_text(data)
                with self.assertRaises(ValueError):
                    package.validate_launch_stamp(app)
            path.rename(app / 'retained-stamp.json')
            with self.assertRaises(ValueError):
                package.validate_launch_stamp(app)


if __name__ == '__main__':
    result = unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(LaunchGate))
    for _, detail in result.failures + result.errors:
        for check in ['release-pending-before-tools', 'release-stamp-host_preflight_passed',
                      'release-stamp-host_preflight_scope', 'release-stamp-sha256']:
            if 'FAIL ' + check in detail:
                print('FAIL ' + check)
    sys.exit(not result.wasSuccessful())
