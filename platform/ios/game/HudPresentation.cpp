#include "HudPresentation.h"
#include "PortraitLayout.h"
#include "runtime/runtime.h"
#include "runtime/gfx/device.h"
#include "runtime/hle/native_runtime_options.h"
#include "runtime/hle/current_graphics.h"
#include <cstdio>
#include <cstdlib>
#include <vector>
namespace refrozen::ios::hud {
namespace {
// Used only on the guest graphics owner. Destruction observer retires a
// snapshot before its owning device; present consumes it exactly once.
struct Snapshot {recomp::gfx::Device* device=nullptr;uint32_t texture=0;int w=0,h=0;};
Snapshot snapshot;
void release(recomp::gfx::Device& dev){if(snapshot.device==&dev){if(snapshot.texture)dev.DestroyTexture(snapshot.texture);snapshot={};}}
bool read(uint32_t p,uint32_t& v){if(!p||p>UINT32_MAX-3)return false;char text[32];std::snprintf(text,sizeof(text),"[0x%x]",p);return recomp::g_proc&&recomp::EvalGuestExpr(text,&v);}
void mapPointer(int w,int h,int* x,int* y){if(w<=0||h<=0)return;auto l=current();auto p=l.source({double(*x)/w,double(*y)/h});*x=std::clamp(int(p.x*w),0,w-1);*y=std::clamp(int(p.y*h),0,h-1);}
}
void install(){recomp::hle::nativeFramePointMapper.store(mapPointer);recomp::hle::nativeDeviceDestroyObserver.store(release);compositor.store(present);}
void captureWorld(recomp::gfx::Device& dev,int w,int h){
 if(snapshot.device)release(*snapshot.device);
 if(!requested.load()||!nativeExpanded.load()||w<=0||h<=0||w>8192||h>8192)return;
 auto texture=dev.CreateTexture(w,h,1,recomp::gfx::Format::X8R8G8B8,true);
 if(!texture)return;
 snapshot={&dev,texture,w,h};
 dev.StretchRect({0,0},{0,0,w,h},{texture,0},{0,0,w,h},false);
}
void present(recomp::gfx::Device& dev,int w,int h){
 portraits::publish(portraits::sample(read,portraits::now()));
 Layout next;Rect dest;{std::lock_guard lock(mutex);dest=destination;}
 uint32_t ui=0,frame=0,grid=0,chat=0;
 if(requested.load()&&nativeExpanded.load()&&w>0&&h>0&&read(0x6FAB4F80,ui)&&ui<=UINT32_MAX-0x400&&
    read(ui+0x3bc,frame)&&frame&&frame<=UINT32_MAX-0x13c&&read(ui+0x3c8,grid)&&grid&&read(ui+0x3fc,chat)&&chat){
  std::array<float,4> v{};bool ok=true;
  for(unsigned i=0;i<4;++i){uint32_t bits=0;ok=read(frame+0x12c+i*4,bits)&&ok;v[i]=std::bit_cast<float>(bits);}
  auto map=popup::readMinimapContent(read);
  // Keep the full original frame until original map initialization completes.
  if(!map)map=popup::readMinimap(read);
  if(ok&&map){
   const double aspect=map->width()*w/(map->height()*h);
   mapAspect.store(aspect);
   if(dest.width()>0&&dest.height()>0){
    const double targetAspect=dest.width()*w/(dest.height()*h);
    if(targetAspect<aspect)dest.bottom=dest.top+dest.width()*w/(aspect*h);
    else dest.left=dest.right-dest.height()*h*aspect/w;
   }
   Rect world{v[1]/.8,1-v[2]/.6,v[3]/.8,1-v[0]/.6};
   next=layout(world,*map,dest,w,h);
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
 if(next.active&&snapshot.device==&dev&&snapshot.texture&&snapshot.w==w&&snapshot.h==h){
  auto texture=dev.CreateTexture(w,h,1,recomp::gfx::Format::X8R8G8B8,true);
  if(texture){
   auto pixels=[&](Rect r){return recomp::gfx::Rect{int(std::lround(r.left*w)),int(std::lround(r.top*h)),int(std::lround(r.right*w)),int(std::lround(r.bottom*h))};};
   dev.StretchRect({0,0},{0,0,w,h},{texture,0},{0,0,w,h},false);
   const int top=int(std::floor(std::clamp(consoleTop.load(),.5,.95)*h));
   const recomp::gfx::Rect band{0,top,w,h};
   dev.StretchRect({snapshot.texture,0},band,{0,0},band,false);
   dev.StretchRect({texture,0},pixels(next.minimap),{0,0},pixels(next.mapDestination),true);
   dev.DestroyTexture(texture);
  }else next={};
 }else next={};
 if(next.active)if(const char* path=std::getenv("REFROZEN_HUD_FINAL_SHOT")){
  static unsigned shots=0;if(++shots==300){
   std::vector<uint32_t> px(size_t(w)*h);dev.ReadBack({0,0,w,h},px.data(),uint32_t(w*4),recomp::gfx::Format::X8R8G8B8);
   if(auto file=std::fopen(path,"wb")){std::fprintf(file,"P6\n%d %d\n255\n",w,h);for(auto color:px){unsigned char rgb[]{uint8_t(color>>16),uint8_t(color>>8),uint8_t(color)};std::fwrite(rgb,1,3,file);}std::fclose(file);}
  }
 }
 release(dev);
 {std::lock_guard lock(mutex);published=next;}
}
}
