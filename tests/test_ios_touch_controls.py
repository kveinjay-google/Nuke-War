#!/usr/bin/env python3
"""Pure native-control gesture/geometry tests; no UI, guest or device launched."""
from pathlib import Path
import os, subprocess, sys
ROOT=Path(os.environ.get('REFROZEN_ROOT',Path(__file__).resolve().parents[1]))
scratch_x86=os.environ.get('REFROZEN_X86RECOMP')
model_default=Path(scratch_x86).parent/'platform/ios/game' if scratch_x86 else ROOT/'platform/ios/game'
SOURCE=Path(os.environ.get('REFROZEN_CONTROLS_SOURCE',model_default))
OUT=ROOT/'build/touch-controls-tests';OUT.mkdir(exist_ok=True)
compile=['xcrun','clang++','-std=c++20','-O2','-flto','-Wl,-mllvm,-threads=1','-Wall','-Wextra','-Werror','-I'+str(SOURCE),str(ROOT/'tests/ios/test_touch_controls_model.cpp'),'-o',str(OUT/'model')]
r=subprocess.run(compile,capture_output=True,text=True,timeout=30);print(r.stdout+r.stderr)
if r.returncode:sys.exit(r.returncode)
r=subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(OUT/'model')],capture_output=True,text=True,timeout=15)
print(r.stdout+r.stderr);sys.exit(r.returncode)
