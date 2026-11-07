#!/usr/bin/env python3
"""Candidate native ring-sidecar mutation gate; serial, no device."""
from pathlib import Path
import hashlib,json,shutil,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'));import mutate
scratch=ROOT/'build/touch-queue-mutation';mutate.SCRATCH=str(scratch)
files=['platform/ios/game/TouchQueueProvenance.h','tests/ios/test_touch_queue_provenance.cpp','tests/test_ios_touch_queue_provenance.py','scripts/ios/run_bounded.py']
def sync():
 for name in files:
  dest=scratch/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,dest)
mutate.sync=sync;mutate.configure=lambda:None
mutate.build=lambda:(True,'Candidate compiled by focused test')
original=mutate.run_test;count=0
def run(name,timeout):
 global count
 count+=1;code,output=original(name,timeout);(scratch/f'test-{count}.log').write_text(output);return code,output
mutate.run_test=run
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();before=sha(ROOT/files[0])
sys.argv=[__file__,'--only',','.join('IOS-TQP'+str(i) for i in range(1,10)),'--timeout','30','--tsv',str(scratch/'results.tsv')]
try:result=mutate.main()
finally:
 identity=dict(normal_unchanged=sha(ROOT/files[0])==before,scratch_restored=sha(scratch/files[0])==before)
 (scratch/'identity.json').write_text(json.dumps(identity,indent=2)+'\n');assert all(identity.values())
sys.exit(result)
