#!/usr/bin/env python3
"""Standard coordinator focused on the independent native controls model."""
from pathlib import Path
import sys,shutil,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'))
import mutate
scratch=ROOT/'build/touch-controls-mutation'
mutate.SCRATCH=str(scratch)
def sync():
    (scratch/'platform/ios/game').mkdir(parents=True,exist_ok=True)
    shutil.copy2(ROOT/'platform/ios/game/TouchControlsModel.h',scratch/'platform/ios/game/TouchControlsModel.h')
    shutil.copy2(ROOT/'platform/ios/game/DisplayPolicy.h',scratch/'platform/ios/game/DisplayPolicy.h')
    shutil.copy2(ROOT/'platform/ios/game/CameraFollow.h',scratch/'platform/ios/game/CameraFollow.h')
    for name in ['HudPresentation.h','CommandPopupModel.h']:
        shutil.copy2(ROOT/'platform/ios/game'/name,scratch/'platform/ios/game'/name)
    shutil.copy2(ROOT/'platform/ios/game/TouchControls.mm',scratch/'platform/ios/game/TouchControls.mm')
    (scratch/'tests').mkdir(exist_ok=True)
    shutil.copy2(ROOT/'tests/test_ios_touch_controls.py',scratch/'tests/test_ios_touch_controls.py')
    shutil.copy2(ROOT/'tests/test_ios_touch_preferences_validation.py',scratch/'tests/test_ios_touch_preferences_validation.py')
mutate.sync=sync
original_env=mutate.env
mutate.env=lambda:dict(original_env(),REFROZEN_CONTROLS_SOURCE=str(scratch/'platform/ios/game'),REFROZEN_TOUCH_SOURCE=str(scratch/'platform/ios/game/TouchControls.mm'))
original_run=mutate.run_test
counter=0
def run(name,timeout):
    global counter
    counter+=1;code,output=original_run(name,timeout)
    (scratch/f'test-{counter}.log').write_text(output)
    # Keep raw test output. TC4/5 now hit an earlier assertion of the same
    # invariant: shared Ctrl ownership / mirrored layout roundtrip. Accept only
    # the explicitly cataloged exact FAIL lines, including their older checks.
    planted=(scratch/'platform/ios/game/TouchControlsModel.h').read_text()
    failures=set(output.splitlines())
    for mutant in mutate.MUTANTS:
        alternatives=mutant.get('expect_any', [])
        if alternatives and planted.count(mutant['new']) == 1 and mutant['old'] not in planted:
            matched=next((label for label in alternatives if 'FAIL '+label in failures), None)
            if matched is not None:
                mutant['expect']=matched
    return code,output
mutate.run_test=run
sys.argv=[__file__,'--only','IOS-TC1,IOS-TC2,IOS-TC3,IOS-TC4,IOS-TC5,IOS-TC6,IOS-TC7,IOS-TC8,IOS-TC9,IOS-TC10,IOS-TC11,IOS-TC12,IOS-TC13,IOS-TC14,IOS-TC15,IOS-TC16,IOS-TC17,IOS-TC18,IOS-TC19,IOS-TC20,IOS-TC21,IOS-TC22,IOS-TC23,IOS-TP1,IOS-TP2','--timeout','30','--tsv',str(scratch/'results.tsv')]
model=ROOT/'platform/ios/game/TouchControlsModel.h'
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
before=sha(model)
ui=ROOT/'platform/ios/game/TouchControls.mm'
ui_before=sha(ui)
try:
    result=mutate.main()
finally:
    identity={"normal_model_sha256":before,"normal_model_unchanged":sha(model)==before,
              "scratch_model_restored":sha(scratch/'platform/ios/game/TouchControlsModel.h')==before,
              "normal_ui_unchanged":sha(ui)==ui_before,
              "scratch_ui_restored":sha(scratch/'platform/ios/game/TouchControls.mm')==ui_before}
    (scratch/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
    assert all(identity[key] for key in ('normal_model_unchanged','scratch_model_restored','normal_ui_unchanged','scratch_ui_restored'))
# Preserve coordinator status, including KILLED-OTHER; do not relabel it KILLED.
sys.exit(result)
