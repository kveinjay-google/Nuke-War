#!/usr/bin/env python3
"""Execute the production test-input parser against pinned SDL, without UI/device."""
from pathlib import Path
import os, subprocess, sys
ROOT = Path(__file__).resolve().parents[1]
X86 = Path(os.environ.get('REFROZEN_X86RECOMP', ROOT/'tools/x86recomp'))
source = Path(os.environ.get('REFROZEN_TEST_INPUT_SOURCE', X86/'src/runtime/hle/user32_window.cpp')).read_text()
start = source.index('  auto motion = ', source.index('void InjectTestInput()'))
end = source.index('  auto by_time = ', start)
out = ROOT/'build/native-test-input'
out.mkdir(parents=True, exist_ok=True)
fixture = r'''#include "runtime/hle/native_touch_event.h"
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#define WarnF(...) ((void)0)
namespace hle = recomp::hle;
constexpr Sint32 kTestShot=1;
constexpr SDL_MouseID kTestPointer=0xD51D51;
struct TestEvent {double t; SDL_Event e;};
void check(bool ok,const char* name){if(!ok){std::fprintf(stderr,"FAIL %s\n",name);std::exit(1);}std::printf("ok %s\n",name);}
int main(){
 check(SDL_Init(SDL_INIT_EVENTS),"SDL events init");
 std::vector<TestEvent> q;
''' + source[start:end] + r'''
 char physical[]="1 click left";parse(physical,0);
 check(q.size()==2 && q[0].e.type==SDL_EVENT_MOUSE_BUTTON_DOWN,"physical click unchanged");
 SDL_Event decoded{};bool completed=false;
 check(!hle::DecodeNativeTouchButton(q[0].e,&decoded,&completed),"physical click has no native provenance");
 q.clear();char native[]="2 native-tap 120.5 140.25";parse(native,0);
 check(q.size()==3,"native tap moves before two edges");
 check(q[0].e.type==SDL_EVENT_MOUSE_MOTION && q[0].e.motion.which==SDL_TOUCH_MOUSEID && q[0].e.motion.x==120.5f && q[0].e.motion.y==140.25f,"native motion owns absolute position");
 check(q[0].t==2 && q[1].t==2.04 && q[2].t==2.12,"native tap timing");
 // The injector binds the live window just before delivery, as for other input.
 for(auto& event:q) event.e.button.windowID=7;
 check(hle::DecodeNativeTouchButton(q[1].e,&decoded,&completed)&&completed&&decoded.button.down,"native down is completed tap");
 check(decoded.button.button==SDL_BUTTON_LEFT&&decoded.button.x==120.5f&&decoded.button.y==140.25f,"native position and button");
 check(hle::DecodeNativeTouchButton(q[2].e,&decoded,&completed)&&!completed&&!decoded.button.down,"native release cannot command");
 for(const char* text:{"3 native-tap nan 3","3 native-tap 1 inf","3 native-tap 3x 2","3 native-tap 1","3 native-tap 1e99 2"}){
  q.clear();char line[128];std::strcpy(line,text);parse(line,0);check(q.empty(),"invalid native coordinates rejected");
 }
 q.clear();char relative[]="+0.5 native-tap 1 2";parse(relative,4);
 check(q.size()==3&&q[0].t==4.5,"follow-file relative time preserved");
 SDL_Quit();return 0;
}
'''
(out/'test.cpp').write_text(fixture)
frameworks=['CoreFoundation','Foundation','CoreServices','IOKit','Carbon','CoreVideo','GameController','UniformTypeIdentifiers','AVFoundation','CoreMedia','QuartzCore','AppKit']
cmd=['xcrun','clang++','-std=c++20','-O2','-flto','-Wl,-ld_classic','-Wall','-Wextra','-Werror','-I'+str(X86/'src'),'-I'+str(ROOT/'tools/ios-media/.sources/SDL3-3.4.18/include'),str(out/'test.cpp'),str(ROOT/'build/touch-sdl-host/libSDL3.a')]
for framework in frameworks:cmd+=['-framework',framework]
cmd+=['-liconv','-o',str(out/'test')]
subprocess.run(cmd,check=True,timeout=90)
raise SystemExit(subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','16',str(out/'test')],timeout=15).returncode)
