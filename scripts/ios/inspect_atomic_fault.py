#!/usr/bin/env python3
"""Bounded Mac-only LLDB inspection of an existing lifted atomic fixture.
Stops at the first production FaultHandler entry and kills only that test.
A diagnostic result is not a recovery/SEH pass. No iOS device is contacted.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--fixture',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
a=p.parse_args()
fixture=a.fixture.resolve();a.out.mkdir(parents=True,exist_ok=True)
binary=fixture/'prototype-lto';image=fixture/'t.exe'
for path in (binary,image):
    if not path.is_file():p.error(f'missing existing fixture: {path}')
# SDK-derived constants/layout, independently of the runtime implementation.
layout=a.out/'signal-layout.c'
layout.write_text('''#include <signal.h>
#include <stddef.h>
#include <stdio.h>
int main(void){printf("%d %d %zu %zu %zu\\n",SIGBUS,BUS_ADRALN,
 offsetof(siginfo_t,si_signo),offsetof(siginfo_t,si_code),offsetof(siginfo_t,si_addr));}
''')
subprocess.run(['xcrun','clang','-O2',str(layout),'-o',str(a.out/'signal-layout')],check=True,timeout=30)
values=list(map(int,subprocess.check_output([str((a.out/'signal-layout').resolve())],text=True,timeout=3).split()))
signum,alignment_code,signo_offset,code_offset,addr_offset=values
commands=['xcrun','lldb','--no-lldbinit','--batch',
 '-O','settings set platform.plugin.darwin.ignored-exceptions EXC_BAD_ACCESS',
 '-o','breakpoint set -s librecomp_runtime.dylib -r "FaultHandler"',
 '-o','process handle SIGBUS SIGSEGV --stop false --notify false --pass true',
 '-o','run',
 '-o','register read x0 x1 x2',
 '-o',f'memory read --format d --size 4 --count 1 `$x1+{signo_offset}`',
 '-o',f'memory read --format d --size 4 --count 1 `$x1+{code_offset}`',
 '-o',f'memory read --format x --size 8 --count 1 `$x1+{addr_offset}`',
 '-o','bt','-o','process kill','-k','process kill','--',str(binary),str(image),'256']
command=[sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','35','--threads','48',*commands]
# Existing LLDB symbol parsing measured 37–42 total threads; 48 bounds this
# debugger workload, not the game's own pools (which retain their lower caps).
r=subprocess.run(command,capture_output=True,text=True,timeout=42,env=dict(os.environ,LLDB_MAX_CONCURRENT_TASKS='4'))
log=r.stdout+r.stderr;(a.out/'lldb.log').write_text(log)
fields=re.findall(r'^0x[0-9a-f]+:\s+(-?\d+|0x[0-9a-f]+)\s*$',log,re.M)
report={'diagnostic_only':True,'command':command,'returncode':r.returncode,
 'binary_sha256':hashlib.sha256(binary.read_bytes()).hexdigest(),
 'guest_fixture_sha256':hashlib.sha256(image.read_bytes()).hexdigest(),
 'sdk_signal_layout':values,'recovery_verified':False}
if r.returncode==0 and len(fields)==3 and 'stop reason = breakpoint' in log and 'process kill' in log:
    actual_signal=int(fields[0]);actual_code=int(fields[1]);address=int(fields[2],16)
    report.update(signal=actual_signal,signal_code=actual_code,host_address=hex(address),
                  observed_alignment_fault=actual_signal==signum and actual_code==alignment_code)
(a.out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
if not report.get('observed_alignment_fault'):sys.exit(1)
