#!/usr/bin/env python3
"""Optimized/sanitized bounded MSG export identity, without UI or game data."""
from pathlib import Path
import os,subprocess,sys
ROOT=Path(os.environ.get('REFROZEN_ROOT',Path(__file__).resolve().parents[1]))
X86=Path(os.environ.get('REFROZEN_X86RECOMP',ROOT/'tools/x86recomp'))
out=ROOT/'build/native-message-exports';out.mkdir(exist_ok=True)
cmd=['xcrun','clang++','-std=c++20','-O2','-flto','-Wl,-ld_classic','-Wall','-Wextra','-Werror','-fsanitize=address,undefined','-fno-sanitize-recover=all','-I'+str(X86/'src'),str(ROOT/'tests/ios/test_native_message_exports.cpp'),'-o',str(out/'test')]
print('compile:',repr(cmd),flush=True)
subprocess.run(cmd,check=True,timeout=60)
raise SystemExit(subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'test')],timeout=15).returncode)
