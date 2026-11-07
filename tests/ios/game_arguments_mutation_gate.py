#!/usr/bin/env python3
"""Focused standard mutation coordinator for iOS guest argument construction."""
from pathlib import Path
import sys, shutil
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'))
import mutate
scratch=ROOT/'build/game-arguments-mutation'
mutate.SCRATCH=str(scratch)
def sync():
    destination=scratch/'platform/ios/game'
    destination.mkdir(parents=True,exist_ok=True)
    shutil.copy2(ROOT/'platform/ios/game/GameArguments.h',destination/'GameArguments.h')
    (scratch/'tests/ios').mkdir(parents=True,exist_ok=True)
    shutil.copy2(ROOT/'tests/test_ios_game_arguments.py',scratch/'tests/test_ios_game_arguments.py')
    shutil.copy2(ROOT/'tests/ios/test_game_arguments.cpp',scratch/'tests/ios/test_game_arguments.cpp')
mutate.sync=sync
mutate.configure=lambda: None
mutate.build=lambda: (True,'Header compiled by argument test')
original_env=mutate.env
mutate.env=lambda:dict(original_env(),REFROZEN_ARGUMENTS_ROOT=str(scratch))
sys.argv=[__file__,'--only','IOS-GA1,IOS-GA2','--timeout','30','--tsv',str(scratch/'results.tsv')]
sys.exit(mutate.main())
