#!/usr/bin/env python3
"""Optimized bounded host test of the candidate guest-ring native sidecar."""
from pathlib import Path
import subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
header=ROOT/'platform/ios/game/TouchQueueProvenance.h'
if not header.is_file():
 print('FAIL touch-queue-sidecar-present');raise SystemExit(1)
out=ROOT/'build/touch-queue-provenance';out.mkdir(parents=True,exist_ok=True)
cmd=['xcrun','clang++','-std=c++17','-O2','-flto','-Wl,-ld_classic','-Wall','-Wextra','-Werror','-fsanitize=address,undefined','-fno-sanitize-recover=all','-I',str(ROOT),str(ROOT/'tests/ios/test_touch_queue_provenance.cpp'),'-o',str(out/'test')]
print('compile:', repr(cmd), flush=True)
subprocess.run(['xcrun','clang++','--version'],check=True,timeout=10)
subprocess.run(cmd,check=True,timeout=60)
raise SystemExit(subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'test')],timeout=15).returncode)
