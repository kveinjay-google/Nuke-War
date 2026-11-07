#!/usr/bin/env python3
"""Bounded focused mutation gate; no full desktop runtime dependencies needed."""
from pathlib import Path
import os
import subprocess
import tempfile
root = Path(__file__).resolve().parents[2]
source = root / 'tools/x86recomp/src/runtime/stack_ios.S'
runner = ['/opt/homebrew/bin/python3', '-I', str(root / 'tests/test_ios_stack.py')]
subprocess.run(runner, check=True)
with tempfile.TemporaryDirectory(prefix='rf-stack-') as scratch:
    target = Path(scratch) / 'src/runtime/stack_ios.S'
    target.parent.mkdir(parents=True)
    text = source.read_text()
    assert text.count('  mov sp, x9\n') == 1
    target.write_text(text.replace('  mov sp, x9\n', '  nop\n'))
    r = subprocess.run(runner, env=dict(os.environ, REFROZEN_X86RECOMP=scratch), capture_output=True, text=True)
    print(r.stdout)
    assert r.returncode != 0 and 'FAIL ios-stack-contract' in r.stdout, r.stderr
    print('KILLED IOS-S1: callback must execute inside caller-provided stack')
