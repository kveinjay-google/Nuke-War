#!/usr/bin/env python3
from pathlib import Path
import os,subprocess,sys
root=Path(os.environ.get('REFROZEN_ROOT',Path(__file__).resolve().parents[1]))
source=Path(os.environ.get('REFROZEN_TOUCH_SOURCE',root/'platform/ios/game'))
out=root/'build/command-presentation-tests';out.mkdir(parents=True,exist_ok=True)
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Werror','-fsanitize=address,undefined','-fno-sanitize-recover=all','-I'+str(source),str(root/'tests/ios/command_presentation.cpp'),'-o',str(out/'model')],check=True,timeout=45)
subprocess.run([sys.executable,'-I',str(root/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'model')],check=True,timeout=15)
