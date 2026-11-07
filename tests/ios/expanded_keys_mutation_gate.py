#!/usr/bin/env python3
"""Run custom-key Foundation mutation cases through the standard coordinator."""
from pathlib import Path
import hashlib,json,shutil,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'))
import mutate
from expanded_keys_mutants import EXPANDED_KEY_HOST_MUTANTS
scratch=ROOT/'build/expanded-keys-mutation';mutate.SCRATCH=str(scratch)
files=['platform/ios/game/TouchControls.mm','platform/ios/game/TouchControlsModel.h',
 'platform/ios/game/CameraFollow.h','tests/test_ios_touch_preferences_validation.py',
 'tests/test_ios_touch_persistence.py','scripts/ios/run_bounded.py',
 'tools/x86recomp/src/runtime/hle/native_runtime_options.h']
files += [name for name in ['platform/ios/game/HudPresentation.h', 'platform/ios/game/CommandPopupModel.h', 'platform/ios/game/CameraFollow.h', 'tools/x86recomp/src/runtime/hle/native_runtime_options.h'] if name not in files]

def sync():
 for name in files:
  dest=scratch/name.replace('tools/x86recomp/','x86recomp/',1)
  dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,dest)
mutate.sync=sync
original=mutate.env
mutate.env=lambda:dict(original(),REFROZEN_TOUCH_SOURCE=str(scratch/files[0]),REFROZEN_X86RECOMP=str(scratch/'x86recomp'))
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
before={name:sha(ROOT/name) for name in files}
sys.argv=[__file__,'--only',','.join(m['id'] for m in EXPANDED_KEY_HOST_MUTANTS),'--timeout','45','--tsv',str(scratch/'results.tsv')]
try:result=mutate.main()
finally:
 identity={name:dict(production_unchanged=sha(ROOT/name)==value,
  scratch_restored=sha(scratch/name.replace('tools/x86recomp/','x86recomp/',1))==value)
  for name,value in before.items()}
 (scratch/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
 assert all(v['production_unchanged'] and v['scratch_restored'] for v in identity.values())
sys.exit(result)
