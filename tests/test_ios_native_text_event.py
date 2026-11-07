#!/usr/bin/env python3
"""Real pinned SDL event queue, no video/window/GPU/device required."""
from pathlib import Path
import os,subprocess,sys
ROOT=Path(os.environ.get('REFROZEN_ROOT',Path(__file__).resolve().parents[1]))
X86=Path(os.environ.get('REFROZEN_X86RECOMP',ROOT/'tools/x86recomp'))
OUT=ROOT/'build/native-text-event';OUT.mkdir(parents=True,exist_ok=True)
source=(X86/'src/runtime/hle/user32_window.cpp').read_text()
# Exercise the production text dispatch, without pulling in the independent
# inventory/target handlers added before it. Those have their own full-chain
# fixture; this test supplies only the HWND/Post boundary for WM_CHAR.
handler_start=source.index('void HandleSdlEvent(const SDL_Event& input) {')
text_start=source.index('  SDL_WindowID text_window = 0;',handler_start)
text_end=source.index('  SDL_Event decoded{};',text_start)
handler='void HandleSdlEvent(const SDL_Event& input) {\n'+source[text_start:text_end]+'}\n'
(OUT/'text_handler.h').write_text("""#include <SDL3/SDL.h>
#include <vector>
#include "runtime/hle/native_text_event.h"
namespace hle=recomp::hle;
constexpr unsigned WM_CHAR=0x102;
struct Character {unsigned hwnd,msg,byte,lp;};
static std::vector<Character> posted;
static unsigned HwndForSdl(unsigned id){return id==7?77:0;}
static void Post(unsigned h,unsigned m,unsigned b,unsigned lp){posted.push_back({h,m,b,lp});}
"""+handler)
cmd=['xcrun' ,'clang++','-std=c++20','-O2','-flto','-Wl,-ld_classic','-Wall','-Wextra','-Werror','-I'+str(X86/'src'),'-I'+str(OUT),'-I'+str(ROOT/'tools/ios-media/.sources/SDL3-3.4.18/include'),str(ROOT/'tests/ios/test_native_text_event.cpp'),str(ROOT/'build/touch-sdl-host/libSDL3.a'),'-framework','CoreFoundation','-framework','Foundation','-framework','CoreServices','-framework','IOKit','-framework','Carbon','-framework','CoreVideo','-framework','GameController','-framework','UniformTypeIdentifiers','-framework','AVFoundation','-framework','CoreMedia','-framework','QuartzCore','-framework','AppKit','-liconv','-o',str(OUT/'test')]
print('compile:',repr(cmd),flush=True)
subprocess.run(cmd,check=True,timeout=90)
raise SystemExit(subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','16',str(OUT/'test')],timeout=15).returncode)
