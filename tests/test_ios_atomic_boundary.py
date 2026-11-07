#!/usr/bin/env python3
"""Bounded opaque-atomic primitive and real lifted-PE suite.

Requires the patched host lifter and Release opt-in runtime to be built first.
Runs serially; unaligned guest fault semantics and device acceptance are excluded.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'build/ios-atomic-boundary'
OPERATIONS = ['inc32', 'dec32', 'xadd32', 'xchg32', 'cmp32', 'cmp32fail', 'cmp64', 'cmp64fail']

def run(command, log, seconds=180):
    with (OUT / log).open('w') as stream:
        subprocess.run([sys.executable, '-I', str(ROOT / 'scripts/ios/run_bounded.py'),
                        '--seconds', str(seconds), '--threads', '32', *command],
                       stdout=stream, stderr=subprocess.STDOUT, check=True, timeout=seconds + 10)

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    runtime = ROOT / 'build/macos-fault-release/x86recomp/librecomp_runtime.dylib'
    (OUT / 'host-report.json').write_text(json.dumps({'schema': 'refrozen.aligned-atomic-host.v1', 'passed': False, 'status': 'running'}, indent=2) + '\n')
    for boundary in [False, True]:
        binary = OUT / ('primitives' if boundary else 'builtin-primitives')
        command = ['xcrun', 'clang++', '-std=c++20', '-O2', '-flto=thin',
                   '-I', str(ROOT / 'tools/x86recomp/src'),
                   str(ROOT / 'tests/ios/test_faultable_atomic.cpp'), '-o', str(binary)]
        if boundary:
            command += ['-DRECOMP_FAULTABLE_MEMORY=1', str(ROOT / 'tools/x86recomp/src/runtime/atomic_arm64.S')]
        run(command, binary.name + '-compile.log')
        run([str(binary)], binary.name + '.log', seconds=15)
    for operation in OPERATIONS:
        run([sys.executable, '-I', str(ROOT / 'tests/test_ios_atomic_runtime.py'),
             '--prototype', '--lto', '--runtime-dir', str(runtime.parent), '--operation', operation], operation + '-run.log')
    report = {'schema': 'refrozen.aligned-atomic-host.v1', 'passed': True,
              'operations': OPERATIONS, 'modes_per_operation': 14, 'lifted_cases': 112,
              'runtime_sha256': hashlib.sha256(runtime.read_bytes()).hexdigest(),
              'scope': 'host aligned32/64 only; no whole-game/device acceptance',
              'exclusions': ['unaligned atomics', '8/16-bit opaque boundaries', 'raw HLE faults',
                             'guest VirtualProtect enforcement', 'physical device execution']}
    (OUT / 'host-report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
