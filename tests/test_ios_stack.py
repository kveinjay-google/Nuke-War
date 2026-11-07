#!/usr/bin/env python3
"""AAPCS64 same-thread stack contract, including Darwin DWARF unwind.
REFROZEN_X86RECOMP selects a scratch tree for mutation testing.
"""
import os
from pathlib import Path
import subprocess
root = Path(__file__).resolve().parents[1]
x86 = Path(os.environ.get('REFROZEN_X86RECOMP', root / 'tools/x86recomp'))
out = root / 'build/ios-tests'
out.mkdir(parents=True, exist_ok=True)
for name, source in [('stack', 'test_stack.cpp'), ('stack-raii', 'test_stack_raii.cpp')]:
    subprocess.run(['xcrun', 'clang++', '-std=c++20', '-O2', '-flto',
                    '-fno-omit-frame-pointer', '-mno-omit-leaf-frame-pointer',
                    str(root / 'tests/ios' / source),
                    str(x86 / 'src/runtime/stack_ios.S'), '-o', str(out / name)], check=True)
    r = subprocess.run(['/opt/homebrew/bin/python3', '-I', str(root / 'scripts/ios/run_bounded.py'),
                        '--seconds', '15', '--threads', '16', str(out / name)])
    if r.returncode:
        print(f'FAIL ios-{name}-contract', flush=True)
        raise SystemExit(1)
    print(f'PASS ios-{name}-contract -O2 -flto')
