#!/usr/bin/env python3
from pathlib import Path
import shutil,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'));import mutate
scratch=ROOT/'build/launcher-mutations';mutate.SCRATCH=str(scratch)
def sync():
 for rel in ['platform/ios/game/GameZipImport.h','platform/ios/game/LauncherUpload.h','tests/test_ios_launcher_zip.py','tests/test_ios_launcher_upload.py']:
  dst=scratch/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/rel,dst)
mutate.sync=sync
sys.argv=[__file__,'--only','IOS-ZIP1,IOS-ZIP2,IOS-ZIP3,IOS-LAN1,IOS-LAN2','--timeout','25','--tsv',str(scratch/'results.tsv')]
raise SystemExit(mutate.main())
