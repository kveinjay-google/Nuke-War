#!/usr/bin/env python3
"""Real pinned SDL event queue, no video/window/GPU/device required."""
from pathlib import Path
import os,subprocess,sys
ROOT=Path(os.environ.get('REFROZEN_ROOT',Path(__file__).resolve().parents[1]))
X86=Path(os.environ.get('REFROZEN_X86RECOMP',ROOT/'tools/x86recomp'))
OUT=ROOT/'build/native-touch-event';OUT.mkdir(parents=True,exist_ok=True)
cmd=['xcrun','clang++','-std=c++20','-O2','-flto','-Wl,-ld_classic','-Wall','-Wextra','-Werror','-I'+str(X86/'src'),'-I'+str(ROOT/'tools/ios-media/.sources/SDL3-3.4.18/include'),str(ROOT/'tests/ios/test_native_touch_event.cpp'),str(ROOT/'build/touch-sdl-host/libSDL3.a'),'-framework','CoreFoundation','-framework','Foundation','-framework','CoreServices','-framework','IOKit','-framework','Carbon','-framework','CoreVideo','-framework','GameController','-framework','UniformTypeIdentifiers','-framework','AVFoundation','-framework','CoreMedia','-framework','QuartzCore','-framework','AppKit','-liconv','-o',str(OUT/'test')]
print('compile:',repr(cmd),flush=True)
subprocess.run(cmd,check=True,timeout=90)
raise SystemExit(subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','16',str(OUT/'test')],timeout=15).returncode)
