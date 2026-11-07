#!/usr/bin/env python3
"""Standard mutation coordinator; configuration only, no build/device work."""
from pathlib import Path
import hashlib,json,shutil,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'));import mutate
scratch=ROOT/'build/build-settings-mutation';mutate.SCRATCH=str(scratch)
files=['scripts/ios/build_settings.py','tests/test_ios_build_settings.py','scripts/ios/build_game.sh']
def sync():
 for name in files:
  dest=scratch/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,dest)
mutate.sync=sync
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=ROOT/files[0];before=sha(source)
sys.argv=[__file__,'--only','IOS-BC1,IOS-BC2,IOS-BC3','--timeout','15','--tsv',str(scratch/'results.tsv')]
try:result=mutate.main()
finally:
 identity={'normal_unchanged':sha(source)==before,'scratch_restored':sha(scratch/files[0])==before}
 (scratch/'identity.json').write_text(json.dumps(identity,indent=2)+'\n');assert all(identity.values())
sys.exit(result)
