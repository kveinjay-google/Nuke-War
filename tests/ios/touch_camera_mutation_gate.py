#!/usr/bin/env python3
"""Focused serial camera transport/joystick gate; production files stay intact."""
from pathlib import Path
import hashlib, json, shutil, sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tests'))
import mutate
scratch = ROOT / 'build/touch-camera-mutation'
mutate.SCRATCH = str(scratch)
files = ['platform/ios/game/' + name for name in
         ['TouchControls.mm', 'TouchControlsModel.h', 'TouchJoystickModel.h']]
files += ['tests/test_ios_touch_event_origin.py', 'tests/test_ios_touch_joystick.py']
def sync():
    for name in files:
        dest = scratch / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / name, dest)
mutate.sync = sync
files.append('platform/ios/game/CameraFollow.h')
original_env = mutate.env
mutate.env = lambda: dict(original_env(),
    REFROZEN_TOUCH_SOURCE=str(scratch / 'platform/ios/game/TouchControls.mm'),
    REFROZEN_CONTROLS_SOURCE=str(scratch / 'platform/ios/game'))
original_run = mutate.run_test
count = 0
def run(name, timeout):
    global count
    count += 1
    code, output = original_run(name, timeout)
    (scratch / f'test-{count}.log').write_text(output)
    return code, output
mutate.run_test = run
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
before = {name: sha(ROOT / name) for name in files}
sys.argv = [__file__, '--only', 'IOS-CAM1,IOS-CAM2,IOS-CAT1,IOS-CAT2,IOS-CAT3,IOS-TO3,IOS-ZOOM1,IOS-ZOOM2',
            '--timeout', '45', '--tsv', str(scratch / 'results.tsv')]
try:
    result = mutate.main()
finally:
    identity = {n: dict(normal_unchanged=sha(ROOT / n) == value,
                       scratch_restored=sha(scratch / n) == value)
                for n, value in before.items()}
    (scratch / 'identity.json').write_text(json.dumps(identity, indent=2) + '\n')
    assert all(all(v.values()) for v in identity.values())
sys.exit(result)
