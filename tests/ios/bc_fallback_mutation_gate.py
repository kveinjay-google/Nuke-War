#!/usr/bin/env python3
"""Standard mutation gate: CPU vectors and actual GPU method recording sink."""
from pathlib import Path
import hashlib,json,shutil,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'));import mutate
scratch=ROOT/'build/bc-fallback-mutation';mutate.SCRATCH=str(scratch)
files=['tools/x86recomp/src/runtime/gfx/'+n for n in ['gpu_device.cpp','bc_decode.h','format.cpp','device.h']]+['tools/x86recomp/src/runtime/hlsl/hlsl.h','tests/test_ios_bc_decode.py','tests/test_ios_bc_upload.py','scripts/ios/run_bounded.py']
def sync():
 for name in files:
  dest=scratch/name.replace("tools/x86recomp/","x86recomp/",1);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,dest)
mutate.sync=sync
# Each focused test compiles the mutated production code, including format.cpp.
mutate.configure=lambda:None
mutate.build=lambda:(True,'Compiled by focused fixture')
original=mutate.env
mutate.env=lambda:dict(original(),REFROZEN_X86RECOMP=str(scratch/'x86recomp'))
original_run=mutate.run_test;counter=0
def run(name,timeout):
 global counter
 counter+=1;code,output=original_run(name,timeout);(scratch/f'test-{counter}.log').write_text(output);return code,output
mutate.run_test=run
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before={n:sha(ROOT/n) for n in files[:2]}
sys.argv=[__file__,'--only',','.join('IOS-BCF'+str(i) for i in range(1,7)),'--timeout','30','--tsv',str(scratch/'results.tsv')]
try:result=mutate.main()
finally:
 identity={n:{'normal_unchanged':sha(ROOT/n)==v,'scratch_restored':sha(scratch/n.replace("tools/x86recomp/","x86recomp/",1))==v} for n,v in before.items()}
 (scratch/'identity.json').write_text(json.dumps(identity,indent=2)+'\n');assert all(all(row.values()) for row in identity.values())
sys.exit(result)
