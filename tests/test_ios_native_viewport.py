#!/usr/bin/env python3
"""Execute the native boundary at O2; original game entry is a recording callee."""
from pathlib import Path
import os,subprocess,sys
root=Path(__file__).resolve().parents[1]
out=root/'build/native-viewport-tests';(out/'shim/runtime').mkdir(parents=True,exist_ok=True)
(out/'shim/runtime/runtime.h').write_text('''#pragma once
#include <cstdint>
#include <initializer_list>
namespace recomp {struct Ctx{uint32_t ecx=0,esp=0,eax=0;};uint32_t Rd32(uint32_t);void Wr32(uint32_t,uint32_t);extern void* g_proc;bool EvalGuestExpr(const char*,uint32_t*);void CallGuest(Ctx&,uint32_t,std::initializer_list<uint32_t>);}
''')
(out/'test.cpp').write_text(r'''
#include "HudPresentation.h"
#include "PortraitLayout.h"
namespace refrozen::ios::portraits {void apply(recomp::Ctx&,int,int) {}}
#include "runtime/runtime.h"
#include <map>
#include <bit>
#include <cstdio>
#include <cstdlib>
using namespace refrozen::ios;
std::map<uint32_t,uint32_t> m;
void check(bool ok,const char* why){if(!ok){fprintf(stderr,"FAIL %s\n",why);exit(1);}}
uint32_t bits(float f){return std::bit_cast<uint32_t>(f);}
namespace recomp {
void* g_proc=(void*)1;
bool EvalGuestExpr(const char* expr,uint32_t* value){
 unsigned p=0;
 if(sscanf(expr,"[0x%x]",&p)!=1||!m.contains(p))return false;
 *value=m.at(p);return true;
}
uint32_t Rd32(uint32_t p){return m.at(p);}void Wr32(uint32_t p,uint32_t v){m[p]=v;}}
uint32_t expectedLayout=0;bool expand=false,fail=false;unsigned calls=0;
int width=800,height=600;unsigned refreshes=0;bool resolveFail=false;float resolvedX=0,resolvedWidth=0,consoleRootX=0;
bool rendered=false;unsigned captures=0;
namespace recomp::gfx {class Device {};}
namespace refrozen::ios::hud {void captureWorld(recomp::gfx::Device&,int w,int h){check(rendered&&w==800&&h==600,"world snapshot runs after original world render");++captures;}}
namespace recomp::hle {bool VisitCurrentGLDevice(void(*f)(gfx::Device&,int,int)){gfx::Device device;f(device,width,height);return true;}}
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
void f_6F6058F0(Ctx&);
void f_6F606770(Ctx&);
float gridX=0;
void f_6F606770_lifted(Ctx& c){gridX=std::bit_cast<float>(Rd32(c.esp+16));}
void f_6F6058F0_lifted(Ctx& c){
 const auto point=Rd32(c.ecx+8)?Rd32(c.ecx+8):Rd32(c.ecx+16);
 resolvedX=std::bit_cast<float>(Rd32(point+(Rd32(point)==0x6f970758?4:12)));
 resolvedWidth=std::bit_cast<float>(Rd32(c.ecx+0x58));
 if(resolveFail)throw 7;
}
}
namespace recomp {
void CallGuest(Ctx& c,uint32_t entry,std::initializer_list<uint32_t> args){
 if(entry==0x6f605cc0){
  check(c.ecx==0x12000&&args.size()==1&&*args.begin()==0,"refresh absolute inventory root");
  gen::f_6F6058F0(c);
  return;
 }
 check(entry==0x6f6067f0&&(c.ecx==0xa000||c.ecx==0xe0b4||c.ecx==0x140b4)&&args.size()==2&&*args.begin()==0x10b4,"refresh pinned console root");
 ++refreshes;
 gen::f_6F6058F0(c);
 if(c.ecx==0xa000)consoleRootX=resolvedX;
 c.eax=99;
}
}
int main(){
 m[0x6fab4f80]=0x1000;m[0x13bc]=0x2000;m[0x13c8]=0x3000;m[0x13fc]=0x4000;m[0x11b4]=0x9000;
 m[0x11cc]=0;m[0x1428]=0;m[0x13c4]=0;m[0x141c]=0;m[0x13c0]=0;m[0x13f4]=0;m[0x1424]=0;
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
 m[0x1428]=0xa000;
 m[0x141c]=0xe000;m[0xe0bc]=0xf000;m[0xe10c]=0;
 m[0xf000]=0x6f97076c;m[0xf004]=0x10b4;m[0xf008]=0;m[0xf00c]=0;
 m[0xa054]=1;m[0xa058]=0;m[0xa008]=0xb000;
 m[0xb000]=0x6f97076c;m[0xb004]=0x10b4;m[0xb008]=0;m[0xb00c]=0;
 width=2868;height=1320;c.eax=13;
 recomp::gen::f_6F6081C0(c);
 check(refreshes==2&&c.eax==13&&c.ecx==0x2000,"drawable refresh preserves original context");
 check(std::abs(consoleRootX-.4f*(1-1760.f/2868))<1e-6f&&m[0xb00c]==0,"console root is inset and authored anchor restored");
 m[0xc008]=0xd000;m[0xc058]=bits(.08f);m[0xd000]=0x6f97076c;
 m[0xd004]=0xa000;m[0xd008]=0;m[0xd00c]=bits(.04f);
 c.ecx=0xc000;
 resolveFail=true;
 try{recomp::gen::f_6F6058F0(c);check(false,"layout exception must propagate");}catch(int){}
 check(std::abs(resolvedWidth-.08f*1760/2868)<1e-6f&&std::abs(resolvedX-.04f*1760/2868)<1e-6f,
       "child width and anchor scale together");
 check(m[0xc058]==bits(.08f)&&m[0xd00c]==bits(.04f),"authored child data restored on unwind");
 resolveFail=false;
 // A real CUberToolTipWar3 owns its CLayoutFrame at +0, unlike UI+B4.
 // Its text engine has already measured the authored paragraph width .21.
 // Keep that width and padding when resolving, so cached line height agrees.
 m[0x11cc]=0x17000;m[0x17008]=0x18000;m[0x17058]=bits(.22f);
 m[0x18000]=0x6f97076c;m[0x18004]=0xa000;m[0x18008]=8;m[0x1800c]=bits(-.005f);
 m[0xd004]=0x17000;m[0xd00c]=bits(.005f);m[0xc058]=bits(.21f);
 resolveFail=false;recomp::gen::f_6F6058F0(c);
 check(resolvedWidth==.21f&&resolvedX==.005f,"tooltip text retains measured width and padding");
 c.ecx=0x17000;recomp::gen::f_6F6058F0(c);
 check(resolvedWidth==.22f&&resolvedX==-.005f,"tooltip root keeps measured dimensions");
 c.ecx=0xc000;resolveFail=true;
 try{recomp::gen::f_6F6058F0(c);check(false,"tooltip exception must propagate");}catch(int x){check(x==7,"tooltip exception preserved");}
 check(m[0xc058]==bits(.21f)&&m[0xd00c]==bits(.005f),"tooltip data unchanged during unwind");
 resolveFail=false;m[0x11cc]=0;m[0xd004]=0xa000;m[0xd00c]=bits(.04f);
 // The five ConsoleUI top textures use one top edge anchor and height .032.
 m[0xc05c]=bits(.032f);m[0xc058]=bits(.256f);
 for(auto anchor:{0u,2u}){
  const float x=anchor==0?.256f:-.032f;
  m[0xc008]=anchor==0?0xd000:0;m[0xc010]=anchor==2?0xd000:0;
  m[0xd008]=anchor;m[0xd00c]=bits(x);
  recomp::gen::f_6F6058F0(c);
  const float inset=.4f*(1-1760.f/2868);
  check(resolvedWidth==.256f&&std::abs(resolvedX-(x+(anchor==0?-inset:inset)))<1e-6f,
        "top artwork uses original full-width edge coordinates");
  check(m[0xd00c]==bits(x),"top texture authored anchor restored");
 }
 m[0xc008]=0xd000;m[0xc010]=0;m[0xc05c]=0;m[0xc058]=bits(.08f);
 m[0xd008]=0;m[0xd00c]=bits(.04f);
 m[0xd004]=0x10b4;recomp::gen::f_6F6058F0(c);
 check(resolvedWidth==.08f&&resolvedX==.04f,"non-console layout retains authored geometry");
 m[0x13c0]=0xc000-0xb4;c.ecx=0x2000;recomp::gen::f_6F6081C0(c);
 c.ecx=0xc000;m[0xd004]=0xe0b4;recomp::gen::f_6F6058F0(c);
 check(std::abs(resolvedX-(.4f*(1-1760.f/2868)+.04f*1760/2868))<1e-6f,
       "minimap container descendants share console scale");
 m[0x13c4]=0x11000;m[0x1114c]=0x12000;m[0x12008]=0x13000;
 m[0x12058]=bits(.08f);m[0x13000]=0x6f970758;m[0x13004]=bits(.8f);
 c.ecx=0x2000;recomp::gen::f_6F6081C0(c);
 check(std::abs(resolvedX-(.4f*(1-1760.f/2868)+.8f*1760/2868))<1e-6f&&
       m[0x13004]==bits(.8f),"absolute inventory anchor follows console and is restored");
 m[0x1424]=0x14000;m[0x140bc]=0xf000;m[0x1410c]=0;
 m[0x13f4]=0x15000-0xb4;m[0x15008]=0x16000;m[0x15058]=bits(.08f);
 m[0x16000]=0x6f97076c;m[0x16004]=0x140b4;m[0x16008]=0;m[0x1600c]=bits(.04f);
 c.ecx=0x2000;recomp::gen::f_6F6081C0(c);
 c.ecx=0x15000;recomp::gen::f_6F6058F0(c);
 check(std::abs(resolvedX-(.4f*(1-1760.f/2868)+.04f*1760/2868))<1e-6f&&
       std::abs(resolvedWidth-.08f*1760/2868)<1e-6f,"portrait model follows console while its host stays full width");
 c.esp=0x5000;
 for(uint32_t caller:{0x6f612520u,0x6f61276cu}){
  m[0x5000]=caller;m[0x5008]=0xa000;m[0x5010]=bits(.02f);
  recomp::gen::f_6F606770(c);
  check(std::abs(recomp::gen::gridX*1760/2868-.02f)<1e-6f&&m[0x5010]==bits(.02f),
        "grid offsets scale once and guest argument is restored");
 }
 m[0x5008]=0x10b4;recomp::gen::f_6F606770(c);
 check(recomp::gen::gridX==.02f,"non-console grid offset stays unchanged");
 width=1600;height=1200;c.ecx=0x2000;recomp::gen::f_6F6081C0(c);
 check(refreshes==12&&resolvedX==.8f&&consoleRootX==0,"return to four-by-three restores console anchors");
 // Text wrapping is independent of the console scale at common device ratios.
 // Reuse the original font engine's measured dimensions, including 4:3 (scale 1).
 for(const auto size:{std::pair{1600,1200},std::pair{1920,1080},std::pair{2868,1320}}){
  width=size.first;height=size.second;c.ecx=0x2000;recomp::gen::f_6F6081C0(c);
  m[0x11cc]=0x17000;m[0xd004]=0x17000;m[0xd00c]=bits(.005f);m[0xc058]=bits(.21f);
  c.ecx=0xc000;recomp::gen::f_6F6058F0(c);
  check(resolvedWidth==.21f&&resolvedX==.005f,"tooltip measured units survive device aspect changes");
  c.ecx=0x17000;recomp::gen::f_6F6058F0(c);
  check(resolvedWidth==.22f&&resolvedX==-.005f,"tooltip root survives device aspect changes");
  m[0x11cc]=0;m[0xd004]=0xe0b4;m[0xd00c]=bits(.04f);m[0xc058]=bits(.08f);
 }
 c.ecx=0x2000;
 // A centered docked console leaves space for terrain on either side.
 hud::requested=false;
 width=2868;height=1320;
 m[0x600c]=bits(.8f);m[0x6000]=bits(.13f);
 expand=true;c.esp=0x5000;recomp::gen::f_6F39C090(c);
 check(hud::nativeExpanded.load()&&m[0x212c]==0&&m[0x6000]==bits(.13f),
       "wide docked viewport extends without changing the parent clip");
 width=1600;height=1200;
 m[0x6000]=0;
 expand=false;c.esp=0x5000;recomp::gen::f_6F39C090(c);
 check(!hud::nativeExpanded.load()&&m[0x212c]==bits(.13f),
       "four-by-three docked viewport restores its original clip");
 puts("PASS O2 native viewport ABI, bounds, restore and exception cleanup");
}
''')
source=Path(os.environ.get('REFROZEN_VIEWPORT_SOURCE',root/'platform/ios/game/HudViewport.cpp'))
runtime_source = Path(os.environ.get('REFROZEN_X86RECOMP', root/'tools/x86recomp'))/'src'
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-DREFROZEN_IOS=1','-Wall','-Wextra','-Werror','-fsanitize=address,undefined','-I'+str(out/'shim'),'-I'+str(runtime_source),'-I'+str(root/'platform/ios/game'),str(out/'test.cpp'),str(source),'-o',str(out/'test')],check=True,timeout=40)
subprocess.run([sys.executable,'-I',str(root/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'test')],check=True,timeout=15)
