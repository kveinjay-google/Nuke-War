#!/usr/bin/env python3
"""Real HLE Interlocked SEH gate. Current rejection is a failing test, never PASS."""
import argparse
import hashlib
import json
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--runtime-dir',type=Path,default=ROOT/'build/macos-fault-release/x86recomp')
p.add_argument('--out',type=Path,default=ROOT/'build/hle-interlocked-fixture')
a=p.parse_args()
OUT=a.out.resolve();OUT.mkdir(parents=True,exist_ok=True)
runtime=a.runtime_dir.resolve();generated=OUT/'generated'
with (OUT/'resources.log').open('w') as log:
    for command in [['sysctl','hw.ncpu','hw.memsize'],['uptime'],['memory_pressure'],
                    ['sysctl','vm.swapusage'],['df','-h','/'],['ps','-Ao','pid,pcpu,comm']]:
        log.write(shlex.join(command)+'\n');log.flush()
        subprocess.run(command,stdout=log,stderr=subprocess.STDOUT,timeout=10,check=True)
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
libraries=sorted(runtime.glob('librecomp_*.dylib'))
before={str(f):sha(f) for f in libraries}
assert (runtime/'librecomp_runtime.dylib').is_file()
report={'schema':'refrozen.hle-interlocked-seh-host.v1','passed':False,
 'whole_game_seh_accepted':False,'runtime_before':before,'cases':[],
 'scope':'Host only, four real imported kernel32 Interlocked APIs; naturally aligned 32-bit, serialized VM state',
 'unaligned_semantics_accepted':False,'concurrent_vm_changes_accepted':False,
 'limits':{'seconds_per_phase':90,'threads':64,'compile_jobs':1}}
target=OUT/'report.json'
target.write_text(json.dumps(report,indent=2)+'\n')
def run(command,name):
    command=list(map(str,command))
    (OUT/(name+'.command.txt')).write_text(shlex.join(command)+'\n')
    bounded=[sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),
             '--seconds','90','--threads','64',*command]
    with (OUT/(name+'.log')).open('w') as log:
        r=subprocess.run(bounded,stdout=log,stderr=subprocess.STDOUT,timeout=100)
    return r.returncode,(OUT/(name+'.log')).read_text()
rc,generated_log=run([sys.executable,'-I',ROOT/'tests/ios/hle_interlocked_generate.py','--out',generated],'generate')
if rc:raise SystemExit('generation failed; see generate.log')
assert 'unimplemented sites: 0,' in generated_log, 'fixture contains unimplemented instructions'
cmd=['xcrun','clang++','-std=c++20','-O2','-flto=thin','-fnon-call-exceptions',
 '-fno-strict-aliasing','-fno-omit-frame-pointer','-mno-omit-leaf-frame-pointer',
 '-DRECOMP_FAULTABLE_MEMORY=1','-I',ROOT/'tools/x86recomp/src',
 ROOT/'tests/ios/hle_interlocked_fixture/host.cpp',*sorted((generated/'lifted').glob('*.cpp')),
 ROOT/'tools/x86recomp/src/runtime/lifted_table.cpp','-L',runtime,
 '-lrecomp_runtime','-lrecomp_x87','-lrecomp_image','-Wl,-rpath,'+str(runtime),'-o',OUT/'host']
rc,_=run(cmd,'compile')
if rc:raise SystemExit('compile failed; see compile.log')
report['fixture_sha256']=sha(generated/'t.exe')
report['host_sha256']=sha(OUT/'host')
report['expected']={
 'repair-continue':'one guest AV at 0x20000000, write=1; handler commits page; increment returns 1 and memory=1; HLE depth restored to 1 at Finish',
 'guest-resume':'same exact AV record; one handler/continuation; increment never returns; HLE depth restored to 1 at Finish',
 'negative_control':'current HLE gate rejection must remain a failed case, with overall exit 1'}
commands=runtime.parent/'compile_commands.json'
if commands.exists():
    report['runtime_configured_commands']=[r for r in json.loads(commands.read_text())
      if r['file'].endswith(('/runtime/hle/kernel32.cpp','/runtime/dispatch.cpp'))]
    report['runtime_configured_commands_note']='Existing build metadata; library hashes bind executed artifacts, not a fresh rebuild.'
report['source_sha256']={str(f.relative_to(ROOT)):sha(f) for f in [
 ROOT/'tests/ios/hle_interlocked_generate.py',ROOT/'tests/ios/hle_interlocked_fixture/host.cpp',
 ROOT/'tests/ios/hle_interlocked_host.py']}
for name in report['source_sha256']:
    snapshot=OUT/'source'/name;snapshot.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(ROOT/name,snapshot)
report['runtime_source_sha256']={str(f.relative_to(ROOT)):sha(f) for f in [
 ROOT/'tools/x86recomp/src/runtime/hle/hle.cpp',ROOT/'tools/x86recomp/src/runtime/hle/hle.h',
 ROOT/'tools/x86recomp/src/runtime/hle/kernel32.cpp']}
cases=[(0,2,'scalar-repair-control'),(0,3,'scalar-resume-control')]
for op in range(5):
    for mode,label in [(256,'committed'),(0,'repair'),(1,'resume'),(128,'readonly-repair'),
                       (129,'readonly-resume'),(512,'noaccess-repair'),(513,'noaccess-resume'),
                       (32,'nested-repair'),(33,'nested-resume'),(160,'readonly-nested-repair'),(161,'readonly-nested-resume')]:
        cases.append((op,mode,f'op{op}-{label}'))
    for mode,label in [(64,'nested-scalar-repair'),(65,'nested-scalar-resume')]:
        cases.append((op,mode,f'op{op}-{label}'))
for op,mode,name in cases:
    rc,log=run([OUT/'host',generated/'t.exe',mode,op],name)
    passed=rc==0 and f'HLE_INTERLOCKED PASS mode={mode} ' in log
    rejected='inside a runtime (HLE) call, not delivered to the guest' in log
    case={'mode':mode,'operation':op,'name':name,'exit_code':rc,'passed':passed,
          'guest_handler_entered':'GUEST_HANDLER_ENTERED' in log,
          'current_hle_gate_rejection_observed':rejected,'log':str(OUT/(name+'.log'))}
    report['cases'].append(case)
    print(json.dumps(case),flush=True)
    if rc==124:break  # Resource/timeout breach requires investigation before another launch.
report['runtime_unchanged']=all(sha(Path(f))==v for f,v in before.items())
report['passed']=len(report['cases'])==len(cases) and all(c['passed'] for c in report['cases']) and report['runtime_unchanged']
target.write_text(json.dumps(report,indent=2)+'\n')
print('PASS HLE fixture' if report['passed'] else 'FAIL HLE guest-SEH gate; rejection evidence is not a fix PASS')
raise SystemExit(0 if report['passed'] else 1)
