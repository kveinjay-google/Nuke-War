#!/usr/bin/env python3
"""Bounded exact-width copy checks and isolated mutation gate (Apple arm64)."""
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[1]
out = root / 'build/fault-copy-widths'
out.mkdir(parents=True, exist_ok=True)
source = (root / 'tools/x86recomp/src/runtime/faultable_copy_arm64.S').read_text()
mutants = {
    'word-truncated': ('ldr w3,[x1]', 'ldrh w3,[x1]'),
    'doubleword-truncated': ('ldr x3,[x1]', 'ldr w3,[x1]'),
    'halfword-truncated': ('ldrh w3,[x1]', 'ldrb w3,[x1]'),
    'vector-truncated': ('ldr q0,[x1]', 'ldr d0,[x1]'),
    'source-shifted': ('ldrb w3,[x1]\nstrb', 'ldrb w3,[x1,#1]\nstrb'),
}
for name, edit in [('baseline', None), *mutants.items()]:
    text = source
    if edit:
        old, new = edit
        assert source.count(old) == 1, (name, 'INVALID mutation')
        text = source.replace(old, new)
    asm = out / (name + '.S')
    binary = out / name
    asm.write_text(text)
    subprocess.run(['xcrun', 'clang++', '-std=c++20', '-O2', '-flto',
                    str(root / 'tests/ios/test_faultable_copy.cpp'), str(asm),
                    '-o', str(binary)], check=True, timeout=120)
    result = subprocess.run(['/opt/homebrew/bin/python3', '-I',
                             str(root / 'scripts/ios/run_bounded.py'),
                             '--seconds', '15', '--threads', '16', str(binary)],
                            capture_output=True, text=True, timeout=20)
    (out / (name + '.log')).write_text(result.stdout + result.stderr)
    # SIGABRT is the independent byte-value assertion, not timeout/guard crash.
    expected = 250 if edit else 0
    assert result.returncode == expected, (name, result.returncode, result.stderr)
    print(name, 'KILLED' if edit else 'PASS', flush=True)
