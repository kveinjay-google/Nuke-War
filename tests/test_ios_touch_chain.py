#!/usr/bin/env python3
"""Real pinned SDL touch synthesis plus extracted production mouse handlers.
Extraction keeps private HLE handlers testable without booting a guest image.
Window/guest queues are instrumented, SDL events are not mocked.
"""
from pathlib import Path
import subprocess, sys, os
# Exactly the installed archive built from the pinned source, no global SDL DLL.
ROOT=Path(os.environ.get('REFROZEN_ROOT', Path(__file__).resolve().parents[1]))
X86=Path(os.environ.get('REFROZEN_X86RECOMP', ROOT/'tools/x86recomp'))
OUT=ROOT/'build/touch-chain'; OUT.mkdir(exist_ok=True)
src=(X86/'src/runtime/hle/user32_window.cpp').read_text()
motion=src[src.index('    case SDL_EVENT_MOUSE_MOTION: {'):src.index('    // The window\'s own control (green button')]
button=src[src.index('    case SDL_EVENT_MOUSE_BUTTON_DOWN:\n'):src.index('    case SDL_EVENT_MOUSE_WHEEL: {')]
wheel=src[src.index('    case SDL_EVENT_MOUSE_WHEEL: {'):src.index('    default:',src.index('    case SDL_EVENT_MOUSE_WHEEL: {'))]
# Execute production iOS-only hint statements, if present; baseline has none.
hints='\n'.join(line for line in src.splitlines() if 'SDL_SetHint(SDL_HINT_MOUSE_RELATIVE_WARP_MOTION' in line)
fixture=(ROOT/'tests/ios/touch_chain.cpp.in').read_text().replace('@HANDLERS@',motion+button+wheel).replace('@HINTS@',hints).replace('@TARGET_HELPERS@',src[src.index('struct NativeTargetTap {'):src.index('  if(input.type==hle::NativeTargetTapType()){')].replace('void HandleSdlEvent(const SDL_Event& input) {', 'void Handle(const SDL_Event& input) {').replace('HandleSdlEvent(', 'Handle(')).replace('@TARGET@',src[src.index('  if(input.type==hle::NativeTargetTapType()){'):src.index('  if(input.type==hle::NativeCommandType()){')].replace('HandleSdlEvent(', 'Handle(')).replace('@DECODE@',src[src.index('  SDL_Event decoded{};',src.index('void HandleSdlEvent(')):src.index('  switch (e.type)',src.index('void HandleSdlEvent('))])
key_start=src.index('\n',src.index('      bool down = e.type == SDL_EVENT_KEY_DOWN;'))+1
fixture=fixture.replace('@KEY_CAMERA@',src[key_start:src.index('      bool was_down',key_start)])
geometry=(X86/'src/runtime/gfx/device.cpp').read_text()
fixture=fixture.replace('@GEOMETRY@','namespace recomp::gfx {\n'+geometry[geometry.index('Rect FitRect('):geometry.index('void NotePresentation(')]+'\n}')
# Allow the rejected build-10 route in scratch mutation runs to prove regression.
route_start=src.find('#if defined(SDL_PLATFORM_IOS)\nconstexpr bool kUIKitMouseCoordinates')
fixture=fixture.replace('@MOUSE_ROUTE_STATE@',src[route_start:src.index("// The player's choice",route_start)] if route_start>=0 else '')
(OUT/'host.cpp').write_text(fixture)
shared=Path(os.environ.get('REFROZEN_SDL_HOST_ROOT',ROOT))
sdl=shared/'tools/ios-media/.sources/SDL3-3.4.18'
archive=shared/'build/touch-sdl-host/libSDL3.a'
if not archive.exists():
    configure=['cmake','-S',str(sdl),'-B',str(archive.parent),'-DSDL_SHARED=OFF','-DSDL_STATIC=ON','-DSDL_TESTS=OFF','-DSDL_EXAMPLES=OFF','-DSDL_COCOA=OFF','-DSDL_METAL=OFF','-DSDL_OPENGL=OFF','-DSDL_OPENGLES=OFF','-DSDL_VULKAN=OFF','-DSDL_RENDER=OFF','-DSDL_AUDIO=OFF','-DSDL_JOYSTICK=OFF','-DSDL_HAPTIC=OFF','-DSDL_SENSOR=OFF','-DSDL_CAMERA=OFF','-DCMAKE_BUILD_TYPE=Release']
    subprocess.run(configure,check=True,timeout=90)
    subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','300','--threads','32','cmake','--build',str(archive.parent),'-j','2'],check=True,timeout=310)

cmd=['xcrun','clang++','-std=c++20','-O2',*(['-DSDL_PLATFORM_ANDROID=1'] if '--android' in sys.argv else [] if '--host-native' in sys.argv else ['-DSDL_PLATFORM_IOS=1']),'-I'+str(sdl/'include'),'-I'+str(X86/'src'),str(OUT/'host.cpp'),str(archive),'-framework','CoreFoundation','-framework','Foundation','-framework','CoreServices','-framework','IOKit','-framework','Carbon','-framework','CoreVideo','-framework','GameController','-framework','UniformTypeIdentifiers','-framework','AVFoundation','-framework','CoreMedia','-framework','QuartzCore','-framework','AppKit','-liconv','-o',str(OUT/'host')]
r=subprocess.run(cmd,capture_output=True,text=True,timeout=90); print(r.stdout+r.stderr)
if r.returncode: sys.exit(r.returncode)
r=subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','15','--threads','64',str(OUT/'host')],env=dict(os.environ,SDL_VIDEODRIVER='dummy'),capture_output=True,text=True,timeout=20)
print(r.stdout+r.stderr)
sys.exit(r.returncode)
