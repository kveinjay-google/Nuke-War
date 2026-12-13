#include "HudPresentation.h"
#include "PortraitLayout.h"
#include "GuestScoreScreen.h"
#include "runtime/runtime.h"
#include "runtime/gfx/device.h"
#include "runtime/hle/native_runtime_options.h"
#include "runtime/hle/current_graphics.h"
#include <cstdio>
#include <cstdlib>
#include <vector>
namespace refrozen::ios::hud {
namespace {
// Used only on the guest graphics owner. Destruction observer retires the
// targets before their device. Contents, unlike ownership, last only one frame.
constexpr uint64_t targetBudget=128ull*1024*1024;
struct Snapshot {recomp::gfx::Device* device=nullptr;uint32_t texture=0;int w=0,h=0,top=0;bool sidebar=false,valid=false;};
Snapshot snapshot;
struct Scratch {recomp::gfx::Device* device=nullptr;uint32_t texture=0;int w=0,h=0;};
Scratch scratchTarget;
recomp::gfx::Device* activeDevice=nullptr;
bool validSize(int w,int h){return w>0&&h>0&&w<=8192&&h<=8192;}
void releaseScratch(recomp::gfx::Device& dev){
 if(scratchTarget.device==&dev){if(scratchTarget.texture)dev.DestroyTexture(scratchTarget.texture);scratchTarget={};}
}
void release(recomp::gfx::Device& dev){
 if(snapshot.device==&dev){if(snapshot.texture)dev.DestroyTexture(snapshot.texture);snapshot={};}
 releaseScratch(dev);
}
// The solid backing never changes. Recreating/uploading it every frame forces
// unnecessary command-buffer and driver allocation work.
// Graphics-owner only; retire it before its device, independently of snapshots.
struct SolidBacking {recomp::gfx::Device* device=nullptr;uint32_t texture=0;};
SolidBacking solidBacking;
void releaseBacking(recomp::gfx::Device& dev){
 if(solidBacking.device==&dev){if(solidBacking.texture)dev.DestroyTexture(solidBacking.texture);solidBacking={};}
}
void releaseDevice(recomp::gfx::Device& dev){release(dev);releaseBacking(dev);if(activeDevice==&dev)activeDevice=nullptr;}
void adopt(recomp::gfx::Device& dev){
 if(activeDevice&&activeDevice!=&dev)releaseDevice(*activeDevice);
 activeDevice=&dev;
}
uint32_t scratchFor(recomp::gfx::Device& dev,int w,int h){
 if(!validSize(w,h)||uint64_t(snapshot.w)*(snapshot.h-snapshot.top)*4+uint64_t(w)*h*4>targetBudget)return 0;
 if(scratchTarget.w!=w||scratchTarget.h!=h)releaseScratch(dev);
 if(!scratchTarget.texture){
  const auto texture=dev.CreateTexture(w,h,1,recomp::gfx::Format::X8R8G8B8,true);
  if(!texture)return 0;
  scratchTarget={&dev,texture,w,h};
 }
 return scratchTarget.texture;
}
uint32_t backingFor(recomp::gfx::Device& dev){
 if(!solidBacking.texture){
  const auto texture=dev.CreateTexture(1,1,1,recomp::gfx::Format::X8R8G8B8,true);
  if(!texture)return 0;
  dev.FillTexture(texture,{0,0,1,1},0xff000000);
  solidBacking={&dev,texture};
 }
 return solidBacking.texture;
}
bool read(uint32_t p,uint32_t& v){if(!p||p>UINT32_MAX-3)return false;char text[32];std::snprintf(text,sizeof(text),"[0x%x]",p);return recomp::g_proc&&recomp::EvalGuestExpr(text,&v);}
void mapPointer(int w,int h,int* x,int* y){if(w<=0||h<=0)return;auto l=current();auto p=l.source({double(*x)/w,double(*y)/h});*x=std::clamp(int(p.x*w),0,w-1);*y=std::clamp(int(p.y*h),0,h-1);}
}
void install(){recomp::hle::nativeFramePointMapper.store(mapPointer);recomp::hle::nativeDeviceDestroyObserver.store(releaseDevice);compositor.store(present);}
void captureWorld(recomp::gfx::Device& dev,int w,int h){
 adopt(dev);
 snapshot.valid=false;
 if(!validSize(w,h)||!std::isfinite(consoleTop.load())||guestScoreScreenActive(read)){release(dev);return;}
 const bool detached=requested.load()&&nativeExpanded.load();
 if(detached){
  const int top=int(std::floor(std::clamp(consoleTop.load(),.5,.95)*h));
  const bool sidebar=sidebarRequested.load();
  if(snapshot.w!=w||snapshot.h!=h||snapshot.top!=top||snapshot.sidebar!=sidebar)release(dev);
  if(uint64_t(w)*(h-top)*4>targetBudget){release(dev);return;}
  if(!snapshot.texture){
   auto texture=dev.CreateTexture(w,h-top,1,recomp::gfx::Format::X8R8G8B8,true);
   if(!texture)return;
   snapshot={&dev,texture,w,h,top,sidebar,false};
  }
  dev.StretchRect({0,0},{0,top,w,h},{snapshot.texture,0},{0,0,w,h-top},false);
  snapshot.valid=true;
 }else release(dev);
 // The guest minimap blends into its original surface. Give it an opaque
 // base before the guest UI draws, while keeping the untouched world snapshot.
 recomp::gfx::Rect mapArea{};
 if(auto map=popup::readMinimap(read)){
  mapArea={int(std::lround(map->left*w)),int(std::lround(map->top*h)),
           int(std::lround(map->right*w)),int(std::lround(map->bottom*h))};
 }
 const int consoleY=int(std::floor(std::clamp(consoleTop.load(),.5,.95)*h));
 const bool backMap=(!detached||mapArea.top>=consoleY)&&
                    mapArea.left<mapArea.right&&mapArea.top<mapArea.bottom;
 // Empty slots and the portrait/info panels traditionally sit over the
 // unrendered strip. Preserve that backing only beneath the docked console.
 const double inset=(w-4.*h/3)/2;
 const bool backConsole=nativeExpanded.load()&&((!requested.load()&&inset>0)||sidebarRequested.load());
 if(!backMap&&!backConsole)return;
 auto fill=[&](const recomp::gfx::Rect& area){
  if(dev.TryFillBackbuffer(area,0xff000000))return;
  const auto backing=backingFor(dev);
  if(backing)dev.StretchRect({backing,0},{0,0,1,1},{0,0},area,false);
 };
 if(backConsole){
  const int x=std::max(0,int(std::lround(inset)));
  const int top=int(std::lround(std::clamp(1.-normalWorldBottom.load()/.6,0.,1.)*h));
  if(top<h){
   const recomp::gfx::Rect area{x,top,w-x,h};
   fill(area);
   // Expanded terrain also wrote depth beneath the original console. Its
   // later 3D portrait must not test against that terrain. Keep world depth
   // outside the console and preserve its colour backing and stencil.
   dev.Clear(1,&area,2,0,1.f,0);
  }
 }
 if(backMap)fill(mapArea);
}
void present(recomp::gfx::Device& dev,int w,int h){
 adopt(dev);
 const bool scoreScreen=guestScoreScreenActive(read);
 portraits::publish(scoreScreen?portraits::Snapshot{}:portraits::sample(read,portraits::now()));
 Layout next;Rect dest,safe;{std::lock_guard lock(mutex);dest=destination;safe=sidebarSafe;}
 const bool sidebar=sidebarRequested.load();
 uint32_t ui=0,frame=0,grid=0,chat=0;
 if(!scoreScreen&&requested.load()&&nativeExpanded.load()&&validSize(w,h)&&read(0x6FAB4F80,ui)&&ui<=UINT32_MAX-0x400&&
    read(ui+0x3bc,frame)&&frame&&frame<=UINT32_MAX-0x13c&&read(ui+0x3c8,grid)&&grid&&read(ui+0x3fc,chat)&&chat){
  std::array<float,4> v{};bool ok=true;
  for(unsigned i=0;i<4;++i){uint32_t bits=0;ok=read(frame+0x12c+i*4,bits)&&ok;v[i]=std::bit_cast<float>(bits);}
  auto map=popup::readMinimapContent(read);
  // Keep the full original frame until original map initialization completes.
  if(!map)map=popup::readMinimap(read);
  if(ok&&map){
   // The native minimap was laid out on a 0.8 by 0.6 canvas.
   // Remove that canvas's stretch before fitting the detached copy in pixels.
   const double aspect=map->width()*4/(map->height()*3);
   mapAspect.store(aspect);
   if(dest.width()>0&&dest.height()>0){
    const double targetAspect=dest.width()*w/(dest.height()*h);
    if(targetAspect<aspect)dest.bottom=dest.top+dest.width()*w/(aspect*h);
    else dest.left=dest.right-dest.height()*h*aspect/w;
   }
   Rect world{v[1]/.8,1-v[2]/.6,v[3]/.8,1-v[0]/.6};
   next=layout(world,*map,sidebar?safe:dest,w,h);
   if(sidebar&&!placeSidebar(next,safe,std::clamp(consoleTop.load(),.5,.95),w,h))next={};
  }
  static unsigned reports=0;
  static FILE* diagnostic=[](){if(!std::getenv("REFROZEN_HUD_DIAGNOSTIC"))return static_cast<FILE*>(nullptr);const char* home=std::getenv("HOME");if(!home)return static_cast<FILE*>(nullptr);char path[4096];std::snprintf(path,sizeof(path),"%s/Library/Application Support/refrozen-hud-diagnostic.log",home);return std::fopen(path,"w");}();
  if(std::getenv("REFROZEN_HUD_DIAGNOSTIC")&&reports<18000&&reports++%300==0){
   uint32_t mp=0,vt=0,valid=0;std::array<float,4> r{};read(ui+0x3c0,mp);
   if(mp&&mp<=UINT32_MAX-0x13b){read(mp,vt);read(mp+0x108,valid);for(unsigned i=0;i<4;++i){uint32_t b=0;read(mp+0xf8+i*4,b);r[i]=std::bit_cast<float>(b);}}
   std::fprintf(diagnostic?diagnostic:stderr,"ios-hud: active=%d size=%dx%d world=%g,%g,%g,%g map=%d raw=%08x/%u/%g,%g,%g,%g dest=%g,%g,%g,%g\n",next.active,w,h,v[0],v[1],v[2],v[3],bool(map),vt,valid,r[0],r[1],r[2],r[3],dest.left,dest.top,dest.right,dest.bottom);
   for(unsigned offset:{0x3b4u,0x3b8u,0x3c0u,0x424u}){
    uint32_t object=0,type=0;std::array<float,4> rect{};read(ui+offset,object);
    if(object&&object<=UINT32_MAX-0x13b){read(object,type);for(unsigned i=0;i<4;++i){uint32_t bits=0;read(object+0x12c+i*4,bits);rect[i]=std::bit_cast<float>(bits);}}
    std::fprintf(diagnostic?diagnostic:stderr,"ios-hud-frame: slot=%x type=%08x rect=%g,%g,%g,%g\n",offset,type,rect[0],rect[1],rect[2],rect[3]);
   }
   if(diagnostic)std::fflush(diagnostic);
  }
 }
 // The original command atlas has been sampled before this observer. Restore
 // newly rendered terrain at identical coordinates, then copy only the minimap.
 // Top resource strip and left hero/idle-worker portraits are left untouched.
 if(next.active&&snapshot.valid&&snapshot.device==&dev&&snapshot.texture&&snapshot.w==w&&snapshot.h==h&&snapshot.sidebar==sidebar){
  auto pixels=[&](Rect r){return recomp::gfx::Rect{int(std::lround(r.left*w)),int(std::lround(r.top*h)),int(std::lround(r.right*w)),int(std::lround(r.bottom*h))};};
  // The sidebar samples several HUD panels. The standalone map needs only its own pixels.
  const auto source=next.sidebar?recomp::gfx::Rect{0,0,w,h}:pixels(next.minimap);
  const recomp::gfx::Rect scratch{0,0,source.right-source.left,source.bottom-source.top};
  const auto texture=source.left>=0&&source.top>=0&&source.right<=w&&source.bottom<=h?
    scratchFor(dev,scratch.right,scratch.bottom):0;
  if(texture){
   dev.StretchRect({0,0},source,{texture,0},scratch,false);
   const recomp::gfx::Rect band{0,snapshot.top,w,h};
   dev.StretchRect({snapshot.texture,0},{0,0,w,h-snapshot.top},{0,0},band,false);
   if(next.sidebar){
    for(const auto& panel:next.panels)dev.StretchRect({texture,0},pixels(panel.source),{0,0},pixels(panel.target),true);
   }else dev.StretchRect({texture,0},scratch,{0,0},pixels(next.mapDestination),true);
  }else next={};
 }else next={};
 if(next.active)if(const char* path=std::getenv("REFROZEN_HUD_FINAL_SHOT")){
  static unsigned shots=0;if(++shots==300){
   std::vector<uint32_t> px(size_t(w)*h);dev.ReadBack({0,0,w,h},px.data(),uint32_t(w*4),recomp::gfx::Format::X8R8G8B8);
   if(auto file=std::fopen(path,"wb")){std::fprintf(file,"P6\n%d %d\n255\n",w,h);for(auto color:px){unsigned char rgb[]{uint8_t(color>>16),uint8_t(color>>8),uint8_t(color)};std::fwrite(rgb,1,3,file);}std::fclose(file);}
  }
 }
 snapshot.valid=false;
 if(!next.active)release(dev);
 {std::lock_guard lock(mutex);published=next;}
}
}
