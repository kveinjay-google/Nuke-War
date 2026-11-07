#!/usr/bin/env python3
"""Standard mutation coordinator for Foundation recovery listing; no device."""
from pathlib import Path
import hashlib,json,shutil,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'));import mutate
scratch=ROOT/'build/import-recovery-mutation';mutate.SCRATCH=str(scratch)
files=['platform/ios/game/GameImportRecovery.h','tests/test_ios_import_recovery.py','scripts/ios/run_bounded.py']
def sync():
 for name in files:
  dest=scratch/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,dest)
mutate.sync=sync
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=ROOT/files[0];before=sha(source)
sys.argv=[__file__,'--only','IOS-RC1,IOS-RC2,IOS-RC3','--timeout','20','--tsv',str(scratch/'results.tsv')]
try:result=mutate.main()
finally:
 identity={'normal_unchanged':sha(source)==before,'scratch_restored':sha(scratch/files[0])==before}
 (scratch/'identity.json').write_text(json.dumps(identity,indent=2)+'\n');assert all(identity.values())
sys.exit(result)
