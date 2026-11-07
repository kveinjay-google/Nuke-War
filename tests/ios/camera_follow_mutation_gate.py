#!/usr/bin/env python3
"""Serial scratch mutations; preserve source identity and complete raw logs."""
from pathlib import Path
import hashlib,json,shutil,sys
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'tests'))
import mutate
from camera_follow_mutants import FOLLOW_MUTANTS
scratch=root/'build/camera-follow-mutation';mutate.SCRATCH=str(scratch)
files=['platform/ios/game/'+n for n in ['CameraFollow.h','CameraFollowModel.h','CameraFollow.cpp','TouchSelection.h','TouchControls.mm','TouchControlsModel.h','TouchJoystickModel.h']]
files+=['tests/test_ios_camera_follow.py','tests/test_ios_touch_event_origin.py']
def sync():
 for name in files:
  dest=scratch/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/name,dest)
mutate.sync=sync
original=mutate.env
mutate.env=lambda:dict(original(),REFROZEN_FOLLOW_SOURCE=str(scratch/'platform/ios/game'),REFROZEN_TOUCH_SOURCE=str(scratch/'platform/ios/game/TouchControls.mm'),REFROZEN_CONTROLS_SOURCE=str(scratch/'platform/ios/game'))
run_test=mutate.run_test
count=0
def run(name,timeout):
 global count
 count+=1;code,output=run_test(name,timeout);(scratch/f'test-{count}.log').write_text(output);return code,output
mutate.run_test=run
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before={n:sha(root/n) for n in files}
sys.argv=[__file__,'--only',','.join(m['id'] for m in FOLLOW_MUTANTS),'--timeout','50','--tsv',str(scratch/'results.tsv')]
try:result=mutate.main()
finally:
 identity={n:dict(normal_unchanged=sha(root/n)==h,scratch_restored=sha(scratch/n)==h) for n,h in before.items()}
 (scratch/'identity.json').write_text(json.dumps(identity,indent=2)+'\n');assert all(all(v.values()) for v in identity.values())
sys.exit(result)
