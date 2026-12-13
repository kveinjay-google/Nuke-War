#!/usr/bin/env python3
"""Pure iOS touch routing against production framebuffer geometry; no device/GPU."""
import os
from pathlib import Path
import subprocess
import sys
root = Path(__file__).resolve().parents[1]
x86 = Path(os.environ.get('REFROZEN_X86RECOMP', root / 'tools/x86recomp'))
out = root / 'build/ios-tests'
out.mkdir(parents=True, exist_ok=True)
binary = out / 'touch-pointer'
subprocess.run(['xcrun', 'clang++', '-std=c++20', '-O2', '-flto', '-Wl,-mllvm,-threads=1',
                '-I', str(x86 / 'src'), str(root / 'tests/ios/test_touch_pointer.cpp'),
                str(x86 / 'src/runtime/gfx/device.cpp'), '-o', str(binary)],
               check=True, timeout=120)
subprocess.run([sys.executable, '-I', str(root / 'scripts/ios/run_bounded.py'),
                '--seconds', '15', '--threads', '16', str(binary)], check=True, timeout=20)
