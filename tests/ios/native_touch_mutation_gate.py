#!/usr/bin/env python3
"""Serial standard mutation gate for native touch event/message transport."""
from pathlib import Path
import hashlib,json,shutil,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'));import mutate
scratch=ROOT/'build/native-touch-mutation';mutate.SCRATCH=str(scratch)
files=['tools/x86recomp/src/runtime/hle/native_message_exports.h','tools/x86recomp/src/runtime/hle/native_touch_dispatch.h','tools/x86recomp/src/runtime/process.cpp','tools/x86recomp/src/runtime/runtime.h','tests/ios/test_native_message_exports.cpp','tests/test_ios_native_message_exports.py','tests/test_ios_native_touch_callback.py','tools/x86recomp/src/runtime/hle/native_touch_event.h','tools/x86recomp/src/runtime/hle/user32_window.cpp','tools/x86recomp/src/runtime/hle/touch_pointer.h','tools/x86recomp/src/runtime/hle/input_state.h','platform/ios/game/TouchControls.mm','platform/ios/game/TouchControlsModel.h','tests/ios/test_native_touch_event.cpp','tests/test_ios_native_touch_event.py','tests/test_ios_native_touch_message.py','tests/test_ios_touch_chain.py','tests/test_ios_touch_event_origin.py']
files.append('platform/ios/game/TouchJoystickModel.h')
files.append('platform/ios/game/CameraFollow.h')
def sync():
 shutil.copytree(ROOT/"tools/x86recomp/src",scratch/"x86recomp/src",dirs_exist_ok=True)
 for name in files:
  dest=scratch/name.replace('tools/x86recomp/','x86recomp/',1);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,dest)
mutate.sync=sync;mutate.configure=lambda:None;mutate.build=lambda:(True,'Focused test compiles production source')
original_env=mutate.env
mutate.env=lambda:dict(original_env(),REFROZEN_X86RECOMP=str(scratch/'x86recomp'),REFROZEN_TOUCH_SOURCE=str(scratch/'platform/ios/game/TouchControls.mm'),REFROZEN_CONTROLS_SOURCE=str(scratch/'platform/ios/game'))
original_run=mutate.run_test;count=0
def run(name,timeout):
 global count
 count+=1;code,output=original_run(name,timeout);(scratch/f'test-{count}.log').write_text(output);return code,output
mutate.run_test=run
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();before={n:sha(ROOT/n) for n in files}
sys.argv=[__file__,'--only',','.join(['IOS-NTE'+str(i) for i in range(1,9)]+['IOS-TO3','IOS-T1','IOS-T2','IOS-T3','IOS-T4']+['IOS-NMX'+str(i) for i in range(1,6)]+['IOS-NCB'+str(i) for i in range(1,5)]+['IOS-NMW'+str(i) for i in range(1,4)]),'--timeout','60','--tsv',str(scratch/'results.tsv')]
try:result=mutate.main()
finally:
 identity={n:dict(normal_unchanged=sha(ROOT/n)==v,scratch_restored=sha(scratch/n.replace('tools/x86recomp/','x86recomp/',1))==v) for n,v in before.items()}
 (scratch/'identity.json').write_text(json.dumps(identity,indent=2)+'\n');assert all(all(v.values()) for v in identity.values())
sys.exit(result)
