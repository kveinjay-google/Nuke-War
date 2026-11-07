#!/usr/bin/env python3
"""Actual Post/TakeMessage/PutMsg in bounded bookkeeping fixture, no UI/game.

Expected MSG layout/filter/PM_NOREMOVE follow Win32 semantics.
"""
from pathlib import Path
import os
import subprocess
import sys

ROOT = Path(os.environ.get('REFROZEN_ROOT',Path(__file__).resolve().parents[1]))
X86 = Path(os.environ.get('REFROZEN_X86RECOMP', ROOT/'tools/x86recomp'))
source = Path(os.environ.get('REFROZEN_MESSAGE_SOURCE', X86/'src/runtime/hle/user32_window.cpp')).read_text()

def part(a, b):
    return source[source.index(a):source.index(b, source.index(a))]

out = ROOT/'build/native-touch-message'
out.mkdir(parents=True, exist_ok=True)
fixture = r'''#include <cstdint>
#include "runtime/hle/native_command_event.h"
#include "runtime/hle/native_cancel_event.h"
#include <cstdio>
#include <cstdlib>
#include <map>
#include <deque>
#include <mutex>
#include <condition_variable>
#include "runtime/hle/native_message_exports.h"
namespace hle = recomp::hle;
''' + part('struct Msg {', '// SetTimer:') + r'''
struct Thread {uint32_t tid=3;} thread;
Thread* CurrentThread(){return &thread;}
struct Window {uint32_t tid=3;bool dirty=false,visible=true,destroyed=false;uint32_t wndproc=0x1234;};
struct Timer {uint32_t hwnd,id,elapse,proc,tid;int64_t due;};
constexpr uint32_t WM_QUIT=0x12,WM_PAINT=0xf,WM_TIMER=0x113,WM_LBUTTONDOWN=0x201;
std::recursive_mutex g_mu;
std::condition_variable_any g_queue_cv;
std::map<uint32_t,Queue> g_queues;
std::map<uint32_t,Window> g_windows;
std::deque<Timer> g_timers;
uint32_t TickCount(){return 1234;}
int32_t g_mouse_x=120,g_mouse_y=140;
Window* Win(uint32_t hwnd){auto it=g_windows.find(hwnd);return it==g_windows.end()?nullptr:&it->second;}
std::map<uint32_t,uint32_t> memory;
void Wr32(uint32_t va,uint32_t v){memory[va]=v;}
''' + part('void PostTo(', '// Synchronous delivery') + part('void PutMsg(', '// Background runs') + r'''
''' + r'''using Ctx=recomp::Ctx;
uint32_t dispatched_token=0;
uint32_t Arg(Ctx& c,unsigned){return c.eax;}
uint32_t Rd32(uint32_t va){return memory[va];}
uint32_t CallGuest(Ctx&,uint32_t,std::initializer_list<uint32_t>){dispatched_token=0;return 88;}
uint32_t Send(uint32_t,uint32_t,uint32_t,uint32_t,uint64_t token=0){dispatched_token=token;return 77;}
#define HLE(module,name,count) uint32_t hle_##name(Ctx& c)
''' + part('HLE("user32.dll", DispatchMessageA, 1)', '// ---- hot keys') + r'''
void check(bool ok,const char* name){if(!ok){std::fprintf(stderr,"FAIL %s\n",name);std::exit(1);}std::printf("ok %s\n",name);}
int main(){
 g_windows[7]={};g_windows[8]={};
 Post(7,0x201,1,0x008c0078,true);
 Post(8,0x201,1,0x008c0078);
 Msg m{};
 check(!TakeMessage(9,0,0,false,&m),"filter miss retains queue");
 check(TakeMessage(7,0x201,0x201,false,&m)&&m.native_completed_tap,"peek preserves native source");
 check(TakeMessage(7,0x201,0x201,false,&m)&&m.native_completed_tap&&g_queues[3].msgs.size()==2,"repeated peek does not remove message");
 check(TakeMessage(8,0x201,0x201,true,&m)&&!m.native_completed_tap,"filtered unknown input stays unknown");
 check(TakeMessage(7,0,0,true,&m)&&m.native_completed_tap&&g_queues[3].msgs.empty(),"remove retains native source");
 check(m.native_touch_token!=0,"queued native input has stable identity");
 const auto token=m.native_touch_token;
 PutMsg(0x1000,m);
 check(memory.size()==7&&memory[0x1000]==7&&memory[0x1004]==0x201&&memory[0x1008]==1&&memory[0x100c]==0x008c0078&&memory[0x1010]==1234&&memory[0x1014]==120&&memory[0x1018]==140,"native metadata does not alter guest MSG ABI");
 recomp::hle::NativeMessageExports::Words words{7,0x201,1,0x008c0078,1234,120,140};
 check(g_queues[3].exports.lookup(0x1000,words)==token,"production PutMsg exports native identity");
 recomp::Ctx context{};context.eax=0x1000;
 check(hle_DispatchMessageA(context)==77&&dispatched_token==token,"actual Dispatch passes exported source to window callback");
 for(unsigned i=0;i<7;++i)memory[0x2000+i*4]=words[i];
 context.eax=0x2000;hle_DispatchMessageA(context);
 check(!dispatched_token,"actual Dispatch rejects copied MSG");
 context.eax=0x1000;memory[0x100c]^=1;hle_DispatchMessageA(context);
 check(!dispatched_token,"actual Dispatch rejects modified MSG");
 memory[0x100c]^=1;hle_DispatchMessageA(context);
 check(!dispatched_token,"actual Dispatch does not revive observed modified source");
 Msg unknown=m;unknown.native_touch_token=0;unknown.native_completed_tap=false;
 PutMsg(0x1000,unknown);
 check(!g_queues[3].exports.lookup(0x1000,words),"production unknown PutMsg retires identity");
 g_windows[7].tid=4;
 Post(7,0x201,1,0,true);
 check(!TakeMessage(7,0,0,true,&m),"message goes to owner thread");
 thread.tid=4;
 check(TakeMessage(7,0,0,true,&m)&&m.native_completed_tap,"owner receives native metadata");
 return 0;
}
'''
p = out/'messages.cpp'
p.write_text(fixture)
cmd = ['xcrun','clang++','-std=c++20','-O2','-flto','-Wl,-ld_classic',
       '-Wall','-Wextra','-Werror','-fsanitize=address,undefined',
       '-fno-sanitize-recover=all','-I'+str(X86/'src'),'-I'+str(ROOT/'tools/ios-media/include'),str(p),'-o',str(out/'test')]
print('compile:', repr(cmd), flush=True)
subprocess.run(cmd, check=True, timeout=60)
sys.exit(subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),
                        '--seconds','10','--threads','8',str(out/'test')], timeout=15).returncode)
