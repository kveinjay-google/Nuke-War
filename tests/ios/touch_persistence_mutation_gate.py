#!/usr/bin/env python3
"""Standard bounded gate for actual Foundation persistence; no device."""
from pathlib import Path
import hashlib,json,shutil,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'));import mutate
scratch=ROOT/'build/touch-persistence-mutation';mutate.SCRATCH=str(scratch)
files=['platform/ios/game/TouchControls.mm','platform/ios/game/TouchControlsModel.h','tests/test_ios_touch_persistence.py','scripts/ios/run_bounded.py','tools/x86recomp/src/runtime/hle/native_runtime_options.h']
files += [name for name in ['platform/ios/game/HudPresentation.h', 'platform/ios/game/CommandPopupModel.h', 'platform/ios/game/CameraFollow.h', 'tools/x86recomp/src/runtime/hle/native_runtime_options.h'] if name not in files]
files += ['platform/ios/game/CameraGesturePreferences.h','platform/ios/game/SkillGesturePreferences.h','platform/ios/game/PortraitLayout.h','tests/test_ios_touch_preferences_validation.py']

def sync():
 for name in files:
  dest=scratch/name.replace("tools/x86recomp/","x86recomp/",1);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,dest)
mutate.sync=sync
original=mutate.env
mutate.env=lambda:dict(original(),REFROZEN_TOUCH_SOURCE=str(scratch/files[0]),REFROZEN_X86RECOMP=str(scratch/'x86recomp'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before=sha(ROOT/files[0])
sys.argv=[__file__,'--only','IOS-PS1,IOS-PS2,IOS-JS1,IOS-JS2,IOS-JS3,IOS-JS4,IOS-JS5','--timeout','30','--tsv',str(scratch/'results.tsv')]
try:result=mutate.main()
finally:
 identity={'normal_unchanged':sha(ROOT/files[0])==before,'scratch_restored':sha(scratch/files[0])==before}
 (scratch/'identity.json').write_text(json.dumps(identity,indent=2)+'\n');assert all(identity.values())
sys.exit(result)
