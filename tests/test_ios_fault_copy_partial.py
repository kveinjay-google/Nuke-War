#!/usr/bin/env python3
"""O2/LTO actual guard faults; compare partial writes with original byte loop."""
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
out = root / 'build/fault-copy-partial'
out.mkdir(parents=True, exist_ok=True)
source = (root / 'tools/x86recomp/src/runtime/faultable_copy_arm64.S').read_text()
for name, pointer in [('baseline', None), ('destination-check-removed', 'x0'),
                      ('source-check-removed', 'x1')]:
    text = source
    if pointer:
        old = f'and x3,{pointer},#0xfff\nadd x3,x3,x2\ncmp x3,#4096\nb.hi 1f'
        assert source.count(old) == 1, (name, 'INVALID mutation')
        text = source.replace(old, 'nop')
    asm = out / (name + '.S')
    asm.write_text(text)
    binary = out / name
    subprocess.run(['xcrun', 'clang++', '-std=c++20', '-O2', '-flto',
                    str(root / 'tests/ios/fault_copy_partial.cpp'),
                    str(root / 'tests/ios/fault_copy_reference.S'), str(asm),
                    '-o', str(binary)], check=True, timeout=120)
    run = subprocess.run([sys.executable, '-I', str(root / 'scripts/ios/run_bounded.py'),
                          '--seconds', '15', '--threads', '16', str(binary)],
                         capture_output=True, text=True, timeout=20)
    (out / (name + '.log')).write_text(run.stdout + run.stderr)
    assert run.returncode == (1 if pointer else 0), (name, run.returncode, run.stderr)
    if pointer:
        assert 'FAIL partial fault' in run.stderr, (name, 'unrelated failure')
    print(name, 'KILLED' if pointer else 'PASS', flush=True)
