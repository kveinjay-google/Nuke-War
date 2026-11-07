#!/usr/bin/env python3
from pathlib import Path
import shutil,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'));import mutate
scratch=ROOT/'build/touch-context-mutation';mutate.SCRATCH=str(scratch)
def sync():
 for relative in ['platform/ios/game/TouchContext.h','platform/ios/game/TouchSelection.h','platform/ios/game/TouchGameTarget.cpp','tests/test_ios_touch_context.py']:
  dest=scratch/relative;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/relative,dest)
mutate.sync=sync
sys.argv=[__file__,'--only','IOS-CTX1,IOS-CTX2,IOS-CTX3,IOS-CTX4,IOS-CTX5,IOS-CTX6,IOS-CTX7,IOS-CTX8,IOS-CTX9,IOS-CTX10','--timeout','30','--tsv',str(scratch/'results.tsv')]
sys.exit(mutate.main())
