#!/usr/bin/env python3
"""Run the production Bonjour adapter callbacks under O2 + ASan/UBSan."""
from pathlib import Path
import os
import subprocess
ROOT=Path(os.environ.get('REFROZEN_ROOT',Path(__file__).resolve().parents[1]))
X86=Path(os.environ.get('REFROZEN_X86RECOMP',ROOT/'tools/x86recomp'))
OUT=ROOT/'build/lan-discovery-tests'
OUT.mkdir(parents=True,exist_ok=True)
subprocess.run(['xcrun','clang++','-std=c++20','-fobjc-arc','-O2','-Wall','-Wextra','-Werror',
 '-fsanitize=address,undefined','-I'+str(ROOT/'platform/ios/game'),'-I'+str(X86/'src'),
 str(ROOT/'tests/ios/lan_discovery.mm'),'-framework','Foundation','-o',str(OUT/'callbacks')],check=True,timeout=60)
subprocess.run(['python3','-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','15','--threads','16',str(OUT/'callbacks')],check=True,timeout=25)
