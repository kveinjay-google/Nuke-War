#!/usr/bin/env python3
"""Exercise the passive watcher on the pinned SDL queue, without a window."""
from pathlib import Path
import os
import subprocess
import sys

ROOT = Path(os.environ.get('REFROZEN_ROOT',Path(__file__).resolve().parents[1]))
source = Path(os.environ.get('REFROZEN_X86RECOMP', ROOT/'tools/x86recomp')).parent/'platform/ios/game' if 'REFROZEN_X86RECOMP' in os.environ else ROOT/'platform/ios/game'
out = ROOT/'build/mouse-diagnostic-tests'
out.mkdir(parents=True, exist_ok=True)
fixture = r'''
#include "MouseDiagnostics.h"
#include <cstdlib>
#include <cstring>
#include <string>
#include <unistd.h>
void check(bool ok,const char* name){if(!ok){fprintf(stdout,"FAIL %s\n",name);exit(1);}}
int main(){
 check(SDL_Init(SDL_INIT_EVENTS),"SDL events initialized");
 FILE* log=tmpfile();check(log!=nullptr,"open capture");
 check(dup2(fileno(log),STDERR_FILENO)>=0,"capture stderr");
 check(SDL_AddEventWatch(RFDiagnosticMouseEvent,nullptr),"install watcher");
 SDL_Event input{};input.type=SDL_EVENT_MOUSE_BUTTON_DOWN;
 input.button.which=42;input.button.windowID=7;input.button.button=SDL_BUTTON_LEFT;
 input.button.down=true;input.button.clicks=1;input.button.x=125.5f;input.button.y=88.25f;
 check(SDL_PushEvent(&input),"push physical down");
 input.type=SDL_EVENT_MOUSE_BUTTON_UP;input.button.down=false;
 check(SDL_PushEvent(&input),"push physical up");
 SDL_Event key{};key.type=SDL_EVENT_TEXT_INPUT;key.text.text="private-text-marker";
 check(SDL_PushEvent(&key),"push private text");
 SDL_Event output{};unsigned edges=0;
 while(SDL_PollEvent(&output)){
  if(output.type==SDL_EVENT_MOUSE_BUTTON_DOWN||output.type==SDL_EVENT_MOUSE_BUTTON_UP){
   check(output.button.which==42&&output.button.windowID==7&&output.button.button==SDL_BUTTON_LEFT&&output.button.x==125.5f&&output.button.y==88.25f,"watcher preserves placement coordinates");
   ++edges;
  }
 }
 check(edges==2,"watcher does not consume input");
 fflush(stderr);fseek(log,0,SEEK_SET);std::string captured;char buf[1024];
 while(auto n=fread(buf,1,sizeof(buf),log))captured.append(buf,n);
 check(captured.find("edge=down")!=std::string::npos&&captured.find("edge=up")!=std::string::npos,"both mouse edges recorded");
 check(captured.find("device=42 window=7 button=1 clicks=1 xy=125.50,88.25")!=std::string::npos,"mouse identity and position recorded");
 check(captured.find("private-text-marker")==std::string::npos,"typed text excluded");
 SDL_RemoveEventWatch(RFDiagnosticMouseEvent,nullptr);SDL_Quit();fclose(log);
 puts("PASS passive physical mouse diagnostics");
}
'''
(out/'fixture.cpp').write_text(fixture)
cmd = ['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Werror',
       '-I'+str(source),'-I'+str(ROOT/'tools/ios-media/.sources/SDL3-3.4.18/include'),
       str(out/'fixture.cpp'),str(ROOT/'build/touch-sdl-host/libSDL3.a')]
for framework in ['CoreFoundation','Foundation','CoreServices','IOKit','Carbon','CoreVideo',
                  'GameController','UniformTypeIdentifiers','AVFoundation','CoreMedia','QuartzCore','AppKit']:
    cmd += ['-framework',framework]
cmd += ['-liconv','-o',str(out/'test')]
subprocess.run(cmd,check=True,timeout=60)
sys.exit(subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),
                        '--seconds','10','--threads','16',str(out/'test')],timeout=15).returncode)
