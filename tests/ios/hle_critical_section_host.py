#!/usr/bin/env python3
"""Real lifted CS imports: controls, metadata protection, repair and unwind."""
import argparse
import hashlib
import json
from pathlib import Path
import shlex
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--runtime-dir', type=Path, default=ROOT / 'build/macos-fault-release/x86recomp')
p.add_argument('--out', type=Path, default=ROOT / 'build/hle-critical-section-fixture')
p.add_argument('--case', type=int, nargs=3, action='append', metavar=('OP', 'MODE', 'LAYOUT'))
p.add_argument('--threaded', action='store_true')
a = p.parse_args()
out = a.out.resolve()
out.mkdir(parents=True, exist_ok=True)
with (out / 'resources.log').open('w') as resource_log:
    for command in [['sysctl', 'hw.ncpu', 'hw.memsize'], ['uptime'], ['memory_pressure'],
                    ['sysctl', 'vm.swapusage'], ['df', '-h', '/'], ['ps', '-Ao', 'pid,pcpu,comm']]:
        resource_log.write(shlex.join(command) + '\n'); resource_log.flush()
        subprocess.run(command, stdout=resource_log, stderr=subprocess.STDOUT, timeout=10, check=True)
runtime = a.runtime_dir.resolve()
generated = out / 'generated'
sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
before = {str(f): sha(f) for f in sorted(runtime.glob('librecomp_*.dylib'))}
assert (runtime / 'librecomp_runtime.dylib').is_file()
report = {'schema': 'refrozen.hle-critical-section-host.v1', 'passed': False,
          'whole_game_seh_accepted': False, 'runtime_before': before, 'cases': [],
          'scope': 'valid 24-byte CS including packed offsets and page crossings, serialized VM; synchronous write AV contract',
          'concurrent_vm_changes_accepted': False,
          'limits': {'seconds_per_phase': 90, 'threads': 64, 'compile_jobs': 1}}
identity = runtime / 'build-identity.json'
if identity.is_file():
    report['runtime_variant'] = json.loads(identity.read_text())
target = out / 'report.json'
target.write_text(json.dumps(report, indent=2) + '\n')

def run(command, name):
    command = list(map(str, command))
    (out / (name + '.command.txt')).write_text(shlex.join(command) + '\n')
    with (out / (name + '.log')).open('w') as log:
        r = subprocess.run([sys.executable, '-I', str(ROOT / 'scripts/ios/run_bounded.py'),
                            '--seconds', '90', '--threads', '64', *command],
                           stdout=log, stderr=subprocess.STDOUT, timeout=100)
    return r.returncode, (out / (name + '.log')).read_text()

rc, log = run([sys.executable, '-I', ROOT / 'tests/ios/hle_critical_section_generate.py',
               '--out', generated, *(['--threaded'] if a.threaded else [])], 'generate')
if rc:
    raise SystemExit('generation failed; see generate.log')
assert 'unimplemented sites: 0,' in log
command = ['xcrun', 'clang++', '-std=c++20', '-O2', '-flto=thin', '-fnon-call-exceptions',
           '-fno-strict-aliasing', '-fno-omit-frame-pointer', '-mno-omit-leaf-frame-pointer',
           '-DRECOMP_FAULTABLE_MEMORY=1', '-I', ROOT / 'tools/x86recomp/src',
           ROOT / 'tests/ios/hle_critical_section_fixture/host.cpp',
           *sorted((generated / 'lifted').glob('*.cpp')),
           ROOT / 'tools/x86recomp/src/runtime/lifted_table.cpp', '-L', runtime,
           '-L', ROOT/'build/macos-fault-release/x86recomp',
           '-lrecomp_runtime', '-lrecomp_x87', '-lrecomp_image',
           '-Wl,-rpath,' + str(runtime),
           '-Wl,-rpath,' + str(ROOT/'build/macos-fault-release/x86recomp'), '-o', out / 'host']
rc, _ = run(command, 'compile')
if rc:
    raise SystemExit('compilation failed; see compile.log')
report['fixture_sha256'] = sha(generated / 't.exe')
report['host_sha256'] = sha(out / 'host')
sources = [ROOT / 'tests/ios/hle_critical_section_generate.py',
           ROOT / 'tests/ios/packed_cs_asm.py',
           ROOT / 'tests/ios/hle_critical_section_fixture/host.cpp', Path(__file__).resolve(),
           ROOT / 'tools/x86recomp/src/runtime/hle/hle.cpp',
           ROOT / 'tools/x86recomp/src/runtime/hle/hle.h',
           ROOT / 'tools/x86recomp/src/runtime/hle/kernel32.cpp']
report['source_sha256'] = {str(f.relative_to(ROOT)): sha(f) for f in sources}
cases = a.case or [(op, mode, layout) for op in range(8) for layout in range(10)
                   for mode in [256, 128, 129, 512, 513, 1024, 1025, 160, 161]]
if a.threaded:
    if not a.case: cases = [(8, 256, layout) for layout in (0, 5, 6, 7, 8, 9)]
    if any(op != 8 or mode != 256 for op, mode, _ in cases):
        p.error('--threaded requires operation 8, mode 256')
for op, mode, layout in cases:
    name = f'op{op}-mode{mode}-layout{layout}'
    rc, log = run([out / 'host', generated / 't.exe', mode, op, layout], name)
    case = {'operation': op, 'mode': mode, 'layout': layout, 'exit_code': rc,
            'passed': rc == 0 and 'HLE_CS PASS ' in log,
            'handler_entered': 'CS_HANDLER_ENTERED' in log,
            'log': str(out / (name + '.log'))}
    report['cases'].append(case)
    print(json.dumps(case), flush=True)
    if rc == 124:
        break  # Investigate any resource breach before another launch.
report['runtime_unchanged'] = all(sha(Path(f)) == v for f, v in before.items())
report['passed'] = (len(report['cases']) == len(cases) and
                    all(c['passed'] for c in report['cases']) and report['runtime_unchanged'])
target.write_text(json.dumps(report, indent=2) + '\n')
print('PASS real CS fixture' if report['passed'] else 'FAIL real CS fixture; rejection/bypass is not PASS')
raise SystemExit(0 if report['passed'] else 1)
