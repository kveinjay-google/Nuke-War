#!/usr/bin/env python3
"""Actual O2 compositor and ClientPoint; GPU/window/memory are recording boundaries."""
from pathlib import Path
import os,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
source=Path(os.environ.get('REFROZEN_HUD_SOURCE',ROOT/'platform/ios/game'))
runtime=Path(os.environ.get('REFROZEN_HUD_RUNTIME',
    Path(os.environ.get('REFROZEN_X86RECOMP',ROOT/'tools/x86recomp'))/'src'))
out=ROOT/'build/hud-presentation-tests';out.mkdir(parents=True,exist_ok=True)
shim=out/'shim'
(shim/'runtime/gfx').mkdir(parents=True,exist_ok=True)
(shim/'runtime/runtime.h').write_text('#pragma once\n#include <cstdint>\nnamespace recomp {extern void* g_proc;bool EvalGuestExpr(const char*,uint32_t*);}\n')
(shim/'runtime/gfx/device.h').write_text('''#pragma once
#include <cstdint>
namespace recomp::gfx {
struct Rect{int left,top,right,bottom;};struct ColorTarget{uint32_t tex;int level;};enum class Format{X8R8G8B8};
class Device {public:virtual ~Device()=default;virtual void Clear(uint32_t,const Rect*,uint32_t,uint32_t,float,uint32_t){}virtual bool TryFillBackbuffer(const Rect&,uint32_t){return false;}virtual void ReadBack(const Rect&,void*,uint32_t,Format){}virtual uint32_t CreateTexture(int,int,int,Format,bool)=0;virtual void DestroyTexture(uint32_t)=0;virtual void FillTexture(uint32_t,const Rect&,uint32_t)=0;virtual void StretchRect(ColorTarget,const Rect&,ColorTarget,const Rect&,bool)=0;};
void FramePoint(int,int,int,int,float,float,int*,int*);
}
''')
text=(runtime/'runtime/hle/user32_window.cpp').read_text()
a=text.index('bool ClientPoint(');b=text.index('\n// The window whose',a)
fixture=r'''
#include "HudPresentation.h"
#include "runtime/gfx/device.h"
#include "runtime/hle/native_runtime_options.h"
#include "runtime/hle/current_graphics.h"
#include "inventory_fixture.h"
#include <cstdio>
#include <cstdlib>
#include <vector>
using namespace refrozen::ios;
void check(bool b,const char* s){if(!b){fprintf(stderr,"FAIL %s\n",s);exit(1);}}
bool near(double a,double b){return std::abs(a-b)<.001;}
std::map<uint32_t,uint32_t> memory;
namespace recomp {void* g_proc=(void*)1;bool EvalGuestExpr(const char* text,uint32_t* v){unsigned p;if(sscanf(text,"[0x%x]",&p)!=1||!memory.count(p))return false;*v=memory[p];return true;}}
namespace recomp::gfx {void FramePoint(int sw,int sh,int dw,int dh,float x,float y,int* a,int* b){*a=int(x*sw/dw);*b=int(y*sh/dh);}}
struct Device:recomp::gfx::Device {
 struct Copy{uint32_t source,dest;recomp::gfx::Rect a,b;};std::vector<Copy> copies;unsigned created=0,destroyed=0;bool fail=false;unsigned opaqueFills=0;int width=1600,height=1200;
 uint32_t CreateTexture(int w,int h,int levels,recomp::gfx::Format,bool rt)override{check((w>0&&h>0&&w<=width&&h<=height)&&levels==1&&rt,"bounded real render target");++created;return fail?0:6+created;}
 void FillTexture(uint32_t,const recomp::gfx::Rect& r,uint32_t color)override{check(r.right==1&&r.bottom==1&&color==0xff000000,"opaque black source");++opaqueFills;}
 void DestroyTexture(uint32_t id)override{check(id>=7&&id<=6+created,"matching scratch release");++destroyed;}
 void StretchRect(recomp::gfx::ColorTarget a,const recomp::gfx::Rect& sr,recomp::gfx::ColorTarget b,const recomp::gfx::Rect& dr,bool)override{check(a.tex!=b.tex,"no overlapping same-texture blit");copies.push_back({a.tex,b.tex,sr,dr});}
};
// Execute the unmodified ClientPoint function; only its window/SDL boundaries
// are doubled. In particular its former equal-size early exit is exercised.
struct SDL_Window{};SDL_Window window;std::recursive_mutex g_mu;
struct Window{SDL_Window* sdl=&window;} win;
Window* Win(uint32_t id){return id==1?&win:nullptr;}
void GameClientSize(Window&,int* w,int* h){*w=1600;*h=1200;}
bool SDL_GetWindowSize(SDL_Window*,int* w,int* h){*w=1600;*h=1200;return true;}
namespace gfx=recomp::gfx;namespace hle=recomp::hle;
@CLIENT@
int main(){
 auto l=hud::layout({0,.04,1,.74},{.01,.76,.18,.99},{.78,.16,.96,.40},1600,1200);
 check(l.active,"valid hidden HUD layout");
 check(near(hud::layout({0,0,1,1},{0,.76,.18,.99},{.78,.16,.96,.40},1600,1200).world.top,.04),"top resource and upkeep strip preserved");
 check(near(l.world.top,.04)&&near(l.world.bottom,.74)&&near(l.world.left,0)&&near(l.world.right,1),"world never crops or scales");
 auto a=l.source({.5,1});check(near(a.x,.5)&&near(a.y,1),"newly exposed world input remains identity");
 auto b=l.source({.87,.28});check(near(b.x,.095)&&near(b.y,.875),"detached minimap center maps original");
 auto c=l.source({.25,.02});check(c.x==.25&&c.y==.02,"top resource strip unchanged");
 auto d=l.display({.5,.39});auto e=l.source(d);check(near(d.y,.39)&&near(e.x,.5)&&near(e.y,.39),"overhead world display inverse");
 check(!hud::layout({0,0,1,NAN},{0,0,.1,.1},{.8,.1,1,.3},1600,1200).active,"nonfinite viewport rejects composition");
 check(!hud::layout({0,0,1,.74},{0,0,.1,.1},{.8,.1,1.1,.3},1600,1200).active,"offscreen minimap rejects composition");
 inventoryFixture(memory);hud::setMapDestination({.78,.16,.96,.40});Device dev;hud::install();
 hud::requested.store(false);hud::present(dev,1600,1200);check(!dev.created&&!hud::current().active,"disabled HUD has no GPU work or mapping");
 hud::requested.store(true);hud::nativeExpanded=true;hud::consoleTop=.71;
 hud::present(dev,1600,1200);check(!hud::current().active&&!dev.created,"missing world snapshot never reuses previous frame");
 hud::captureWorld(dev,1600,1200);hud::present(dev,1600,1200);
 check(dev.opaqueFills==1,"minimap source gets an opaque background before guest UI");
 check(dev.created==3&&dev.destroyed==0&&dev.copies.size()==5&&hud::current().active,"scratch and world retained for reuse");
 check(dev.copies[0].source==0&&dev.copies[0].dest==7&&dev.copies[1].source==8&&dev.copies[1].dest==0&&dev.copies[2].dest==9&&dev.copies[3].source==7&&dev.copies[4].source==9,"world and final HUD have distinct original snapshots");
 check(dev.copies[1].b.left==10&&dev.copies[1].b.top==920&&dev.copies[1].b.right==280&&dev.copies[1].b.bottom==1190,"only minimap source gets backing");
 check(dev.copies[0].a.top==852&&dev.copies[0].b.top==0&&dev.copies[0].b.bottom==348,"world capture covers exactly the restored band");
 auto band=dev.copies[3];
 check(band.a.left==band.b.left&&band.a.top==0&&band.a.right==band.b.right&&band.a.bottom==band.b.bottom-band.b.top,"world pixels restored exactly one to one");
 check(band.b.top==852&&band.b.bottom==1200&&band.a.left==0&&band.a.right==1600,"only lower console replaced leaving top and left portraits intact");
 check(dev.copies[2].a.left==10&&dev.copies[2].a.top==920&&dev.copies[2].a.right==280&&dev.copies[2].a.bottom==1190&&dev.copies[4].a.left==0&&dev.copies[4].a.top==0&&dev.copies[4].a.right==270&&dev.copies[4].a.bottom==270,"minimap source is embedded layout not portrait or parent clip");
 check(dev.copies[4].b.left==1248&&dev.copies[4].b.top==192,"minimap copied at requested location");
 check(memory[0x11b4]==0x9000,"original input controller preserved");
 int x=0,y=0;ClientPoint(1,1392,336,&x,&y);check(x<300&&y>900,"equal-size ClientPoint applies minimap mapping");
 ClientPoint(1,800,1150,&x,&y);check(x==800&&y==1150,"bottom world ClientPoint retains exact native pixels");
 ClientPoint(1,1392,336,&x,&y,true);check(x==1392&&y==336,"original target transactions bypass remapping");
 hud::requested.store(false);hud::present(dev,1600,1200);ClientPoint(1,1392,336,&x,&y);check(x==1392&&y==336&&!hud::current().active,"restore HUD clears inverse mapping");
 check(dev.destroyed==2,"inactive frame releases both retained targets");
 hud::requested.store(true);dev.fail=true;hud::captureWorld(dev,1600,1200);hud::present(dev,1600,1200);check(!hud::current().active&&dev.destroyed==2,"allocation failure keeps original image and mapping");
 dev.fail=false;memory[0x13fc]=0;hud::captureWorld(dev,1600,1200);hud::present(dev,1600,1200);check(!hud::current().active&&dev.destroyed==3,"loading or menu never crops game");
 hud::captureWorld(dev,1600,1200);auto count=dev.destroyed;
 recomp::hle::nativeDeviceDestroyObserver.load()(dev);check(dev.destroyed==count+2,"device teardown retires pending snapshot");
 hud::present(dev,1600,1200);check(dev.destroyed==count+2,"retired snapshot never released twice");

 // Pinned minimap content lives in a 256x256 raster. Black fog is not padding.
 inventoryFixture(memory);memory[0x27624]=1;memory[0x27214]=0;memory[0x27218]=64;
 auto content=popup::readMinimapContent([](uint32_t p,uint32_t& v){if(!memory.count(p))return false;v=memory[p];return true;});
 check(content&&near(content->left,.00625)&&near(content->top,.822916667)&&near(content->bottom,.935416667),"wide map removes only documented texture padding");
 memory[0x27214]=64;memory[0x27218]=0;
 content=popup::readMinimapContent([](uint32_t p,uint32_t& v){if(!memory.count(p))return false;v=memory[p];return true;});
 check(content&&near(content->left,.0484375)&&near(content->right,.1328125),"tall map crops horizontal padding");
 memory[0x27214]=128;
 check(!popup::readMinimapContent([](uint32_t p,uint32_t& v){if(!memory.count(p))return false;v=memory[p];return true;}),"invalid map padding rejected");
 memory[0x27214]=0;memory[0x27218]=0;
 content=popup::readMinimapContent([](uint32_t p,uint32_t& v){if(!memory.count(p))return false;v=memory[p];return true;});
 check(content&&near(content->width(),.16875)&&near(content->height(),.225),"square map retains full content");
 memory[0x27624]=0;
 check(!popup::readMinimapContent([](uint32_t p,uint32_t& v){if(!memory.count(p))return false;v=memory[p];return true;}),"uninitialized map cannot publish content");
 inventoryFixture(memory);memory[0x27624]=1;memory[0x27214]=0;memory[0x27218]=64;
 hud::captureWorld(dev,1600,1200);hud::present(dev,1600,1200);auto fitted=hud::current();
 check(fitted.active&&near(fitted.minimap.height(),.1125),"compositor uses content not full square");
 check(near(fitted.mapDestination.width()*1600/fitted.mapDestination.height()/1200,2),"detached map preserves actual pixel aspect");
 // The score screen can coexist with the old in-map frame pointers.
 memory[0x6faccc44]=0x40000;memory[0x40180]=12;memory[0x40184]=0x41000;
 memory[0x41000]=0x6f96748c;
 auto scoreCopies=dev.copies.size();
 hud::captureWorld(dev,1600,1200);hud::present(dev,1600,1200);
 check(!hud::current().active&&dev.copies.size()==scoreCopies,
       "statistics leave the original frame and pointer mapping untouched");
 memory[0x40180]=7;
 hud::captureWorld(dev,1600,1200);hud::present(dev,1600,1200);
 check(hud::current().active,"leaving statistics restores map composition");
 auto edge=fitted.source({fitted.mapDestination.left,fitted.mapDestination.top});
 check(near(edge.x,fitted.minimap.left)&&near(edge.y,fitted.minimap.top),"cropped minimap corner input maps to content");
 memory[0x27214]=64;memory[0x27218]=0;hud::captureWorld(dev,1600,1200);hud::present(dev,1600,1200);fitted=hud::current();
 check(fitted.active&&near(fitted.mapDestination.width()*1600/fitted.mapDestination.height()/1200,.5)&&near(hud::mapAspect.load(),.5),"tall compositor shrinks width and publishes aspect");
 auto bottom=fitted.source({fitted.mapDestination.right-1e-9,fitted.mapDestination.bottom-1e-9});
 check(near(bottom.x,fitted.minimap.right)&&near(bottom.y,fitted.minimap.bottom),"tall map inverse covers content extent");
 // The same square map must have equal physical sides on wide phones,
 // including when the renderer uses a lower resolution of the same shape.
 memory[0x27218]=0;memory[0x27214]=0;
 for(auto [width,height]:std::array<std::pair<int,int>,2>{{{2868,1320},{1434,660}}}){
  dev.width=width;dev.height=height;
  hud::captureWorld(dev,width,height);hud::present(dev,width,height);
  const auto wide=hud::current();
  check(wide.active&&near(hud::mapAspect.load(),1)&&
    near(wide.mapDestination.width()*width,wide.mapDestination.height()*height),
    "wide display keeps square map square regardless of render resolution");
  const auto origin=wide.source({wide.mapDestination.left,wide.mapDestination.top});
  check(near(origin.x,wide.minimap.left)&&near(origin.y,wide.minimap.top),
    "wide detached map retains original input origin");
 }
 hud::sidebarRequested=true;hud::setSidebarSafe({.045,.09,.95,.97});
 for(auto [width,height]:std::array<std::pair<int,int>,3>{{{2868,1320},{1434,660},{1600,1200}}}){
  dev.width=width;dev.height=height;
  hud::captureWorld(dev,width,height);hud::present(dev,width,height);
  const auto sidebar=hud::current();check(sidebar.active&&sidebar.sidebar,"sidebar published with world snapshot");
  double bottom=.09;
  for(auto panel:sidebar.panels){
   check(panel.target.left>.60&&panel.target.right<=.951&&panel.target.top>=bottom&&panel.target.bottom<=.971,"right safe area without overlap");
   check(near(panel.target.width()/panel.source.width(),panel.target.height()/panel.source.height()),"sidebar artwork keeps native proportions");
   auto hit=sidebar.source({(panel.target.left+panel.target.right)/2,(panel.target.top+panel.target.bottom)/2});
   check(near(hit.x,(panel.source.left+panel.source.right)/2)&&near(hit.y,(panel.source.top+panel.source.bottom)/2),"sidebar input matches each rendered section");
   bottom=panel.target.bottom;
  }
  check(near(sidebar.source({.35,.96}).y,.96),"sidebar leaves newly exposed terrain identity");
 }
 hud::sidebarRequested=false;
 Device docked;hud::requested.store(false);hud::captureWorld(docked,1600,1200);
 check(docked.opaqueFills==1&&docked.copies.size()==1&&docked.created==1&&docked.destroyed==0,
       "docked minimap gets opaque backing without a world snapshot");
 Device wideDocked;hud::normalWorldBottom.store(.13);
 hud::captureWorld(wideDocked,2868,1320);
 check(wideDocked.opaqueFills==1&&wideDocked.copies.size()==2,
       "wide docked console and minimap share a single opaque backing");
 const auto console=wideDocked.copies[0].b;
 check(console.left==554&&console.right==2314&&console.top==1034&&console.bottom==1320,
       "docked backing is limited to the original lower clip and centered console");
 puts("PASS O2 native world identity compositor, inverse minimap and exact ClientPoint; physical GPU not claimed");
}
'''.replace('@CLIENT@',text[a:b])
(out/'test.cpp').write_text(fixture)
cmd=['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Werror','-fsanitize=address,undefined','-I'+str(shim),'-I'+str(source),'-I'+str(runtime),'-I'+str(ROOT/'tests/ios'),str(out/'test.cpp'),str(source/'HudPresentation.cpp'),'-o',str(out/'test')]
subprocess.run(cmd,check=True,timeout=45)
subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'test')],check=True,timeout=15)
