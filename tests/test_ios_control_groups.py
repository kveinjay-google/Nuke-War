#!/usr/bin/env python3
"""O2 tests of pinned TFT control-group observation; no proprietary inputs."""
from pathlib import Path
import os,subprocess,sys
ROOT=Path(os.environ.get('REFROZEN_ROOT',Path(__file__).resolve().parents[1]))
scratch=os.environ.get('REFROZEN_X86RECOMP')
SOURCE=Path(os.environ.get('REFROZEN_TOUCH_SOURCE',Path(scratch).parent/'platform/ios/game' if scratch else ROOT/'platform/ios/game'))
OUT=ROOT/'build/control-group-tests';OUT.mkdir(exist_ok=True)
cmd=['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Werror','-I'+str(SOURCE),str(ROOT/'tests/ios/test_control_groups.cpp'),'-o',str(OUT/'groups')]
r=subprocess.run(cmd,capture_output=True,text=True,timeout=30);print(r.stdout+r.stderr)
if r.returncode:sys.exit(r.returncode)
r=subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(OUT/'groups')],capture_output=True,text=True,timeout=15);print(r.stdout+r.stderr);sys.exit(r.returncode)
