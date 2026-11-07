#!/usr/bin/env python3
"""Standard isolated mutation coordinator for read-only mode guard."""
from pathlib import Path
import hashlib,json,shutil,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'));import mutate
scratch=ROOT/'build/touch-mode-mutation';mutate.SCRATCH=str(scratch)
sources=['platform/ios/game/'+n for n in ['TouchSelection.h','TouchControls.mm']]+['tests/test_ios_touch_mode.py']
def sync():
 for relative in sources:
  dest=scratch/relative;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/relative,dest)
mutate.sync=sync
original=mutate.run_test;counter=0
def run(name,timeout):
 global counter
 counter+=1;code,output=original(name,timeout);(scratch/f'test-{counter}.log').write_text(output);return code,output
mutate.run_test=run
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before={p:sha(ROOT/p) for p in sources}
sys.argv=[__file__,'--only','IOS-TM1,IOS-TM2,IOS-TM3,IOS-TM4','--timeout','30','--tsv',str(scratch/'results.tsv')]
try:result=mutate.main()
finally:
 identity={p:{'sha256':digest,'normal_unchanged':sha(ROOT/p)==digest,'scratch_restored':sha(scratch/p)==digest} for p,digest in before.items()}
 (scratch/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
 assert all(v['normal_unchanged'] and v['scratch_restored'] for v in identity.values())
sys.exit(result)
