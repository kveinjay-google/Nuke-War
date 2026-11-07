#!/usr/bin/env python3
"""Focused name migration and resource rally faults; isolated source snapshots."""
from pathlib import Path
import hashlib,json,shutil,sys
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'tests'))
import mutate
scratch=root/'build/player-rally-mutation';mutate.SCRATCH=str(scratch)
files=['src/main.cpp','tests/test_ios_player_name.py','tests/test_ios_touch_context.py','tests/ios/test_touch_context.cpp','tests/ios/test_touch_context_bridge.cpp','scripts/ios/run_bounded.py']
files += [str(p.relative_to(root)) for p in (root/'platform/ios/game').glob('*.h')]
files += ['platform/ios/game/TouchGameTarget.cpp']
files += [str(p.relative_to(root)) for p in (root/'tools/x86recomp/src/runtime').rglob('*.h')]
def target(n):return scratch/n
# Both focused tests use the ordinary tools/x86recomp path under REFROZEN_ROOT.
def sync():
 for n in files:
  p=target(n);p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/n,p)
 (scratch/'build').mkdir(exist_ok=True)
mutate.sync=sync;mutate.configure=lambda:None;mutate.build=lambda:(True,'Focused production tests compile each mutation')
mutate.env=lambda:dict(__import__('os').environ,REFROZEN_ROOT=str(scratch))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before={n:sha(root/n) for n in files}
sys.argv=[__file__,'--only',','.join(['IOS-RALLY'+str(i) for i in range(1,4)]+['IOS-NAME'+str(i) for i in range(1,5)]),'--timeout','60','--tsv',str(scratch/'results.tsv')]
try:result=mutate.main()
finally:
 identity={n:dict(normal_unchanged=sha(root/n)==h,scratch_restored=sha(target(n))==h) for n,h in before.items()}
 (scratch/'identity.json').write_text(json.dumps(identity,indent=2)+'\n');assert all(all(v.values()) for v in identity.values())
sys.exit(result)
