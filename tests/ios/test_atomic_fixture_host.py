#!/usr/bin/env python3
"""Bounded real-lifter combined-PE host matrix, one process per operation/mode."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'build/ios-atomic-fixture'
OUT.mkdir(parents=True,exist_ok=True)
REPORT = OUT/'host-report.json'
REPORT.write_text(json.dumps({'passed':False,'phase':'started'})+'\n')
def run(command, log, seconds=120):
    with (OUT/log).open('w') as f:
        subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),
                        '--seconds',str(seconds),'--threads','32',*map(str,command)],
                       stdout=f,stderr=subprocess.STDOUT,check=True,timeout=seconds+10)
run([sys.executable,'-I',ROOT/'tests/ios/generate_atomic_fixture.py'],'generate.log')
generated = OUT/'generated'; runtime=ROOT/'build/macos-fault-release/x86recomp'
runtime_before=hashlib.sha256((runtime/'librecomp_runtime.dylib').read_bytes()).hexdigest()
command = ['xcrun','clang++','-std=c++20','-O2','-flto=thin','-fnon-call-exceptions',
           '-fno-strict-aliasing','-fno-omit-frame-pointer','-mno-omit-leaf-frame-pointer',
           '-DRECOMP_FAULTABLE_MEMORY=1','-I',ROOT/'tools/x86recomp/src',
           '-I',ROOT/'platform/ios/fault-runtime/atomic','-I',generated,
           ROOT/'tests/ios/atomic_fixture_host.cpp',*sorted((generated/'lifted').glob('*.cpp')),
           ROOT/'tools/x86recomp/src/runtime/lifted_table.cpp',
           '-L',runtime,'-lrecomp_runtime','-lrecomp_x87','-lrecomp_image',
           '-Wl,-rpath,'+str(runtime),'-o',OUT/'host']
run(command,'compile.log')
operations=['inc32','dec32','xadd32','xchg32','cmp32','cmp32fail','cmp64','cmp64fail']
modes=[0,1,2,3,4,5,16,17,32,33,65,97,128,129]
for op in operations:
    for mode in modes:
        run([OUT/'host',generated/'t.exe',op,mode],f'{op}-{mode}.log',15)
assert hashlib.sha256((runtime/'librecomp_runtime.dylib').read_bytes()).hexdigest()==runtime_before, 'runtime changed during matrix'
r={'schema':'refrozen.combined-atomic-host.v1','passed':True,'cases':112,
   'operations':operations,'modes':modes,
   'fixture_sha256':hashlib.sha256((generated/'t.exe').read_bytes()).hexdigest(),
   'runtime_sha256':runtime_before,
   'scope':'host aligned32/64 only; no device acceptance'}
REPORT.write_text(json.dumps(r,indent=2)+'\n'); print(json.dumps(r,indent=2))
