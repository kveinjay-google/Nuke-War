#!/usr/bin/env python3
"""Audit gate must reject missing native tools and zero-exit analysis errors."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]

class AuditGate(unittest.TestCase):
    def run_case(self, mode, native=True):
        with tempfile.TemporaryDirectory(prefix='rf-audit-') as temp:
            base = Path(temp)
            ghidra = base / 'ghidra'
            support = ghidra / 'support'
            support.mkdir(parents=True)
            tool = support / 'analyzeHeadless'
            tool.write_text('''#!/usr/bin/env python3
import os, pathlib, sys
out = pathlib.Path(sys.argv[-1])
(out / 'instructions.tsv').write_text('va\\tlen\\tflow\\tmnemonic\\n00401000\\t1\\tFALL_THROUGH\\tNOP\\n')
(out / 'noncode.tsv').write_text('start\\tend\\n')
mode = os.environ['RF_AUDIT_TEST_MODE']
if mode == 'error': print('ERROR native decompiler unavailable')
if mode == 'timeout': print('WARN Analysis timed out')
if mode == 'missing': (out / 'instructions.tsv').unlink()
''')
            tool.chmod(0o755)
            if native:
                decompiler = ghidra / 'Ghidra/Features/Decompiler/os/mac_arm_64/decompile'
                decompiler.parent.mkdir(parents=True)
                decompiler.write_text('#!/bin/sh\nexit 0\n')
                decompiler.chmod(0o755)
            install = base / 'input'
            install.mkdir()
            output = base / 'evidence'
            env = dict(os.environ, JAVA_HOME=str(base), RF_GHIDRA_HOME=str(ghidra),
                       RF_AUDIT_TEST_MODE=mode)
            result = subprocess.run(['bash', str(ROOT / 'scripts/ios/audit_instructions.sh'),
                                     str(install), str(output)], env=env,
                                    capture_output=True, text=True, timeout=30)
            return result.returncode, result.stdout + result.stderr, output.exists()

    def test_missing_native_rejected_before_output(self):
        code, log, created = self.run_case('ok', native=False)
        self.assertNotEqual(code, 0, log)
        self.assertFalse(created)

    def test_zero_exit_error_rejected(self):
        code, log, _ = self.run_case('error')
        self.assertNotEqual(code, 0, log)

    def test_analysis_timeout_rejected(self):
        code, log, _ = self.run_case('timeout')
        self.assertNotEqual(code, 0, log)

    def test_missing_export_rejected(self):
        self.assertNotEqual(self.run_case('missing')[0], 0)

    def test_complete_exports_accepted(self):
        code, log, _ = self.run_case('ok')
        self.assertEqual(code, 0, log)

if __name__ == '__main__':
    unittest.main()
