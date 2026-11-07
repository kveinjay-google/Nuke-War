#!/usr/bin/env python3
"""Public device tools require a deliberate target before file/device access."""
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PublicCLI(unittest.TestCase):
    def test_missing_device_rejected_before_side_effects(self):
        cases = [
            ('scripts/ios/run_dvt_acceptance.py', ['--output', 'unused-public-test']),
            ('scripts/ios/run_player_sequence.py', ['missing-input.json', '--result', 'unused-public-test']),
            ('platform/ios/game-acceptance/sign_and_verify.py', []),
        ]
        for script, arguments in cases:
            with self.subTest(script=script):
                result = subprocess.run([sys.executable, '-I', str(ROOT / script), *arguments],
                                        capture_output=True, text=True, timeout=10)
                self.assertEqual(result.returncode, 2)
                self.assertIn('--device-udid', result.stderr)
                self.assertNotIn('Traceback', result.stderr)

    def test_signer_exposes_explicit_credentials(self):
        result = subprocess.run([sys.executable, '-I', str(ROOT / 'platform/ios/game-acceptance/sign_and_verify.py'), '--help'],
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0)
        for option in ['--device-udid', '--profile', '--identity']:
            self.assertIn(option, result.stdout)


if __name__ == '__main__':
    unittest.main()
