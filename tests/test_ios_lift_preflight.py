#!/usr/bin/env python3
"""A missing audit source must fail before creating lift outputs."""
from pathlib import Path
import subprocess
import tempfile
import unittest
ROOT = Path(__file__).resolve().parents[1]

class LiftPreflight(unittest.TestCase):
    def test_missing_analysis_fails_before_output_creation(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            output = base / 'generated'
            result = subprocess.run(['bash', str(ROOT/'scripts/ios/lift_local.sh'),
                                     str(base/'install'), str(output), str(base/'absent-audit')],
                                    capture_output=True, text=True, timeout=10)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('Missing required audit input', result.stderr)
            self.assertFalse(output.exists())
            self.assertFalse(output.with_name(output.name+'-symbols').exists())

if __name__ == '__main__':
    unittest.main()
