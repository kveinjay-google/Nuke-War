#!/usr/bin/env python3
"""Production catalogue/session and guest bridge, O2 with ASan/UBSan.
Guest calls are controlled at the ABI boundary; this is not device acceptance.
"""
from pathlib import Path
import os, subprocess
root=Path(__file__).resolve().parents[1]
source=Path(os.environ.get('REFROZEN_CHEAT_SOURCE',root/'platform/ios/game'))
assert (source/'GameCheats.h').exists(), 'FAIL production cheat catalogue missing'
out=root/'build/game-cheats-test';(out/'shim/runtime').mkdir(parents=True,exist_ok=True)
(out/'shim/runtime/runtime.h').write_text('''#pragma once
#include "runtime/ctx.h"
#include <string>
#include <initializer_list>
namespace recomp {uint32_t Rd32(uint32_t);struct Thread {unsigned tid;};Thread* CurrentThread();void PutStr(uint32_t,const std::string&);uint32_t CallGuest(Ctx&,uint32_t,std::initializer_list<uint32_t>);}
''')
fixture=root/'tests/ios/game_cheats.cpp'
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-fsanitize=address,undefined','-fno-sanitize-recover=all','-Wall','-Wextra','-Werror','-I'+str(out/'shim'),'-I'+str(source),'-I'+str(root/'tools/x86recomp/src'),str(fixture),str(source/'GameCheatBridge.cpp'),'-o',str(out/'test')],check=True,timeout=45)
subprocess.run(['/opt/homebrew/bin/python3','-I',str(root/'scripts/ios/run_bounded.py'),'--seconds','15','--threads','8',str(out/'test')],check=True,timeout=25)
