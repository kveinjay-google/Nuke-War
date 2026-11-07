#!/usr/bin/env python3
"""Use the standard mutation coordinator with a focused source-extraction build.
Each test compiles the production handler cases against pinned real SDL. Full
runtime compilation is unnecessary; the coordinator's catalog, baseline,
replace-once, restoration, classification and TSV logic remain unchanged.
"""
from pathlib import Path
import importlib.util, sys, shutil
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'))
import mutate
scratch=ROOT/'build/touch-mutation'
mutate.SCRATCH=str(scratch)
def sync():
    shutil.copytree(ROOT/'tools/x86recomp/src',scratch/'x86recomp/src',dirs_exist_ok=True)
    (scratch/'tests').mkdir(parents=True,exist_ok=True)
    shutil.copy2(ROOT/'tests/test_ios_touch_chain.py',scratch/'tests/test_ios_touch_chain.py')
mutate.sync=sync
mutate.configure=lambda: None
mutate.build=lambda: (True,'Handlers are compiled inside each real SDL fixture run')
original_run=mutate.run_test
counter=0
def run(name,timeout):
    global counter
    counter+=1
    code,output=original_run(name,timeout)
    (scratch/f'test-{counter}.log').write_text(output)
    return code,output
mutate.run_test=run
sys.argv=[__file__,'--only','IOS-T1,IOS-T2,IOS-T3,IOS-T4,IOS-T5,IOS-T6','--timeout','30','--tsv',str(scratch/'results.tsv')]
sys.exit(mutate.main())
