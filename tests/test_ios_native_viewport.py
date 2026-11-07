#!/usr/bin/env python3
"""Execute the native boundary at O2; original game entry is a recording callee."""
from pathlib import Path
import os,subprocess,sys
root=Path(__file__).resolve().parents[1]
out=root/'build/native-viewport-tests';(out/'shim/runtime').mkdir(parents=True,exist_ok=True)
(out/'shim/runtime/runtime.h').write_text('''#pragma once
#include <cstdint>
namespace recomp {struct Ctx{uint32_t ecx=0,esp=0,eax=0;};uint32_t Rd32(uint32_t);void Wr32(uint32_t,uint32_t);}
''')
(out/'test.cpp').write_text(r'''
#include "HudPresentation.h"
#include "PortraitLayout.h"
namespace refrozen::ios::portraits {void apply(recomp::Ctx&) {}}
#include "runtime/runtime.h"
#include <map>
#include <bit>
#include <cstdio>
#include <cstdlib>
using namespace refrozen::ios;
std::map<uint32_t,uint32_t> m;
void check(bool ok,const char* why){if(!ok){fprintf(stderr,"FAIL %s\n",why);exit(1);}}
uint32_t bits(float f){return std::bit_cast<uint32_t>(f);}
namespace recomp {uint32_t Rd32(uint32_t p){return m.at(p);}void Wr32(uint32_t p,uint32_t v){m[p]=v;}}
uint32_t expectedLayout=0;bool expand=false,fail=false;unsigned calls=0;
bool rendered=false;unsigned captures=0;
namespace recomp::gfx {class Device {};}
namespace refrozen::ios::hud {void captureWorld(recomp::gfx::Device&,int w,int h){check(rendered&&w==800&&h==600,"world snapshot runs after original world render");++captures;}}
namespace recomp::hle {bool VisitCurrentGLDevice(void(*f)(gfx::Device&,int,int)){gfx::Device device;f(device,800,600);return true;}}
namespace recomp::gen {
void f_6F39C090(Ctx&);void f_6F6081C0(Ctx&);
void f_6F39C090_lifted(Ctx& c){++calls;auto p=Rd32(c.esp+12);
 check(Rd32(p)==(expand?0:bits(.13f)),"original update receives native extended rectangle");
 check(Rd32(c.ecx+0xf8)==(expand?0:expectedLayout),"world layout follows native viewport");
 for(unsigned i=0;i<4;++i)Wr32(c.ecx+0x12c+i*4,Rd32(p+i*4));
 check(Rd32(0x11b4)==0x9000,"controller never disabled");
 c.eax=42;c.esp+=16;if(fail)throw 7;
}
void f_6F6081C0_lifted(Ctx&){++calls;rendered=true;}
}
int main(){
 m[0x6fab4f80]=0x1000;m[0x13bc]=0x2000;m[0x13c8]=0x3000;m[0x13fc]=0x4000;m[0x11b4]=0x9000;
 m[0x500c]=0x6000;
 for(auto p:{0x6000u,0x20f8u}){m[p]=bits(.13f);m[p+4]=0;m[p+8]=bits(.58f);m[p+12]=bits(.8f);}
 m[0x20f8]=0; // Real CWorldFrame starts with zero layout bottom; parent clip is .13.
 recomp::Ctx c{0x2000,0x5000,0};
 hud::requested=false;recomp::gen::f_6F39C090(c);check(c.eax==42&&c.esp==0x5010,"original ABI preserved");
 expand=true;hud::requested=true;c.esp=0x5000;recomp::gen::f_6F39C090(c);
 check(std::abs(hud::normalWorldBottom.load()-.13f)<1e-7,"normal clip comes from parent, not zero frame layout");
 check(hud::nativeExpanded.load(),"successful native update publishes expansion");check(m[0x6000]==bits(.13f),"shared parent rectangle restored");check(m[0x212c]==0,"expanded clip survives for rendering and hit tests");
 check(m[0x20fc]==0&&m[0x2100]==bits(.58f)&&m[0x2104]==bits(.8f),"left top right unchanged");
 m[0x6000]=0; // Original parent layout recomputes from expanded child on later updates.
 c.esp=0x5000;recomp::gen::f_6F39C090(c);
 check(std::abs(hud::normalWorldBottom.load()-.13f)<1e-7,"repeated expansion retains original lens baseline");
 check(m[0x6000]==0,"caller-owned recomputed rectangle restored");
 c.esp=0x5000;fail=true;try{recomp::gen::f_6F39C090(c);check(false,"guest exception propagated");}catch(int x){check(x==7,"same guest exception");}
 check(!hud::nativeExpanded.load(),"failed update never publishes expanded frame");check(m[0x6000]==0,"parent rectangle restored during unwind");fail=false;
 check(!hud::preparingViewport,"preparing scope restored during unwind");
 expand=false;hud::requested=false;c.esp=0x5000;recomp::gen::f_6F39C090(c);
 check(m[0x20f8]==expectedLayout&&m[0x212c]==bits(.13f),"restoring HUD restores native bounds");
 m[0x6000]=bits(.13f);m[0x13fc]=0;hud::requested=true;c.esp=0x5000;recomp::gen::f_6F39C090(c);
 check(m[0x20f8]==expectedLayout,"loading screen never expands");
 m[0x13fc]=0x4000;m[0x600c]=bits(-.8f);expand=false;c.esp=0x5000;recomp::gen::f_6F39C090(c);
 check(!hud::nativeExpanded.load(),"invalid rectangle never expands");
 hud::compositor.store(+[](recomp::gfx::Device&,int,int){});rendered=false;
 recomp::gen::f_6F6081C0(c);check(captures==1,"world render visits current graphics owner");
 hud::compositor=nullptr;recomp::gen::f_6F6081C0(c);check(captures==1,"disabled compositor never captures world");
 puts("PASS O2 native viewport ABI, bounds, restore and exception cleanup");
}
''')
source=Path(os.environ.get('REFROZEN_VIEWPORT_SOURCE',root/'platform/ios/game/HudViewport.cpp'))
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Werror','-fsanitize=address,undefined','-I'+str(out/'shim'),'-I'+str(root/'tools/x86recomp/src'),'-I'+str(root/'platform/ios/game'),str(out/'test.cpp'),str(source),'-o',str(out/'test')],check=True,timeout=40)
subprocess.run([sys.executable,'-I',str(root/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'test')],check=True,timeout=15)
