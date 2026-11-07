#!/usr/bin/env python3
"""Real SDL queue + production key mappings/handler, without game or Bluetooth.

Expected Win32/DIK constants are set-1 keyboard codes and WM_KEY* contracts.
Only host window/message boundaries are doubled; no replacement key mapping.
"""
from pathlib import Path
import os, subprocess, sys

root = Path(__file__).resolve().parents[1]
x86 = Path(os.environ.get('REFROZEN_X86RECOMP', root/'tools/x86recomp'))
out = root/'build/keyboard-chain'
out.mkdir(parents=True, exist_ok=True)
window = (x86/'src/runtime/hle/user32_window.cpp').read_text()
keys = (x86/'src/runtime/hle/user32_input.cpp').read_text()
mapping = window[window.index('uint8_t VkFromScancode('):window.index('uint32_t MouseKeys()')]
setter = window[window.index('void SetKey('):window.index('void WindowOrigin(')]
table = keys[keys.index('struct KeyDef {'):keys.index('}  // namespace')]
scan = keys[keys.index('uint8_t ScanCodeForVk('):keys.index('\nnamespace hle {')]
handler = window[window.index('    case SDL_EVENT_KEY_DOWN:\n'):window.index('    case SDL_EVENT_MOUSE_MOTION: {')]
fixture = (root/'tests/ios/keyboard_chain.cpp.in').read_text()
for tag, source in [('MAPPING',mapping),('SETTER',setter),('TABLE',table),('SCAN',scan),('HANDLER',handler)]:
    fixture = fixture.replace('@'+tag+'@',source)
(out/'host.cpp').write_text(fixture)
archive = root/'build/touch-sdl-host/libSDL3.a'
assert archive.exists(), 'Run tests/test_ios_touch_chain.py to build pinned SDL first'
cmd = ['xcrun','clang++','-std=c++20','-O2','-flto','-Wall','-Wextra',
       '-I'+str(root/'tools/ios-media/.sources/SDL3-3.4.18/include'),
       '-I'+str(x86/'src'),str(out/'host.cpp'),str(archive)]
for framework in ['CoreFoundation','Foundation','CoreServices','IOKit','Carbon','CoreVideo',
                  'GameController','UniformTypeIdentifiers','AVFoundation','CoreMedia','QuartzCore','AppKit']:
    cmd += ['-framework',framework]
cmd += ['-liconv','-o',str(out/'host')]
subprocess.run(cmd,check=True,timeout=60)
subprocess.run([sys.executable,'-I',str(root/'scripts/ios/run_bounded.py'),
                '--seconds','15','--threads','32',str(out/'host')],
               env=dict(os.environ,SDL_VIDEODRIVER='dummy'),check=True,timeout=20)
