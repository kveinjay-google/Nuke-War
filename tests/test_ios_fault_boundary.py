#!/usr/bin/env python3
"""Opt-in full-runtime fault boundary regression (optimized, LTO, bounded)."""
import os
from pathlib import Path
import subprocess
import sys
root = Path(os.environ.get('REFROZEN_ROOT', Path(__file__).resolve().parents[1]))
x86 = Path(os.environ.get('REFROZEN_X86RECOMP', root / 'tools/x86recomp'))
out = root / 'build/fault-runtime'
out.mkdir(parents=True, exist_ok=True)
binary = out / 'copy-test'
subprocess.run(['xcrun', 'clang++', '-std=c++20', '-O2', '-flto',
                str(root / 'tests/ios/test_faultable_copy.cpp'),
                str(x86 / 'src/runtime/faultable_copy_arm64.S'), '-o', str(binary)], check=True, timeout=120)
subprocess.run(['/opt/homebrew/bin/python3', '-I', str(root / 'scripts/ios/run_bounded.py'),
                '--seconds', '15', '--threads', '16', str(binary)], check=True, timeout=20)
runtime = Path(os.environ.get('REFROZEN_X86RECOMP_BUILD', root / 'build/macos-fault-release/x86recomp'))
result = subprocess.run([sys.executable, '-I', str(Path(__file__).with_name('test_ios_fault_runtime.py')),
                         '--prototype', '--lto', '--runtime-dir', str(runtime)], timeout=180)
raise SystemExit(result.returncode)
