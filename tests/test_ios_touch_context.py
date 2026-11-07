#!/usr/bin/env python3
"""Optimized contextual target routing; expected orders from original TFT layouts."""
from pathlib import Path
import os,subprocess,sys
ROOT=Path(os.environ.get('REFROZEN_ROOT',Path(__file__).resolve().parents[1]))
scratch=os.environ.get('REFROZEN_X86RECOMP')
SOURCE=Path(scratch).parent/'platform/ios/game' if scratch else ROOT/'platform/ios/game'
OUT=ROOT/'build/touch-context-tests';OUT.mkdir(exist_ok=True)
cmd=['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Werror','-fsanitize=address,undefined','-I'+str(SOURCE),str(ROOT/'tests/ios/test_touch_context.cpp'),'-o',str(OUT/'context')]
subprocess.run(cmd,check=True,timeout=30)
subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(OUT/'context')],check=True,timeout=15)

shim=OUT/'shim/runtime';shim.mkdir(parents=True,exist_ok=True)
(shim/'runtime.h').write_text('#pragma once\n#include "runtime/ctx.h"\n#include <initializer_list>\nnamespace recomp {uint32_t Rd32(uint32_t);void Wr32(uint32_t,uint32_t);bool EvalGuestExpr(const char*,uint32_t*);uint32_t CallGuest(Ctx&,uint32_t,std::initializer_list<uint32_t>); }\n')
cmd=['xcrun','clang++','-std=c++20','-O2','-flto','-Wl,-ld_classic','-Wall','-Wextra','-Werror','-fsanitize=address,undefined','-I'+str(OUT/'shim'),'-I'+str(ROOT/'tools/x86recomp/src'),str(ROOT/'tests/ios/test_touch_context_bridge.cpp'),str(SOURCE/'TouchGameTarget.cpp'),'-o',str(OUT/'bridge')]
subprocess.run(cmd,check=True,timeout=60)
subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(OUT/'bridge')],check=True,timeout=15)
