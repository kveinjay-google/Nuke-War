#!/usr/bin/env python3
"""Within-page unaligned guest RMW fault gate; not whole-game acceptance."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'build/unaligned-atomic-preflight'
OPS = ['inc32', 'dec32', 'xadd32', 'xchg32', 'cmp32', 'cmp32fail', 'cmp64', 'cmp64fail']
MODES = [0, 1, 2, 3, 4, 5, 16, 17, 32, 33, 65, 97, 128, 129, 512, 513, 1024, 1025]
OUT.mkdir(parents=True, exist_ok=True)
runtime = ROOT / 'build/macos-fault-release/x86recomp/librecomp_runtime.dylib'
digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
before = digest(runtime)
report = {'passed': False, 'whole_game_seh_accepted': False,
          'scope': 'host within-page offsets 1/3/7; actual generated O2/LTO and full runtime',
          'runtime_sha256': before, 'modes': MODES, 'cases': [],
          'exclusions': ['cross-page atomicity', 'overlapping concurrent atomics',
                         'concurrent VM changes', 'physical device execution']}
target = OUT / 'report.json'
target.write_text(json.dumps(report, indent=2) + '\n')
for offset in [1, 3, 7]:
    for op in OPS:
        command = [sys.executable, '-I', str(ROOT / 'scripts/ios/run_bounded.py'),
                   '--seconds', '180', '--threads', '32', sys.executable, '-I',
                   str(ROOT / 'tests/test_ios_atomic_runtime.py'), '--prototype', '--lto',
                   '--operation', op, '--offset', str(offset), '--out-root', str(OUT)]
        for mode in MODES:
            command += ['--mode', str(mode)]
        log = OUT / f'{op}-offset{offset}.log'
        with log.open('w') as stream:
            result = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, timeout=190)
        passed = result.returncode == 0 and f'PASS {len(MODES)} full-runtime atomic cases:' in log.read_text()
        report['cases'].append({'operation': op, 'offset': offset, 'passed': passed,
                                'exit': result.returncode, 'log': str(log)})
        target.write_text(json.dumps(report, indent=2) + '\n')
        print(f'{op} offset={offset}: {"PASS" if passed else "FAIL"}', flush=True)
        if not passed:
            raise SystemExit(1)
report['runtime_unchanged'] = digest(runtime) == before
report['lifted_cases'] = len(report['cases']) * len(MODES)
report['passed'] = report['runtime_unchanged']
report['source_sha256'] = {str(path.relative_to(ROOT)): digest(path) for path in [
    Path(__file__), ROOT / 'tests/test_ios_atomic_runtime.py',
    ROOT / 'tools/x86recomp/src/runtime/faultable_atomic.h',
    ROOT / 'tools/x86recomp/src/runtime/hle/hle.cpp']}
target.write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
raise SystemExit(0 if report['passed'] else 1)
