#!/usr/bin/env python3
"""Compile/run only the platform-independent iOS argument filter, never the App."""
from pathlib import Path
import subprocess
import os
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(os.environ.get('REFROZEN_ARGUMENTS_ROOT', ROOT))

class Arguments(unittest.TestCase):
    def test_filter_and_windows_quoting(self):
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / 'arguments'
            subprocess.run(['xcrun', 'clang++', '-std=c++20', '-O2', '-Wall', '-Wextra', '-Werror',
                            '-I', str(SOURCE), str(ROOT / 'tests/ios/test_game_arguments.cpp'),
                            '-o', str(binary)], check=True, timeout=30)
            subprocess.run([str(binary)], check=True, timeout=5)

if __name__ == '__main__':
    unittest.main()
