#!/usr/bin/env python3
"""Explicit simulator-only standard mutation gate for actual UIKit completion."""
from pathlib import Path
import argparse,hashlib,json,shutil,sys
ROOT=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser();p.add_argument('--simulator',required=True);a=p.parse_args()
sys.path.insert(0,str(ROOT/'tests'));import mutate
scratch=ROOT/'build/game-import-ui-mutation';mutate.SCRATCH=str(scratch)
sources=['platform/ios/game/'+n for n in ['Diagnostics.mm','Diagnostics.h','DiagnosticLogStore.h','GameMapImport.h','LanSettingsPanel.h','LanSettings.h','LauncherPages.inc','GameZipImport.h','LauncherUpload.h','GameImportUI.mm','GameImportUI.h','GameImportRecovery.h','GameDataPrepare.h','GameDataMaps.h','GameDataTransaction.h','GameDataValidation.h','GameDataImport.h']]+['tests/test_ios_game_import_ui.py','tests/test_ios_game_data_validation.py','tests/ios/import-ui/Harness.mm','platform/ios/game/LauncherArt/frozen-citadel.png']
sources += [str(p.relative_to(ROOT)) for p in (ROOT/'platform/ios/game/LauncherLegal').iterdir() if p.is_file()]
def sync():
 for relative in sources:
  dest=scratch/relative;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/relative,dest)
mutate.sync=sync
base_env=mutate.env;mutate.env=lambda:dict(base_env(),REFROZEN_TEST_SIMULATOR=a.simulator)
run_test=mutate.run_test;counter=0
def run(name,timeout):
 global counter
 counter+=1;code,output=run_test(name,timeout);(scratch/f'test-{counter}.log').write_text(output);return code,output
mutate.run_test=run
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=ROOT/'platform/ios/game/GameImportUI.mm';before=sha(source)
sys.argv=[__file__,'--only','IOS-GUI1,IOS-GUI2,IOS-GUI3,IOS-RC4,IOS-LP1,IOS-LP2,IOS-LP3,IOS-LP4','--timeout','60','--tsv',str(scratch/'results.tsv')]
try:result=mutate.main()
finally:
 identity={'normal_sha256':before,'normal_unchanged':sha(source)==before,'scratch_restored':sha(scratch/'platform/ios/game/GameImportUI.mm')==before}
 (scratch/'identity.json').write_text(json.dumps(identity,indent=2)+'\n');assert identity['normal_unchanged'] and identity['scratch_restored']
sys.exit(result)
