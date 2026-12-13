#!/usr/bin/env python3
"""Foundation preference checks, optimized and bounded; never starts the game."""
from pathlib import Path
import os, subprocess, sys
root=Path(os.environ.get('REFROZEN_ROOT',Path(__file__).resolve().parents[1]))
source=Path(os.environ.get('REFROZEN_TOUCH_SOURCE',root/'platform/ios/game'))
out=root/'build/skill-gesture-tests';out.mkdir(parents=True,exist_ok=True)
subprocess.run(['xcrun','clang++','-std=c++20','-fobjc-arc','-O2','-flto','-Wall','-Wextra','-Werror','-framework','Foundation','-I'+str(source),str(root/'tests/ios/skill_gesture_preferences.mm'),'-o',str(out/'preferences')],check=True,timeout=30)
subprocess.run([sys.executable,'-I',str(root/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'preferences')],check=True,timeout=20)
