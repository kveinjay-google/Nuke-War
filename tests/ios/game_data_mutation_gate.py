#!/usr/bin/env python3
"""Use the standard mutation coordinator on the isolated game-data validator."""
from pathlib import Path
import hashlib
import json
import shutil
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'))
import mutate
scratch=ROOT/'build/game-data-mutation'
mutate.SCRATCH=str(scratch)
header=ROOT/'platform/ios/game/GameDataValidation.h'
relative=header.relative_to(ROOT)
def sync():
    (scratch/relative.parent).mkdir(parents=True,exist_ok=True)
    shutil.copy2(header,scratch/relative)
    (scratch/'tests').mkdir(exist_ok=True)
    for name in ['test_ios_game_data_validation.py','test_ios_game_data_bridge.py','test_ios_game_data_import.py','test_ios_game_data_prepare.py','test_ios_game_data_transaction.py']:
        shutil.copy2(ROOT/'tests'/name,scratch/'tests'/name)
    for source in ['Entry.mm','GameDataImport.h','GameDataPrepare.h','GameDataMaps.h','GameDataTransaction.h']:
        shutil.copy2(ROOT/'platform/ios/game'/source,scratch/'platform/ios/game'/source)
mutate.sync=sync
original_env=mutate.env
mutate.env=lambda:dict(original_env(),REFROZEN_GAME_DATA_INCLUDE=str(scratch/relative.parent),REFROZEN_GAME_ENTRY=str(scratch/'platform/ios/game/Entry.mm'))
original_run=mutate.run_test
counter=0
def run(name,timeout):
    global counter
    counter+=1
    code,output=original_run(name,timeout)
    (scratch/f'test-{counter}.log').write_text(output)
    return code,output
mutate.run_test=run
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
entry=ROOT/'platform/ios/game/Entry.mm'
before=sha(header)
entry_before=sha(entry)
import_header=ROOT/'platform/ios/game/GameDataImport.h'
import_before=sha(import_header)
prepare_header=ROOT/'platform/ios/game/GameDataPrepare.h'
prepare_before=sha(prepare_header)
additional_headers={n:sha(ROOT/'platform/ios/game'/n) for n in ['GameDataMaps.h','GameDataTransaction.h']}
sys.argv=[__file__,'--only','IOS-GD1,IOS-GD2,IOS-GD3,IOS-GD4,IOS-GD5,IOS-GI1,IOS-GI2,IOS-GI3,IOS-GI4,IOS-GI5,IOS-GP1,IOS-GP3,IOS-GP4,IOS-GT1,IOS-GT2,IOS-GT3,IOS-GM1,IOS-GM2,IOS-GM3','--timeout','30','--tsv',str(scratch/'results.tsv')]
try:
    result=mutate.main()
finally:
    identity={'normal_header_sha256':before,'normal_header_unchanged':sha(header)==before,
              'scratch_header_restored':sha(scratch/relative)==before,
              'entry_unchanged':sha(entry)==entry_before,
              'scratch_entry_restored':sha(scratch/'platform/ios/game/Entry.mm')==entry_before,
              'import_header_unchanged':sha(import_header)==import_before,
              'scratch_import_restored':sha(scratch/'platform/ios/game/GameDataImport.h')==import_before,
              'prepare_header_unchanged':sha(prepare_header)==prepare_before,
              'scratch_prepare_restored':sha(scratch/'platform/ios/game/GameDataPrepare.h')==prepare_before}
    for name,expected in additional_headers.items():
        identity[name+'_normal_unchanged']=sha(ROOT/'platform/ios/game'/name)==expected
        identity[name+'_scratch_restored']=sha(scratch/'platform/ios/game'/name)==expected
    (scratch/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
    assert all(value for key,value in identity.items() if key!='normal_header_sha256')
sys.exit(result)
