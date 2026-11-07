#!/usr/bin/env python3
"""Serial production contextual pickup mutations in an isolated snapshot."""
from pathlib import Path
import hashlib,json,shutil,sys,os
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'tests'))
import mutate
from item_pickup_mutants import ITEM_MUTANTS
scratch=root/'build/item-pickup/mutation';mutate.SCRATCH=str(scratch)
files=['tests/test_ios_touch_context.py','tests/ios/test_touch_context.cpp','tests/ios/test_touch_context_bridge.cpp','scripts/ios/run_bounded.py','platform/ios/game/TouchGameTarget.cpp']
files += [str(p.relative_to(root)) for p in (root/'platform/ios/game').glob('*.h')]
files += [str(p.relative_to(root)) for p in (root/'tools/x86recomp/src/runtime').rglob('*.h')]
def sync():
 for n in files:
  p=scratch/n;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/n,p)
 (scratch/'build').mkdir(exist_ok=True)
mutate.sync=sync;mutate.configure=lambda:None;mutate.build=lambda:(True,'Production wrapper compiled by focused tests')
mutate.env=lambda:dict(os.environ,REFROZEN_ROOT=str(scratch))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before={n:sha(root/n) for n in files}
original=mutate.run_test
count=0
def run(name,timeout):
 global count
 count+=1;code,output=original(name,timeout);(scratch/f'test-{count}.log').write_text(output);return code,output
mutate.run_test=run
sys.argv=[__file__,'--only',','.join(m['id'] for m in ITEM_MUTANTS),'--timeout','60','--tsv',str(scratch/'results.tsv')]
try:result=mutate.main()
finally:
 identity={n:dict(normal_unchanged=sha(root/n)==h,scratch_restored=sha(scratch/n)==h) for n,h in before.items()}
 (scratch/'identity.json').write_text(json.dumps(identity,indent=2)+'\n');assert all(all(v.values()) for v in identity.values())
sys.exit(result)
