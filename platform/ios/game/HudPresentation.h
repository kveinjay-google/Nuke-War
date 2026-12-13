#pragma once
#include "CommandPopupModel.h"
#include <atomic>
#include <mutex>
namespace recomp::gfx {class Device;}
namespace refrozen::ios::hud {
using popup::Point;using popup::Rect;
inline bool inside(Rect r,Point p){return p.x>=r.left&&p.x<r.right&&p.y>=r.top&&p.y<r.bottom;}
struct PanelCopy {Rect source{},target{};};
inline Point transfer(Point p,Rect from,Rect to){
 return {to.left+(p.x-from.left)*to.width()/from.width(),
         to.top+(p.y-from.top)*to.height()/from.height()};
}
struct Layout {
 bool sidebar=false;
 std::array<PanelCopy,3> panels{};
 Rect sidebarBounds{};
 bool onPanel(Point p)const{
  return sidebar&&std::any_of(panels.begin(),panels.end(),[&](const auto& panel){return inside(panel.target,p);});
 }
 bool active=false;Rect world{},destination{},minimap{},mapDestination{};
 Point source(Point p)const {
  if(!active)return p;
  if(sidebar){for(const auto& panel:panels)if(inside(panel.target,p))return transfer(p,panel.target,panel.source);return p;}
  if(inside(mapDestination,p))return transfer(p,mapDestination,minimap);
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
// Reflow the original 4:3 console in three upright sections. Both blits
// and pointer mapping use the same rectangles in presentation coordinates.
inline bool placeSidebar(Layout& l,Rect safe,double top,int w,int h){
 if(!l.active||w<=0||h<=0||safe.width()<=0||safe.height()<=0||
    safe.left<0||safe.right>1||safe.top<0||safe.bottom>1||top<.5||top>=1)return false;
 const double consoleWidth=std::min(1.,4.*h/(3.*w));
 const double left=(1.-consoleWidth)/2.;
 const double mapEnd=std::clamp((l.minimap.right-left)/consoleWidth+.008,.23,.29);
 const std::array<double,4> edges{0,mapEnd,.735,1};
 const double sectionHeight=(1-top)*h;
 const double gap=.008*h;
 const double availableWidth=std::min(safe.width()*w*.29,h*.52);
 const double availableHeight=safe.height()*h;
 if(availableHeight<=2*gap)return false;
 double y=safe.top;
 double total=0;
 std::array<double,3> scales{};
 for(size_t i=0;i<3;++i){
  scales[i]=availableWidth/(consoleWidth*w*(edges[i+1]-edges[i]));
  total+=sectionHeight*scales[i];
 }
 const double fit=std::min(1.,(availableHeight-2*gap)/total);
 l.sidebarBounds={safe.right,safe.top,safe.right,safe.top};
 for(size_t i=0;i<3;++i){
  auto& panel=l.panels[i];
  panel.source={left+consoleWidth*edges[i],top,left+consoleWidth*edges[i+1],1};
  const double scale=scales[i]*fit;
  panel.target={safe.right-panel.source.width()*scale,y,safe.right,y+(1-top)*scale};
  l.sidebarBounds.left=std::min(l.sidebarBounds.left,panel.target.left);
  l.sidebarBounds.bottom=panel.target.bottom;
  y=panel.target.bottom+gap/h;
 }
 const auto& first=l.panels.front();
 const auto a=transfer({l.minimap.left,l.minimap.top},first.source,first.target);
 const auto b=transfer({l.minimap.right,l.minimap.bottom},first.source,first.target);
 l.mapDestination={a.x,a.y,b.x,b.y};l.sidebar=true;
 return true;
}
inline std::atomic<bool> sidebarRequested{false};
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
inline Rect destination,sidebarSafe;
inline void setSidebarSafe(Rect r){std::lock_guard lock(mutex);sidebarSafe=r;}
inline void setMapDestination(Rect r){std::lock_guard lock(mutex);destination=r;}
inline Layout current(){std::lock_guard lock(mutex);return published;}
inline std::atomic<void(*)(recomp::gfx::Device&,int,int)> compositor{nullptr};
void present(recomp::gfx::Device&,int,int);
void install();
}
