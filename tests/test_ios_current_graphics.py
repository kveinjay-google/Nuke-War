#!/usr/bin/env python3
"""Compile the real GL visitor and deletion handler with recording ownership boundaries."""
from pathlib import Path
import os,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
runtime=Path(os.environ.get('REFROZEN_GRAPHICS_RUNTIME',ROOT/'tools/x86recomp/src'))
text=(runtime/'runtime/hle/opengl32.cpp').read_text()
visitor=text[text.index('bool VisitCurrentGLDevice('):text.index('\n}  // namespace recomp::hle',text.index('bool VisitCurrentGLDevice('))]
a=text.index('HLE("opengl32.dll", wglDeleteContext, 1) {');b=text.index('\nHLE(',a+1)
delete=text[a:b].replace('HLE("opengl32.dll", wglDeleteContext, 1)','uint32_t Delete(uint32_t c)').replace('Arg(c, 0)','c')
out=ROOT/'build/current-graphics-tests';out.mkdir(parents=True,exist_ok=True)
(out/'test.cpp').write_text(r'''
#include "runtime/hle/current_graphics.h"
#include <cstdint>
#include <map>
#include <memory>
#include <mutex>
#include <thread>
#include <cstdio>
#include <cstdlib>
void check(bool b,const char* why){if(!b){fprintf(stderr,"FAIL %s\n",why);exit(1);}}
bool destroyed=false,observed=false;unsigned visits=0;
namespace recomp::gfx {class Device {public:~Device(){destroyed=true;check(observed,"destruction observer runs before graphics device destruction");}};}
namespace recomp::hle {
struct GL {int Width(){return 800;}int Height(){return 600;}};
struct GlContext {std::unique_ptr<gfx::Device> dev;std::unique_ptr<GL> gl;};
thread_local GlContext* t_current=nullptr;thread_local uint32_t t_current_hglrc=0,t_current_dc=0;
std::mutex g_mu;std::map<uint32_t,std::unique_ptr<GlContext>> g_contexts;
@VISITOR@
@DELETE@
}
void visit(recomp::gfx::Device&,int w,int h){check(w==800&&h==600,"original framebuffer dimensions");++visits;}
int main(){using namespace recomp::hle;
 check(!VisitCurrentGLDevice(visit)&&visits==0,"no current context makes no visit");
 auto context=std::make_unique<GlContext>();t_current=context.get();
 check(!VisitCurrentGLDevice(visit),"incomplete context makes no visit");
 context->dev=std::make_unique<recomp::gfx::Device>();context->gl=std::make_unique<GL>();
 check(!VisitCurrentGLDevice(nullptr),"null visitor makes no visit");
 check(VisitCurrentGLDevice(visit)&&visits==1,"complete context makes synchronous visit");
 std::thread peer([]{check(!VisitCurrentGLDevice(visit),"graphics ownership stays thread local");});peer.join();
 nativeDeviceDestroyObserver.store(+[](recomp::gfx::Device&){check(!destroyed,"live device during destruction observer");observed=true;});
 t_current_hglrc=7;t_current_dc=9;g_contexts[7]=std::move(context);
 check(Delete(8)==0&&!observed,"unknown context leaves resources intact");
 check(Delete(7)==1&&observed&&destroyed&&!t_current&&!t_current_hglrc&&!t_current_dc,"deletion clears TLS and owned resources");
 check(!VisitCurrentGLDevice(visit)&&visits==1,"deleted context cannot be visited");
 puts("PASS O2 current graphics owner, dimensions and destruction ordering");
}
'''.replace('@VISITOR@',visitor).replace('@DELETE@',delete))
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Werror','-fsanitize=address,undefined','-I'+str(runtime),str(out/'test.cpp'),'-o',str(out/'test')],check=True,timeout=40)
subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'test')],check=True,timeout=15)
