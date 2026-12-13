#pragma once
#include "CommandPopupModel.h"
#include <chrono>
#include <mutex>
namespace recomp {struct Ctx;}
namespace refrozen::ios::portraits {
void apply(recomp::Ctx&,int width=0,int height=0);
using popup::Point;using popup::Rect;
constexpr unsigned count=8,worker=7;
struct Frame {uint32_t object=0;Rect rect{};};
struct Snapshot {uint32_t ui=0;uint64_t born=0;std::array<Frame,count> frames{};};
inline uint64_t now(){return std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now().time_since_epoch()).count();}
inline bool contains(Rect r,Point p){return p.x>=r.left&&p.x<r.right&&p.y>=r.top&&p.y<r.bottom;}
inline Point center(Rect r){return {(r.left+r.right)/2,(r.top+r.bottom)/2};}
// TFT 1.26a constructor 6F2FF624/652: UI+3dc -> CHeroBar.
// 6F369345 sets a seven-row, one-column CGrid; descriptors at +154.
// 6F2FF68F/6BF: UI+3e0 -> CPeonBar. Both derive CSimpleFrame,
// not CFrame: their own CLayoutFrame is at +0, rectangle +44..50.
template<class Read> Snapshot sample(Read read,uint64_t time){
 Snapshot out;
 auto field=[&](uint32_t p,uint32_t off,uint32_t& v){return p&&p<=UINT32_MAX-off-3&&read(p+off,v);};
 uint32_t grid=0,chat=0,bar=0,vt=0,rows=0,cols=0,array=0;
 if(!read(0x6fab4f80,out.ui)||!field(out.ui,0x3c8,grid)||!grid||!field(out.ui,0x3fc,chat)||!chat)return {};
 auto frame=[&](uint32_t p,uint32_t type)->Frame{
  uint32_t valid=0,visible=0;std::array<float,4> r{};
  if(!field(p,0,vt)||vt!=type||!field(p,0x90,visible)||visible!=1||!field(p,0x54,valid)||!valid)return {};
  for(unsigned i=0;i<4;++i){uint32_t bits=0;if(!field(p,0x44+i*4,bits))return {};r[i]=std::bit_cast<float>(bits);if(!std::isfinite(r[i]))return {};}
  Rect rect{r[1]/.8,1-r[2]/.6,r[3]/.8,1-r[0]/.6};
  if(rect.left<-.001||rect.top<-.001||rect.right>1.001||rect.bottom>1.001||rect.width()<=0||rect.height()<=0||rect.width()>.25||rect.height()>.3)return {};
  return {p,rect};
 };
 uint32_t visible=0;
 if(field(out.ui,0x3dc,bar)&&field(bar,0,vt)&&vt==0x6f93f974&&field(bar,0x90,visible)&&visible==1&&
    field(bar,0x124,rows)&&rows==7&&field(bar,0x128,cols)&&cols==1&&field(bar,0x154,array)){
  for(unsigned i=0;i<7;++i){uint32_t cells=0,n=0,p=0;
   if(field(array,i*16+4,n)&&n==1&&field(array,i*16+8,cells)&&field(cells,0,p))out.frames[i]=frame(p,0x6f93f8dc);
  }
 }
 if(field(out.ui,0x3e0,bar))out.frames[worker]=frame(bar,0x6f93fc0c);
 out.born=time;return out;
}
inline std::mutex mutex;
inline Snapshot published;
inline std::array<std::optional<Point>,count> targets;
inline void publish(Snapshot s){std::lock_guard lock(mutex);published=s;}
inline Snapshot current(uint64_t time=now()){std::lock_guard lock(mutex);return time>=published.born&&time-published.born<=750?published:Snapshot{};}
inline void setTarget(unsigned slot,std::optional<Point> p){
 if(slot>=count)return;
 if(p&&(!std::isfinite(p->x)||!std::isfinite(p->y)||p->x<0||p->x>1||p->y<0||p->y>1))return;
 std::lock_guard lock(mutex);targets[slot]=p;
}
inline auto savedTargets(){std::lock_guard lock(mutex);return targets;}
inline std::optional<unsigned> hit(const Snapshot& s,Point p){
 for(unsigned i=0;i<count;++i)if(s.frames[i].object&&portraits::contains(s.frames[i].rect,p))return i;
 return {};
}
inline Point clampCenter(Point p,Rect frame,Rect safe){
 const double x=frame.width()/2,y=frame.height()/2;
 return {std::clamp(p.x,safe.left+x,std::max(safe.left+x,safe.right-x)),
         std::clamp(p.y,safe.top+y,std::max(safe.top+y,safe.bottom-y))};
}
// The detached map is drawn after native portraits and owns its hit area.
// Find the nearest legal center rather than saving an invisible control.
inline std::optional<Point> placeCenter(Point p,Rect frame,Rect safe,Rect avoid={}){
 p=clampCenter(p,frame,safe);
 const double x=frame.width()/2,y=frame.height()/2,gap=.008;
 auto overlap=[&](Point q){return q.x+x>avoid.left-gap&&q.x-x<avoid.right+gap&&q.y+y>avoid.top-gap&&q.y-y<avoid.bottom+gap;};
 if(avoid.width()<=0||avoid.height()<=0||!overlap(p))return p;
 std::optional<Point> best;double distance=INFINITY;
 for(Point q:std::array<Point,4>{{{avoid.left-x-gap,p.y},{avoid.right+x+gap,p.y},{p.x,avoid.top-y-gap},{p.x,avoid.bottom+y+gap}}}){
  q=clampCenter(q,frame,safe);
  if(overlap(q))continue;
  const double d=std::hypot(q.x-p.x,q.y-p.y);
  if(d<distance){distance=d;best=q;}
 }
 return best;
}
// UIKit points, not pixels: hold slop stays consistent across Retina devices.
class Drag {
 Point origin{},start{},position_{};bool active_=false,moving_=false,cancelled_=false;
 public:
 void begin(Point finger,Point displayedCenter){origin=finger;start=position_=displayedCenter;active_=true;moving_=cancelled_=false;}
 bool hold(){if(!active_||cancelled_)return false;moving_=true;return true;}
 bool move(Point p){
  if(!active_||cancelled_)return false;
  if(!moving_){if(std::hypot(p.x-origin.x,p.y-origin.y)>12)cancelled_=true;return false;}
  position_={start.x+p.x-origin.x,start.y+p.y-origin.y};return true;
 }
 bool moving()const{return active_&&moving_&&!cancelled_;}
 bool tap()const{return active_&&!moving_&&!cancelled_;}
 Point position()const{return position_;}
 void cancel(){active_=false;cancelled_=true;}
};
}
