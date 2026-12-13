#!/usr/bin/env python3
"""Serial, bounded telemetry/input/preference gate without rebuilding the game."""
from pathlib import Path
import hashlib, json, shutil, sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'))
import mutate
scratch=ROOT/'build/runtime-settings-mutation'
mutate.SCRATCH=str(scratch)
files=['platform/ios/game/PerformanceStats.h','platform/ios/game/ProcessStats.h',
       'platform/ios/game/TouchJoystickModel.h','tests/test_ios_touch_joystick.py','tests/test_ios_touch_palette.py',
       'platform/ios/game/TouchControls.mm','platform/ios/game/TouchControlsModel.h',
       'tests/test_ios_runtime_settings.py','tests/test_ios_touch_chain.py',
       'tests/test_ios_touch_persistence.py',
       'tools/x86recomp/src/runtime/hle/native_runtime_options.h',
       'tools/x86recomp/src/runtime/hle/user32_window.cpp']
files += ['platform/ios/game/'+name for name in ('PortraitLayout.h','CameraGesturePreferences.h','SkillGesturePreferences.h')]
files += ['tests/ios/touch_chain.cpp.in','scripts/ios/run_bounded.py']
def target(name):return scratch/name.replace('tools/x86recomp/','x86recomp/',1)
files += [name for name in ['platform/ios/game/HudPresentation.h', 'platform/ios/game/CommandPopupModel.h', 'platform/ios/game/CameraFollow.h', 'tools/x86recomp/src/runtime/hle/native_runtime_options.h'] if name not in files]

def sync():
    shutil.copytree(ROOT/'tools/x86recomp/src',scratch/'x86recomp/src',dirs_exist_ok=True)
    for name in files:
        dest=target(name);dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(ROOT/name,dest)
mutate.sync=sync
mutate.configure=lambda:None
mutate.build=lambda:(True,'Focused tests compile production code with bounded timeouts')
original_env=mutate.env
mutate.env=lambda:dict(original_env(),REFROZEN_X86RECOMP=str(scratch/'x86recomp'),
    REFROZEN_TOUCH_SOURCE=str(scratch/'platform/ios/game/TouchControls.mm'),
    REFROZEN_CONTROLS_SOURCE=str(scratch/'platform/ios/game'))
original_run=mutate.run_test
count=0
def run(name,timeout):
    global count
    count+=1
    code,output=original_run(name,timeout)
    (scratch/f'test-{count}.log').write_text(output)
    return code,output
mutate.run_test=run
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before={name:sha(ROOT/name) for name in files}
sys.argv=[__file__,'--only',','.join(['IOS-RTS'+str(i) for i in range(1,10)]+['IOS-PS1','IOS-PS2','IOS-SP1','IOS-SP2']+['IOS-CAT'+str(i) for i in range(1,6)]),
          '--timeout','45','--tsv',str(scratch/'results.tsv')]
try:result=mutate.main()
finally:
    identity={n:{'normal_unchanged':sha(ROOT/n)==h,'scratch_restored':sha(target(n))==h} for n,h in before.items()}
    (scratch/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
    assert all(all(v.values()) for v in identity.values())
sys.exit(result)
