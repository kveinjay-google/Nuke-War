#!/usr/bin/env python3
"""Bounded serial fault injection; scratch copy only, with identity receipts."""
from pathlib import Path
import hashlib,json,shutil,sys
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'tests'))
import mutate
from command_popup_mutants import POPUP_MUTANTS
scratch=root/'build/command-popup-mutation';mutate.SCRATCH=str(scratch)
files=['platform/ios/game/'+n for n in ['ControlGroups.h','CommandPopupModel.h','CommandPopup.h','CommandPopup.cpp','CommandPopupRoof.h','InventoryTouchModel.h','CameraFollow.h','PopupIdle.h']]+['tests/test_ios_command_popup.py','tests/ios/command_popup.cpp','tests/ios/command_popup_bridge.cpp','tests/ios/command_popup_fixture.h','tests/ios/inventory_fixture.h','tests/ios/command_popup_runtime.cpp.in','scripts/ios/run_bounded.py']
files+=['platform/ios/game/HeroSkillModel.h']
files+=['tools/x86recomp/src/runtime/'+n for n in ['ctx.h','x87.h','hle/user32_window.cpp','hle/native_command_event.h','hle/native_touch_event.h','hle/user32_window.h','hle/input_state.h']]
files += [str(p.relative_to(root)) for p in (root/'tools/ios-media/include/SDL3').glob('*.h')]

files += [name for name in ['platform/ios/game/HudPresentation.h', 'platform/ios/game/CommandPopupModel.h', 'platform/ios/game/CameraFollow.h', 'tools/x86recomp/src/runtime/hle/native_runtime_options.h'] if name not in files]

def sync():
    for name in files:
        dest=scratch/name.replace('tools/x86recomp/','x86recomp/',1);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/name,dest)
mutate.sync=sync;mutate.configure=lambda:None;mutate.build=lambda:(True,'Production bridge compiled by the focused test')
original=mutate.env;mutate.env=lambda:dict(original(),REFROZEN_POPUP_SOURCE=str(scratch/'platform/ios/game'),REFROZEN_ROOT=str(scratch))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before={name:sha(root/name) for name in files}
sys.argv=[__file__,'--only',','.join(m['id'] for m in POPUP_MUTANTS),'--timeout','50','--tsv',str(scratch/'results.tsv')]
try:result=mutate.main()
finally:
    identity={n:{'normal_unchanged':sha(root/n)==h,'scratch_restored':sha(scratch/n.replace('tools/x86recomp/','x86recomp/',1))==h} for n,h in before.items()}
    (scratch/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
    assert all(all(v.values()) for v in identity.values())
sys.exit(result)
