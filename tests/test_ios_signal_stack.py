#!/usr/bin/env python3
"""Bounded scope/altstack ownership test, production iOS stack-switch assembly."""
import os
from pathlib import Path
import subprocess
import sys
root=Path(__file__).resolve().parents[1]
x86=Path(os.environ.get('REFROZEN_X86RECOMP',root/'tools/x86recomp'))
out=root/'build/ios-tests';out.mkdir(parents=True,exist_ok=True)
binary=out/'signal-stack'
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-flto','-fno-omit-frame-pointer','-mno-omit-leaf-frame-pointer','-I',str(x86/'src'),str(root/'tests/ios/test_signal_stack.cpp'),str(x86/'src/runtime/stack_ios.S'),'-o',str(binary)],check=True,timeout=120)
subprocess.run([sys.executable,'-I',str(root/'scripts/ios/run_bounded.py'),'--seconds','20','--threads','8',str(binary)],check=True,timeout=25)
