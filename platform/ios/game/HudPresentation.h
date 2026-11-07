#pragma once
#include "CommandPopupModel.h"
#include <atomic>
#include <mutex>
namespace recomp::gfx {class Device;}
namespace refrozen::ios::hud {
using popup::Point;using popup::Rect;
inline bool inside(Rect r,Point p){return p.x>=r.left&&p.x<r.right&&p.y>=r.top&&p.y<r.bottom;}
struct Layout {
 bool active=false;Rect world{},destination{},minimap{},mapDestination{};
 Point source(Point p)const {
  if(!active)return p;
  auto map=[](Point p,Rect a,Rect b){return Point{b.left+(p.x-a.left)/a.width()*b.width(),b.top+(p.y-a.top)/a.height()*b.height()};};
  if(inside(mapDestination,p))return map(p,mapDestination,minimap);
  // Native world viewport already owns these pixels; world input is identity.
  return p;
 }
 Point display(Point p)const {
  if(!active)return p;
  return p; // projection uses the actual expanded viewport
 }
};
// Only the detached minimap is resampled. World pixels and input stay 1:1.
inline Layout layout(Rect world,Rect minimap,Rect mapDestination,int w,int h){
 auto snap=[](Rect r){auto edge=[](double v){return v>=-1e-6&&v<=1+1e-6?std::clamp(v,0.,1.):v;};return Rect{edge(r.left),edge(r.top),edge(r.right),edge(r.bottom)};};
 world=snap(world);minimap=snap(minimap);mapDestination=snap(mapDestination);
 world.top=std::max(world.top,.04);
 Layout l;auto valid=[](Rect r){return std::isfinite(r.left)&&std::isfinite(r.top)&&std::isfinite(r.right)&&std::isfinite(r.bottom)&&r.left>=0&&r.top>=0&&r.right<=1&&r.bottom<=1&&r.width()>0&&r.height()>0;};
 if(w<=0||h<=0||w>8192||h>8192||!valid(world)||!valid(minimap)||!valid(mapDestination))return l;
 l.world=world;l.destination=world;
 l.minimap=minimap;l.mapDestination=mapDestination;l.active=true;return l;
}
// Original 1.26a uses a diagonal angle divided by sqrt(1+aspect²).
// Preserve horizontal focal length while the viewport gains vertical area.
inline double expandedFov(double fov,double width,double oldHeight,double newHeight){
 if(!std::isfinite(fov)||!std::isfinite(width)||!std::isfinite(oldHeight)||!std::isfinite(newHeight)||fov<=0||fov>=3||width<=0||oldHeight<=0||newHeight<oldHeight)return fov;
 const double before=width/oldHeight,after=width/newHeight;
 return 2*std::sqrt(1+after*after)*std::atan(std::tan(fov/(2*std::sqrt(1+before*before)))*before/after);
}
inline std::atomic<double> normalWorldBottom{.13};
inline thread_local bool preparingViewport=false;
inline std::atomic<bool> nativeExpanded{false};
inline std::atomic<double> consoleTop{.71};
void captureWorld(recomp::gfx::Device&,int,int);
inline std::atomic<bool> requested{false};
inline std::atomic<double> mapAspect{1.};
inline std::mutex mutex;
inline Layout published;
inline Rect destination;
inline void setMapDestination(Rect r){std::lock_guard lock(mutex);destination=r;}
inline Layout current(){std::lock_guard lock(mutex);return published;}
inline std::atomic<void(*)(recomp::gfx::Device&,int,int)> compositor{nullptr};
void present(recomp::gfx::Device&,int,int);
void install();
}
