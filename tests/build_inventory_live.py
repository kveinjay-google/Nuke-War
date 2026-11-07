#!/usr/bin/env python3
"""Link an opt-in Mac diagnostic producer against the existing full-game cache.

Build only: does not launch a game or discover/control any physical device.
Run the output under run_bounded.py, with independent XDG_DATA_HOME, the existing
REFROZEN_TEST_INPUT[_FOLLOW] hooks, REFROZEN_POPUP_DIAGNOSTIC=1, and paths for
REFROZEN_INVENTORY_TEST_COMMANDS / REFROZEN_INVENTORY_TEST_RESULTS. Commands:
sample TAG; inspect SLOT TAG; drop SLOT TAG; drag SLOT NORMALIZED_X NORMALIZED_Y TAG;
skill SLOT BUTTON TAG (BUTTON 0 for tooltip hover, 1 for normal cast, 3 for original right/autocast).
Receipts prove snapshots / enqueue, never gameplay success without inspection.
"""
from pathlib import Path
import argparse
import hashlib
import json
import shlex
import subprocess

root = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--background-command-adapter', action='store_true',
               help='separate test runtime: permit native command queue in isolated background runs')
p.add_argument('--ios-touch-coordinates', action='store_true', help='test-only: execute production iOS absolute-touch motion policy on Mac')
p.add_argument('--cursor-observer', action='store_true', help='test-only: read original input mode, payload and UI cursor before/after dispatch')
p.add_argument('--camera-follow-observer', action='store_true', help='test-only: original camera getter receipts on the guest owner')
a = p.parse_args()
assert not a.cursor_observer or a.background_command_adapter, 'requires isolated diagnostic runtime'
assert not a.camera_follow_observer or a.background_command_adapter, 'requires isolated diagnostic runtime'
assert not a.ios_touch_coordinates or a.background_command_adapter, 'requires isolated diagnostic runtime'
cache = root / 'build/macos-baseline'
out = root / ('build/cursor-live-driver' if a.cursor_observer else 'build/camera-follow-live-driver' if a.camera_follow_observer else 'build/inventory-live-driver')
out.mkdir(parents=True, exist_ok=True)
obj = out / 'driver.o'
def ninja_link(target):
    commands = subprocess.check_output(['ninja', '-t', 'commands', target], cwd=cache, text=True)
    tokens = shlex.split(commands.splitlines()[-1])
    assert tokens[:2] == [':', '&&'] and tokens[-2:] == ['&&', ':']
    return tokens[2:-2]

if a.background_command_adapter:
    # Background() intentionally discards external SDL input. This test-only
    # runtime permits precisely native command events, keeping every other
    # isolation rule and the actual owner dispatch/guest command path intact.
    original = root/'tools/x86recomp/src/runtime/hle/user32_window.cpp'
    text = original.read_text()
    old = 'if (Background() && (e.type == hle::NativeTargetTapType() || e.type == hle::NativeCommandType() || e.type == hle::NativeCancelType()'
    new = 'if (Background() && (e.type == hle::NativeCancelType()'
    assert text.count(old) == 1
    adapted = out/'user32_inventory_test.cpp'
    filter_change = {'old': old, 'new': new}
    adapted_text = text.replace(old, new)
    # The existing whitespace-delimited script cannot spell SDL's "Keypad 7".
    # Only this diagnostic accepts underscores in key names; delivery still
    # uses SDL's real scancode and the production Win32/DirectInput handlers.
    key_name = 'SDL_GetScancodeFromName(a)'
    assert adapted_text.count(key_name) == 1
    adapted_text = adapted_text.replace(key_name,
        '([&]{std::string name(a);std::replace(name.begin(),name.end(),\'_\',\' \');return SDL_GetScancodeFromName(name.c_str());})()')
    # Test-only hover with the same absolute source as a physical finger,
    # without a click or relative camera motion. Used to inspect autocast tips.
    marker = 'c == "pointer" && n == 4'
    assert adapted_text.count(marker) == 1
    adapted_text = adapted_text.replace(marker, '(c == "pointer" || c == "native-hover") && n == 4')
    marker = 'e.motion.which = kTestPointer;'
    assert adapted_text.count(marker) == 1
    adapted_text = adapted_text.replace(marker, 'e.motion.which = c == "native-hover" ? SDL_TOUCH_MOUSEID : kTestPointer;')
    marker = 'namespace recomp {\n'
    assert adapted_text.count(marker) == 1
    adapted_text = adapted_text.replace(marker, marker + '\nstatic std::atomic<uint32_t> inventoryTestWindow{0};\nextern "C" uint32_t RefrozenInventoryTestWindow() { return inventoryTestWindow.load(); }\n')
    marker = '  if (!id) return;\n  // At most one motion per pump'
    assert adapted_text.count(marker) == 1
    adapted_text = adapted_text.replace(marker, '  inventoryTestWindow.store(id);\n' + marker)
    marker = 'if(input.type==hle::NativeCommandType()){'
    assert adapted_text.count(marker) == 1
    adapted_text = adapted_text.replace(marker, marker + '\n    std::fprintf(stderr,"inventory-test-event: window=%u hwnd=%x ticket=%u\\n",input.user.windowID,HwndForSdl(input.user.windowID),unsigned(input.user.code));')
    marker = 'if(auto handler=hle::nativeCommandHandler.load())handler(c,hwnd,proc,Rd32(m+8));'
    assert adapted_text.count(marker) == 1
    adapted_text = adapted_text.replace(marker, 'std::fprintf(stderr,"inventory-test-dispatch: hwnd=%x ticket=%u handler=%d\\n",hwnd,Rd32(m+8),bool(hle::nativeCommandHandler.load()));\n    '+marker)
    # Trace only in the separate diagnostic runtime, never in shipped sources.
    marker = '  if(!tap.pressed&&(cancelled||elapsed>=120||g_key_down[1].load()||g_key_down[2].load()||g_key_down[4].load())){'
    assert adapted_text.count(marker) == 1
    adapted_text = adapted_text.replace(marker, marker + '\n    std::fprintf(stderr,"inventory-test-target-cancel: time=%llu token=%u invalidLease=%d epoch=%llu/%llu window=%d size=%d,%d/%d,%d elapsed=%llu keys=%d,%d,%d\\n",(unsigned long long)now,tap.token,invalidLease,(unsigned long long)tap.epoch,(unsigned long long)hle::nativeTargetTapEpoch.load(),bool(window),width,height,tap.width,tap.height,(unsigned long long)elapsed,int(g_key_down[1].load()),int(g_key_down[2].load()),int(g_key_down[4].load()));')
    marker = '  nativeTargetDispatch=true;HandleSdlEvent(button);nativeTargetDispatch=false;'
    assert adapted_text.count(marker) == 1
    adapted_text = adapted_text.replace(marker, '  std::fprintf(stderr,"inventory-test-target-edge: time=%llu token=%u down=%d point=%.2f,%.2f\\n",(unsigned long long)now,tap.token,button.button.down,button.button.x,button.button.y);\n'+marker)
    if a.ios_touch_coordinates:
        # This producer's queued tooltip motion must survive the background
        # isolation filter. Physical mouse input remains discarded. Without
        # this adapter the first hover was dropped, while a later right-click
        # happened to move the original cursor and expose its tooltip.
        old = 'e.type == SDL_EVENT_MOUSE_MOTION ||'
        assert adapted_text.count(old) == 1
        adapted_text = adapted_text.replace(old,
            '(e.type == SDL_EVENT_MOUSE_MOTION && e.motion.which != SDL_TOUCH_MOUSEID) ||')
        for old, new in [
            ('if (!Background() || e.motion.which == kTestPointer)', 'if (!Background() || e.motion.which == kTestPointer || e.motion.which == SDL_TOUCH_MOUSEID)'),
            ('constexpr bool ios_touch_coordinates = false;', 'constexpr bool ios_touch_coordinates = true;'),
            ('constexpr bool ios_button_coordinates = false;', 'constexpr bool ios_button_coordinates = true;')]:
            assert adapted_text.count(old) == 1
            adapted_text = adapted_text.replace(old, new)
    adapted.write_text(adapted_text)
    rows = json.loads((cache/'compile_commands.json').read_text())
    row, = [r for r in rows if Path(r['file']) == original]
    command = shlex.split(row['command'])
    command[command.index('-o')+1] = str(out/'user32_inventory_test.o')
    command[command.index('-c')+1] = str(adapted)
    command += ['-I'+str(original.parent)]
    subprocess.run(command, cwd=cache, check=True, timeout=90)
    link = ninja_link('recomp_runtime')
    link[link.index('-o')+1] = str(out/'librecomp_runtime.dylib')
    old_object = 'x86recomp/CMakeFiles/recomp_runtime.dir/src/runtime/hle/user32_window.cpp.o'
    assert link.count(old_object) == 1
    link[link.index(old_object)] = str(out/'user32_inventory_test.o')
    subprocess.run(link, cwd=cache, check=True, timeout=90)
    (out/'background-adapter.json').write_text(json.dumps({
        'test_only': True, 'production_unchanged': original.read_text() == text,
        'ios_touch_motion_on_mac': a.ios_touch_coordinates,
        'original_sha256': hashlib.sha256(text.encode()).hexdigest(),
        'adapted_sha256': hashlib.sha256(adapted.read_bytes()).hexdigest(),
        'filter_change': filter_change,
        'test_key_names': 'underscore decodes to space for SDL Keypad 7 etc.; no production change',
        'diagnostics': ['native event window/handle/ticket', 'owner handler/ticket', 'owner-published live test window'],
    }, indent=2)+'\n')
    popup = root/'platform/ios/game/CommandPopup.cpp'
    row, = [r for r in rows if Path(r['file']) == popup]
    command = shlex.split(row['command'])
    command[command.index('-o')+1] = str(out/'popup_test.o')
    popup_text = popup.read_text()
    marker = ' if(!fresh(request.hit.born)||!occupied(request.hit)||inventoryTargetMode(read,request.hit.state.ui)!=request.mode||\n    readInventory(read,request.mode)!=request.hit.state)return false;'
    assert popup_text.count(marker) == 1
    popup_text = popup_text.replace(marker, '''
 const auto mode=inventoryTargetMode(read,request.hit.state.ui);
 const auto current=readInventory(read,request.mode);
 const bool valid=fresh(request.hit.born)&&occupied(request.hit)&&mode==request.mode&&current==request.hit.state;
 if(!valid)std::fprintf(stderr,"inventory-test-guard: time=%llu token=%u age=%llu fresh=%d occupied=%d mode=%08x/%08x stateEqual=%d currentValid=%d\\n",(unsigned long long)SDL_GetTicks(),token,(unsigned long long)(SDL_GetTicks()-request.hit.born),fresh(request.hit.born),occupied(request.hit),mode,request.mode,current==request.hit.state,current.valid);
 if(!valid)return false;
''')
    marker = 'if(!enabled||!token||inventoryGuard.ticket!=token||inventoryGuard.window!=window)return false;'
    assert popup_text.count(marker) == 1
    popup_text = popup_text.replace(marker, 'if(!enabled||!token||inventoryGuard.ticket!=token||inventoryGuard.window!=window){std::fprintf(stderr,"inventory-test-guard-missing: time=%llu token=%u/%u window=%u/%u enabled=%d\\n",(unsigned long long)SDL_GetTicks(),token,inventoryGuard.ticket,window,inventoryGuard.window,enabled);return false;}')
    popup_adapted=out/'CommandPopup_inventory_test.cpp'
    # Read a copied snapshot including empty slots; worker never reads guest.
    popup_text += '''
namespace refrozen::ios::popup {
extern "C" bool RefrozenInventoryTestSnapshot(InventoryHit* out) {
 std::lock_guard lock(mutex);
 if(!out||!enabled||!inventoryState.valid||!fresh(surfaceBorn))return false;
 *out={inventoryState,0,surfaceBorn,inventoryWidth,inventoryHeight};return true;
}
}
'''
    popup_adapted.write_text(popup_text)
    command[command.index('-c')+1] = str(popup_adapted)
    command += ['-O2','-I'+str(popup.parent)]
    subprocess.run(command, cwd=cache, check=True, timeout=60)
if a.camera_follow_observer:
    original_camera = root/'platform/ios/game/CameraFollow.cpp'
    camera_text = original_camera.read_text()
    marker = '  recomp::CallGuest(c,0x6F3B45D0,{scratch,scratch+4});'
    assert camera_text.count(marker) == 1
    camera_text = '#include <fstream>\n#include <cstdlib>\n' + camera_text.replace(marker, marker + r'''
  // Diagnostic only: query original getters on the same owner, restore Ctx
  // through the existing production RAII guard. No gameplay-state writes.
  static uint64_t nextReceipt=0;
  if(now>=nextReceipt){nextReceipt=now+100;
   if(const char* path=std::getenv("REFROZEN_CAMERA_TEST_RESULTS")){
    c=saved;c.esp=scratch;const float actualX=std::bit_cast<float>(recomp::CallGuest(c,0x6F3B4D00,{}));
    c=saved;c.esp=scratch;const float actualY=std::bit_cast<float>(recomp::CallGuest(c,0x6F3B4D30,{}));
    std::ofstream out(path,std::ios::app);
    out<<"{\"time\":"<<now<<",\"mode\":"<<int(cameraFollowMode.load())
       <<",\"selection\":["<<center->x<<','<<center->y<<"],\"requested\":["<<position.x<<','<<position.y
       <<"],\"actual\":["<<actualX<<','<<actualY<<"]}\n";
   }
  }
''')
    camera_adapted=out/'CameraFollow_observer.cpp'
    camera_adapted.write_text(camera_text)
    # Mac target normally has no UIKit/follow controller. Reuse the same
    # target compile flags as CommandPopup, then link the real follow body.
    row, = [r for r in rows if Path(r['file']) == popup]
    command=shlex.split(row['command'])
    command[command.index('-o')+1]=str(out/'camera_observer.o')
    command[command.index('-c')+1]=str(camera_adapted)
    command+=['-O2','-I'+str(original_camera.parent)]
    subprocess.run(command,cwd=cache,check=True,timeout=60)
if a.cursor_observer:
    queue = root/'platform/ios/game/TouchGameQueue.cpp'
    queue_text = queue.read_text()
    marker = '  f_6F631490_lifted(c);'
    assert queue_text.count(marker) == 1
    queue_text = '#include <bit>\n' + queue_text.replace(marker, r'''  // Read-only diagnostic: distinguish original relative/absolute paths.
  const auto saved=c;
  static unsigned samples=0;
  const bool record=samples<256&&(c.edx==9||c.edx==10||c.edx==12);
  const float beforeX=record?std::bit_cast<float>(Rd32(0x6FACE690)):0;
  const float beforeY=record?std::bit_cast<float>(Rd32(0x6FACE694)):0;
  uint32_t payload[4]{};
  if(record)for(unsigned i=0;i<4;++i)payload[i]=Rd32(c.eax+4*i);
  f_6F631490_lifted(c);
  if(record){++samples;std::fprintf(stderr,"CURSOR_OBSERVER kind=%u token=%llu mode=%u context=%08x payload=%08x,%08x,%08x,%08x before=%.6f,%.6f after=%.6f,%.6f\n",saved.edx,(unsigned long long)token,Rd32(0x6FAD15EC),saved.ecx,payload[0],payload[1],payload[2],payload[3],beforeX,beforeY,std::bit_cast<float>(Rd32(0x6FACE690)),std::bit_cast<float>(Rd32(0x6FACE694)));}
''')
    queue_adapted=out/'TouchGameQueue_observer.cpp';queue_adapted.write_text(queue_text)
    row, = [r for r in rows if Path(r['file']) == queue]
    command=shlex.split(row['command'])
    command[command.index('-o')+1]=str(out/'queue_observer.o')
    command[command.index('-c')+1]=str(queue_adapted)
    command+=['-O2','-I'+str(queue.parent)]
    subprocess.run(command,cwd=cache,check=True,timeout=60)
subprocess.run(['xcrun', 'clang++', '-std=c++20', '-O2', '-Wall', '-Wextra', '-Werror',
                *(['-DREFROZEN_CAMERA_FOLLOW_DIAGNOSTIC=1'] if a.camera_follow_observer else []),
                *(['-DREFROZEN_INVENTORY_BACKGROUND_ADAPTER=1'] if a.background_command_adapter else []),
                '-I'+str(root/'platform/ios/game'), '-c', str(root/'tests/ios/inventory_live_driver.cpp'),
                '-o', str(obj)], check=True, timeout=30)
link = ninja_link('refrozen')
index = link.index('-o')
link[index+1] = str(out/'refrozen-live')
link.append(str(obj))
if a.cursor_observer:
    link[link.index('CMakeFiles/refrozen.dir/platform/ios/game/TouchGameQueue.cpp.o')]=str(out/'queue_observer.o')
if a.camera_follow_observer:
    link.append(str(out/'camera_observer.o'))
if a.background_command_adapter:
    link[link.index('CMakeFiles/refrozen.dir/platform/ios/game/CommandPopup.cpp.o')] = str(out/'popup_test.o')
    link[link.index('x86recomp/librecomp_runtime.dylib')] = str(out/'librecomp_runtime.dylib')
    link.insert(1, '-Wl,-rpath,'+str(out))
subprocess.run(link, cwd=cache, check=True, timeout=90)
(out/'diagnostic-receipt.json').write_text(json.dumps({
    'test_only': True, 'camera_observer': a.camera_follow_observer, 'cursor_observer': a.cursor_observer,
    'binary_sha256': hashlib.sha256((out/'refrozen-live').read_bytes()).hexdigest(),
    'production_sha256': {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in [root/'platform/ios/game/CameraFollow.cpp',root/'platform/ios/game/CommandPopup.cpp',root/'platform/ios/game/TouchGameQueue.cpp',root/'tools/x86recomp/src/runtime/hle/user32_window.cpp']},
    'driver_sha256': hashlib.sha256((root/'tests/ios/inventory_live_driver.cpp').read_bytes()).hexdigest(),
    'link_command': link,
},indent=2)+'\n')
print(out/'refrozen-live')
