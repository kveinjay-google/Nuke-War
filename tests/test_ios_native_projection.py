#!/usr/bin/env python3
"""O2 camera boundary: pixel aspect, fixed focal length and guest ABI/unwind."""
from pathlib import Path
import os,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
source=Path(os.environ.get('REFROZEN_PROJECTION_SOURCE',ROOT/'platform/ios/game'))
out=ROOT/'build/native-projection-tests';(out/'shim/runtime').mkdir(parents=True,exist_ok=True)
(out/'shim/runtime/runtime.h').write_text('''#pragma once
#include <cstdint>
namespace recomp {struct Ctx{uint32_t ecx=0,esp=0,eax=0;};uint32_t Rd32(uint32_t);void Wr32(uint32_t,uint32_t);}
''')
(out/'shim/runtime/hle').mkdir(exist_ok=True)
(out/'shim/runtime/hle/current_graphics.h').write_text('''#pragma once
namespace recomp::gfx {class Device;}
namespace recomp::hle {bool VisitCurrentGLDevice(void(*)(gfx::Device&,int,int));}
''')
(out/'test.cpp').write_text(r'''
#include "HudPresentation.h"
#include "runtime/runtime.h"
#include <map>
#include <bit>
#include <cstdio>
#include <cstdlib>
using namespace refrozen::ios;
std::map<uint32_t,uint32_t> m;
void check(bool ok,const char* why){if(!ok){fprintf(stderr,"FAIL %s\n",why);exit(1);}}
uint32_t bits(float f){return std::bit_cast<uint32_t>(f);}float num(uint32_t p){return std::bit_cast<float>(m.at(p));}
namespace recomp {uint32_t Rd32(uint32_t p){return m.at(p);}void Wr32(uint32_t p,uint32_t v){m[p]=v;}}
bool expand=false,fail=false,correctAspect=false,hasContext=true;
unsigned observed=0;double oldHeight=.45,newHeight=.58;int pixelsW=0,pixelsH=0;
namespace recomp::gfx {class Device {};}
namespace recomp::hle {
bool VisitCurrentGLDevice(void(*visit)(gfx::Device&,int,int)){
 if(!hasContext)return false;
 static gfx::Device device;
 visit(device,pixelsW,pixelsH);
 return true;
}
}
namespace refrozen::ios::popup {void cameraUpdated(uint32_t p){check(p==0x212c||p==0x6face6b4||p==0x500c,"original rectangle observer");check(num(p+12)==.8f,"observer sees restored viewport");++observed;}}
namespace recomp::gen {
void f_6F4E6C80(Ctx&);
void f_6F4E6C80_lifted(Ctx& c){
 const double diagonal=num(c.ecx+0x114),oldFov=.9f,width=.8f;
 // 1.26a instruction audit independently gives Pxx=1/(aspect*tan(diagonal/(2*sqrt(1+aspect²)))).
 auto focal=[](double angle,double aspect){return 1/(aspect*std::tan(angle/(2*std::hypot(1.,aspect))));};
 if(expand&&!correctAspect)check(std::abs(focal(diagonal,width/newHeight)-focal(oldFov,width/oldHeight))<1e-5,"horizontal focal length never zooms");
 else if(!expand&&!correctAspect)check(diagonal==oldFov,"normal camera FOV unchanged");
 const uint32_t rectangle=Rd32(c.esp+4);
 const double aspect=(num(rectangle+12)-num(rectangle+4))/(num(rectangle+8)-num(rectangle));
 const double legacyAspect=width/(num(rectangle+8)-num(rectangle));
 if(correctAspect){
  const double displayWidth=pixelsW;
  const double displayHeight=pixelsH*(num(rectangle+8)-num(rectangle))/.6;
  // A unit offset at fixed depth must span the same pixels along camera X/Y.
  check(std::abs(displayWidth/aspect/displayHeight-1)<1e-6,"world camera has square pixels");
  const double expectedVertical=expand?
    legacyAspect*focal(oldFov,width/oldHeight):
    legacyAspect*focal(oldFov,legacyAspect);
  check(std::abs(aspect*focal(diagonal,aspect)-expectedVertical)<1e-5,"legacy vertical focal length preserved");
 }else check(std::abs(aspect-legacyAspect)<1e-7,"legacy viewport aspect unchanged");
 c.esp+=8;c.eax=42;if(fail)throw 7;
}
}
int main(){
 m[0x6fab4f80]=0x1000;m[0x13bc]=0x2000;m[0x5004]=0x212c;m[0x2140]=0x7000;m[0x7114]=bits(.9f);
 m[0x212c]=0;m[0x2130]=0;m[0x2134]=bits(.58f);m[0x2138]=bits(.8f);
 recomp::Ctx c{0x7000,0x5000,0};hud::requested=false;recomp::gen::f_6F4E6C80(c);
 check(c.eax==42&&c.esp==0x5008,"original camera ABI preserved");
 expand=true;hud::requested=true;hud::nativeExpanded=true;hud::normalWorldBottom=.13f;
 for(float height:{.58f,.6f,.5f}){newHeight=height;oldHeight=double(height)-.13f;m[0x2134]=bits(height);c.esp=0x5000;recomp::gen::f_6F4E6C80(c);check(num(0x7114)==.9f,"temporary camera FOV restored");}
 fail=true;c.esp=0x5000;try{recomp::gen::f_6F4E6C80(c);check(false,"guest exception propagated");}catch(int x){check(x==7,"same camera exception");}
 check(num(0x7114)==.9f&&observed==4,"FOV restored and observer skipped on unwind");
 fail=false;hud::nativeExpanded=false;hud::preparingViewport=true;c.esp=0x5000;recomp::gen::f_6F4E6C80(c);
 hud::preparingViewport=false;expand=false;c.esp=0x5000;recomp::gen::f_6F4E6C80(c);
 check(hud::expandedFov(.9,.8,.45,.45)==.9,"equal viewport leaves lens unchanged");
 check(hud::expandedFov(.9,.8,0,.58)==.9&&hud::expandedFov(.9,.8,.6,.58)==.9,"invalid expansion leaves lens unchanged");
 expand=true;hud::nativeExpanded=true;m[0x5004]=0x6face6b4;
 for(unsigned i=0;i<4;++i)m[0x6face6b4+i*4]=m[0x212c+i*4];
 c.esp=0x5000;recomp::gen::f_6F4E6C80(c);
 check(num(0x7114)==.9f,"world global-rectangle path restores camera FOV");
 // Resize, reduced-quality pixel sizes, and a native 4:3 control.
 hud::requested=false;expand=false;hud::nativeExpanded=false;
 for(const auto& size:{std::pair{2868,1320},{2294,1056},{1920,1080},{2360,1640},{2048,1536}}){
  pixelsW=size.first;pixelsH=size.second;correctAspect=true;c.esp=0x5000;
  recomp::gen::f_6F4E6C80(c);
 }
 pixelsW=2868;pixelsH=1320;hud::nativeExpanded=true;expand=true;
 c.esp=0x5000;recomp::gen::f_6F4E6C80(c);
 fail=true;c.esp=0x5000;try{recomp::gen::f_6F4E6C80(c);check(false,"wide camera exception propagated");}catch(int x){check(x==7,"same camera exception");}
 check(num(0x7114)==.9f&&num(0x6face6b4+12)==.8f,"wide camera restores input on unwind");
 fail=false;expand=false;hud::nativeExpanded=false;correctAspect=false;
 m[0x5004]=0x500c;for(unsigned i=0;i<4;++i)m[0x500c+i*4]=m[0x212c+i*4];
 c.esp=0x5000;recomp::gen::f_6F4E6C80(c);
 m[0x5004]=0x212c;hasContext=false;c.esp=0x5000;recomp::gen::f_6F4E6C80(c);
 hasContext=true;pixelsH=0;c.esp=0x5000;recomp::gen::f_6F4E6C80(c);
 puts("PASS O2 device aspect, camera focal length, prepare/render, ABI and unwind");
}
''')
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Werror','-DREFROZEN_IOS=1','-fsanitize=address,undefined','-I'+str(out/'shim'),'-I'+str(source),str(out/'test.cpp'),str(source/'CommandPopupCamera.cpp'),'-o',str(out/'test')],check=True,timeout=40)
subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'test')],check=True,timeout=15)
