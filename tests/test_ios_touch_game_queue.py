#!/usr/bin/env python3
"""Actual queue wrappers + owner's generated ring bodies; shim pump/dispatcher only.

Requires locally generated pinned game code. Proprietary bodies stay in build/.
"""
from pathlib import Path
import argparse,subprocess
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--source',type=Path,default=root/'platform/ios/game/TouchGameQueue.cpp')
parser.add_argument('--output-dir',type=Path,default=root/'build/touch-game-queue')
options=parser.parse_args()
source=options.source
assert source.exists(), 'production queue wrappers required'
out=options.output_dir;out.mkdir(parents=True,exist_ok=True)
shim=out/'shim/runtime';shim.mkdir(parents=True,exist_ok=True)
(shim/'runtime.h').write_text('''#pragma once
#include "runtime/ctx.h"
#include <cstdint>
namespace recomp { struct Thread {uint32_t tid;}; Thread* CurrentThread(); uint32_t Rd32(uint32_t); }
''')
original=(root/'game/generated/ios-126a-atomic/gen_game_153.cpp').read_text()
bodies=[]
for va in ('6F6C6040','6F6C60B0'):
 symbol=f'f_{va}_lifted' if f'void f_{va}_lifted(::recomp::Ctx& c) {{' in original else f'f_{va}'
 start=original.index(f'void {symbol}(::recomp::Ctx& c) {{')
 end=original.index('\n// ',start)
 bodies.append(original[start:end].replace(f'void {symbol}(',f'void f_{va}_lifted(',1))
fixture=(root/'tests/ios/touch_game_queue.cpp.in').read_text()
fixture=fixture.replace('@RING_BODIES@','\n'.join(bodies))
(out/'test.cpp').write_text(fixture)
cmd=['xcrun','clang++','-std=c++20','-O2','-flto','-Wl,-ld_classic','-Wall','-Wextra','-Werror','-Wno-unused-label','-Wno-unused-variable','-Wno-unused-but-set-variable','-Wno-parentheses-equality','-fsanitize=address,undefined','-fno-sanitize-recover=all','-I'+str(out/'shim'),'-I'+str(root/'tools/x86recomp/src'),'-I'+str(root/'platform/ios/game'),str(out/'test.cpp'),str(source),'-o',str(out/'test')]
print(repr(cmd),flush=True);subprocess.run(cmd,check=True,timeout=60)
raise SystemExit(subprocess.run(['/opt/homebrew/bin/python3','-I',str(root/'scripts/ios/run_bounded.py'),'--seconds','15','--threads','8',str(out/'test')],timeout=20).returncode)
