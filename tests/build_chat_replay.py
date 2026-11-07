#!/usr/bin/env python3
"""Build a Mac-only full-game replay of actual production UIKit chat events.

No launch/device discovery. Supply a passed --chat-interaction result.json.
Test runtime permits only the native-text type and explicitly tagged keyboard
input in background mode. All owner dispatch/game processing remains original.
"""
from pathlib import Path
import argparse, hashlib, json, shlex, subprocess
r=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--events',required=True,type=Path);a=p.parse_args()
events=json.loads(a.events.read_text());assert events['passed'] and events['production_chat_prompt']
rows=events['events'];assert len(rows)==16
assert all(row['window']==1 for row in rows)
o=r/'build/chat-native-replay-driver';o.mkdir(exist_ok=True)
cache=r/'build/macos-baseline'
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def link_for(target):
 words=shlex.split(subprocess.check_output(['ninja','-t','commands',target],cwd=cache,text=True).splitlines()[-1])
 assert words[:2]==[':','&&'] and words[-2:]==['&&',':'];return words[2:-2]
source=r/'tools/x86recomp/src/runtime/hle/user32_window.cpp';original=source.read_text();adapted=original
changes=[
 ('namespace recomp {\n','namespace recomp {\nstatic std::atomic<uint32_t> chatTestWindow{0};\nextern "C" uint32_t RefrozenChatTestWindow(){return chatTestWindow.load();}\n'),
 ('  if (!id) return;\n  // At most one motion per pump','  chatTestWindow.store(id);\n  if (!id) return;\n  // At most one motion per pump'),
 (' || e.type == hle::NativeTextByteType() ||',' ||'),
 ('e.type == SDL_EVENT_KEY_DOWN || e.type == SDL_EVENT_KEY_UP ||','((e.type == SDL_EVENT_KEY_DOWN || e.type == SDL_EVENT_KEY_UP) && e.key.which != 0x52544658) ||'),
 ('if (uint32_t h = HwndForSdl(text_window)) Post(h, WM_CHAR, text_byte, 1);','if (uint32_t h = HwndForSdl(text_window)) { std::fprintf(stderr,"chat-replay: WM_CHAR hwnd=%x byte=%u\\n",h,text_byte); Post(h, WM_CHAR, text_byte, 1); }'),
]
for old,new in changes:
 assert adapted.count(old)==1,(old,adapted.count(old));adapted=adapted.replace(old,new)
file=o/'user32_chat_test.cpp';file.write_text(adapted)
commands=json.loads((cache/'compile_commands.json').read_text());entry,=[x for x in commands if Path(x['file'])==source]
cmd=shlex.split(entry['command']);cmd[cmd.index('-c')+1]=str(file);cmd[cmd.index('-o')+1]=str(o/'user32.o');cmd+=['-I'+str(source.parent)]
subprocess.run(cmd,cwd=cache,check=True,timeout=90)
link=link_for('recomp_runtime');link[link.index('-o')+1]=str(o/'librecomp_runtime.dylib');link[link.index('x86recomp/CMakeFiles/recomp_runtime.dir/src/runtime/hle/user32_window.cpp.o')]=str(o/'user32.o')
subprocess.run(link,cwd=cache,check=True,timeout=90)
# Times allow original opening/cancelling to be visible in isolated screenshots.
entries=[]
for i,row in enumerate(rows):
 when=43 if i<2 else 47 if i<4 else 50 if i<6 else 54
 entries.append('{'+','.join(map(str,[when,row.get('scan',0),int(row.get('down',False)),row.get('byte',0)]))+'}')
driver=o/'replay.cpp';driver.write_text(r'''
#include "TouchTextBridge.h"
#include "runtime/runtime.h"
#include "runtime/hle/native_text_event.h"
#include <atomic>
#include <thread>
#include <chrono>
#include <fstream>
#include <cstdlib>
extern "C" uint32_t RefrozenChatTestWindow();
namespace {
struct Row {unsigned seconds,scan,down,byte;};
constexpr Row rows[]={ROWS};
void observe(recomp::Ctx&){
 static uint64_t next=0;const auto now=SDL_GetTicks();if(now<next)return;next=now+100;
 const auto field=recomp::Rd32(0x6FACE67C);
 std::string value;uint32_t vt=0,size=0;
 if(field){vt=recomp::Rd32(field);size=recomp::Rd32(field+0x1e8);
  const auto ptr=recomp::Rd32(field+0x1e4);
  if(size<=256&&ptr)for(uint32_t i=0;i<size;i++)value+=char(recomp::g_proc->mem.read<uint8_t>(ptr+i));
 }
 if(const char* path=std::getenv("REFROZEN_CHAT_REPLAY_LOG")){
  std::ofstream log(path,std::ios::app);log<<now<<' '<<field<<' '<<vt<<' '<<size<<' '<<value<<'\n';
 }
}
struct Driver {
 std::atomic<bool> stop{false};std::thread worker;
 Driver(){if(!std::getenv("REFROZEN_CHAT_REPLAY_LOG"))return;
  refrozen::ios::gameTextPump.store(observe);
  worker=std::thread([this]{size_t index=0;
   while(!stop.load()&&index<std::size(rows)){
    const auto window=RefrozenChatTestWindow();
    if(window&&SDL_GetTicks()>=rows[index].seconds*1000){
     const auto row=rows[index++];bool ok;
     if(row.byte)ok=recomp::hle::PushNativeTextByte(window,row.byte);
     else {SDL_Event event{};event.type=row.down?SDL_EVENT_KEY_DOWN:SDL_EVENT_KEY_UP;
      event.key.windowID=window;event.key.which=0x52544658;event.key.scancode=SDL_Scancode(row.scan);
      event.key.key=SDL_GetKeyFromScancode(event.key.scancode,SDL_KMOD_NONE,false);event.key.down=row.down;ok=SDL_PushEvent(&event);}
     std::fprintf(stderr,"chat-replay: row=%zu queued=%d\n",index,int(ok));
    }else std::this_thread::sleep_for(std::chrono::milliseconds(10));
   }
  });
 }
 ~Driver(){stop.store(true);if(worker.joinable())worker.join();}
} driver;
}
'''.replace('ROWS',','.join(entries)))
compile=['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Werror','-I'+str(r/'platform/ios/game'),'-I'+str(r/'tools/x86recomp/src'),'-I/opt/homebrew/include','-c',str(driver),'-o',str(o/'driver.o')]
subprocess.run(compile,check=True,timeout=45)
link=link_for('refrozen');link[link.index('-o')+1]=str(o/'refrozen-live');link.append(str(o/'driver.o'));link[link.index('x86recomp/librecomp_runtime.dylib')]=str(o/'librecomp_runtime.dylib');link.insert(1,'-Wl,-rpath,'+str(o))
subprocess.run(link,cwd=cache,check=True,timeout=90)
assert source.read_text()==original
(o/'receipt.json').write_text(json.dumps(dict(scope=__doc__,events_source=str(a.events.resolve()),events_sha256=digest(a.events),production_unchanged=True,original_sha256=digest(source),adapted_sha256=digest(file),driver_sha256=digest(driver),binary_sha256=digest(o/'refrozen-live'),changes=changes,compile=compile,link=link),indent=2)+'\n')
print(o/'refrozen-live')
