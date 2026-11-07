#!/usr/bin/env python3
"""Focused standard mutation gate for read-only target samplers; no devices."""
from pathlib import Path
import hashlib,json,shutil,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'));import mutate
scratch=ROOT/'build/touch-click-sampler-mutation';mutate.SCRATCH=str(scratch)
files=['scripts/ios/touch_target_sample.py','scripts/ios/touch_picker_sample.py','tests/test_ios_touch_target_sampler.py','tests/test_ios_touch_picker_sampler.py']
def sync():
 for name in files:
  dest=scratch/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,dest)
mutate.sync=sync
# Python diagnostic tests import the mutated scratch scripts directly.
mutate.configure=lambda:None
mutate.build=lambda:(True,'Python diagnostic; no native build')
original_run=mutate.run_test;counter=0
def run(name,timeout):
 global counter
 counter+=1;code,output=original_run(name,timeout);(scratch/f'test-{counter}.log').write_text(output);return code,output
mutate.run_test=run
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before={n:sha(ROOT/n) for n in files[:2]}
ids=['IOS-RB'+str(i) for i in range(1,4)]+['IOS-CL'+str(i) for i in range(1,5)]+['IOS-TD'+str(i) for i in range(1,5)]+['IOS-TR'+str(i) for i in range(1,7)]+['IOS-TS'+str(i) for i in range(1,8)]+['IOS-QA'+str(i) for i in range(1,5)]+['IOS-PK'+str(i) for i in range(1,8)]
sys.argv=[__file__,'--only',','.join(ids),'--timeout','15','--tsv',str(scratch/'results.tsv')]
try:result=mutate.main()
finally:
 identity={n:{'normal_unchanged':sha(ROOT/n)==v,'scratch_restored':sha(scratch/n)==v} for n,v in before.items()}
 (scratch/'identity.json').write_text(json.dumps(identity,indent=2)+'\n');assert all(all(row.values()) for row in identity.values())
sys.exit(result)
