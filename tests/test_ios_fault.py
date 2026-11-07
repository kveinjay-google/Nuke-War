#!/usr/bin/env python3
"""Darwin signal-context redirect contract; deliberately faults one protected page."""
import argparse
from pathlib import Path
import subprocess
p = argparse.ArgumentParser()
p.add_argument('--optimize', action='store_true', help='Known failing Apple clang -O2 asynchronous unwind reproducer')
a = p.parse_args()
root = Path(__file__).resolve().parents[1]
out = root / 'build/ios-tests/fault'
out.parent.mkdir(parents=True, exist_ok=True)
flags = (['-O2'] if a.optimize else []) + ['-fnon-call-exceptions', '-fno-omit-frame-pointer', '-mno-omit-leaf-frame-pointer']
subprocess.run(['xcrun', 'clang++', '-std=c++20', *flags,
               '-I', str(root / 'platform/ios'), '-I', str(root / 'tools/x86recomp/src'),
               str(root / 'tests/ios/test_fault.cpp'), str(root / 'platform/ios/FaultProbe.cpp'),
               str(root / 'tools/x86recomp/src/runtime/platform.cpp'), '-o', str(out)], check=True)
subprocess.run(['/opt/homebrew/bin/python3', '-I', str(root / 'scripts/ios/run_bounded.py'),
                '--seconds', '15', '--threads', '16', str(out)], check=True)
