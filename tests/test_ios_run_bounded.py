#!/usr/bin/env python3
"""Small POSIX process fixtures; no devices, game data or heavy workloads."""
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time

ROOT=Path(__file__).resolve().parents[1]
RUNNER=ROOT/'scripts/ios/run_bounded.py'
failures=[]
def check(name, condition):
 print(('ok ' if condition else 'FAIL ')+name,flush=True)
 if not condition:failures.append(name)

def live(pid):
 try:
  result=subprocess.run(['ps','-p',str(pid),'-o','stat='],capture_output=True,text=True,timeout=2)
  return result.returncode==0 and not result.stdout.strip().startswith('Z')
 except ProcessLookupError:return False

for value in ('nan','inf','-1','0'):
 r=subprocess.run([sys.executable,'-I',str(RUNNER),'--seconds',value,'--threads','8',sys.executable,'-c','pass'],capture_output=True,text=True,timeout=4)
 check('invalid-timeout-'+value,r.returncode==2)

with tempfile.TemporaryDirectory(prefix='rf-bounded-') as tmp:
 d=Path(tmp)
 worker=d/'worker.py'
 worker.write_text('''import os,signal,sys,threading,time
signal.signal(signal.SIGTERM,signal.SIG_IGN)
for _ in range(3):threading.Thread(target=time.sleep,args=(12,),daemon=True).start()
open(sys.argv[1],'w').write(str(os.getpid()))
time.sleep(12)
''')
 parent=d/'parent.py'
 parent.write_text('''import os,subprocess,sys,time
from pathlib import Path
p=subprocess.Popen([sys.executable,sys.argv[1],sys.argv[2]],preexec_fn=os.setpgrp)
for _ in range(200):
 if Path(sys.argv[2]).exists():break
 time.sleep(.01)
if sys.argv[3]=='normal':sys.exit(0)
time.sleep(12)
''')
 # Unrelated process must survive every cleanup path.
 outsider=subprocess.Popen([sys.executable,'-c','import time; time.sleep(20)'],start_new_session=True)
 try:
  for mode,seconds,threads in [('thread',3,3),('timeout',.5,16),('normal',3,16)]:
   pidfile=d/(mode+'.pid');log=d/(mode+'.log')
   with log.open('w') as output:
    run=subprocess.Popen([sys.executable,'-I',str(RUNNER),'--seconds',str(seconds),'--threads',str(threads),sys.executable,str(parent),str(worker),str(pidfile),mode],stdout=output,stderr=subprocess.STDOUT)
    try:code=run.wait(timeout=8)
    except subprocess.TimeoutExpired:
     run.kill();run.wait();code=-999
   text=log.read_text()
   pid=int(pidfile.read_text()) if pidfile.exists() else None
   try:
    check(mode+'-fixture',pid is not None)
    if mode=='thread':check('split-group-thread-ceiling',code==124 and 'thread ceiling exceeded' in text)
    if mode=='timeout':check('split-group-timeout',code==124 and 'timeout after' in text)
    if mode=='normal':check('normal-root-exit',code==0)
    # Give kernel a short bounded period to report exit; no retries of workload.
    for _ in range(20):
     if pid is None or not live(pid):break
     time.sleep(.05)
    check(mode+'-split-group-cleanup',pid is not None and not live(pid))
    check(mode+'-outsider-survives',outsider.poll() is None)
   finally:
    if pid and live(pid):os.kill(pid,signal.SIGKILL)
 finally:
  outsider.terminate();outsider.wait(timeout=3)
if failures:raise SystemExit(1)
