#pragma once
#include <algorithm>
#include <cmath>
#include <chrono>
#include <cstdint>
#include <map>
#include <optional>
#include <string_view>
#include <vector>
namespace refrozen::ios {
inline bool controlVisible(bool collapsed,bool editing,bool groupVisible,bool hidden) {
  return !collapsed&&(editing||(groupVisible&&!hidden));
}
// Menu taps need the same motion-before-click sequence as map taps.
// Icon visibility is independent of ownership of the touch surface.
inline bool touchSurfaceEnabled(bool keyboardConnected) {
  (void)keyboardConnected; // A keyboard changes icon visibility, not finger input.
  return true;
}
// Pinned TFT 1.26a EnableUserControl: 6F3B3880 calls 6F2FC0F0,
// which writes CGameUI+0x1ac. HUD frames also exist during cinematics.
// Observe only; never call guest code or alter the saved control preferences.
template<class Read>
bool guestUserControlEnabled(uint32_t gameUI,const Read& read) {
  uint32_t enabled=0;
  return gameUI&&gameUI<=UINT32_MAX-0x1af&&
         read(gameUI+0x1ac,enabled)&&enabled!=0;
}
inline bool touchOverlayVisible(bool inMap,bool keyboardConnected) { (void)keyboardConnected;return inMap; }
inline bool touchShortcutsVisible(bool overrideHardware,bool keyboard,bool mouse) { return overrideHardware||(!keyboard&&!mouse); }
struct Point { double x=.5,y=.5; };
struct Rect { double x,y,w,h; };
inline double unit(double v) { return std::isfinite(v)?std::clamp(v,0.,1.):.5; }
inline Point normalize(Point p,Rect r) { return r.w>0&&r.h>0?Point{unit((p.x-r.x)/r.w),unit((p.y-r.y)/r.h)}:Point{}; }
inline Point placeSized(Point n,Rect r,double width,double height,bool mirrored) {
  double x=unit(n.x), y=unit(n.y); if(mirrored)x=1-x;
  double mx=std::min(width/2,std::max(0.,r.w/2)),my=std::min(height/2,std::max(0.,r.h/2));
  return {r.x+std::clamp(x*r.w,mx,std::max(mx,r.w-mx)),r.y+std::clamp(y*r.h,my,std::max(my,r.h-my))};
}
inline Point place(Point n,Rect r,double side,bool mirrored) {return placeSized(n,r,side,side,mirrored);}
// Project onto the nearest legal center. Candidate edges from every obstacle
// are considered together, avoiding iterative pushes that oscillate at corners.
inline std::optional<Point> avoidReserved(Point desired,Rect safe,double width,double height,const std::vector<Rect>& obstacles,double gap=10){
 if(!std::isfinite(width)||!std::isfinite(height)||width<=0||height<=0||width>safe.w||height>safe.h)return {};
 const double left=safe.x+width/2,right=safe.x+safe.w-width/2,top=safe.y+height/2,bottom=safe.y+safe.h-height/2;
 desired={std::clamp(std::isfinite(desired.x)?desired.x:left,left,right),std::clamp(std::isfinite(desired.y)?desired.y:top,top,bottom)};
 std::vector<double> xs={desired.x,left,right},ys={desired.y,top,bottom};
 for(auto r:obstacles){xs.push_back(std::clamp(r.x-gap-width/2,left,right));xs.push_back(std::clamp(r.x+r.w+gap+width/2,left,right));ys.push_back(std::clamp(r.y-gap-height/2,top,bottom));ys.push_back(std::clamp(r.y+r.h+gap+height/2,top,bottom));}
 std::optional<Point> best;double distance=INFINITY;
 for(double x:xs)for(double y:ys){
  bool blocked=false;
  for(auto r:obstacles)if(x+width/2>r.x-gap&&x-width/2<r.x+r.w+gap&&y+height/2>r.y-gap&&y-height/2<r.y+r.h+gap){blocked=true;break;}
  const double d=(x-desired.x)*(x-desired.x)+(y-desired.y)*(y-desired.y);
  if(!blocked&&d<distance){distance=d;best=Point{x,y};}
 }
 return best;
}
// Only chooses the mouse button for future surface taps; action key dispatch
// remains independent, including immediate-use inventory items.
inline bool commandModeAfterAction(bool current,std::string_view action,int group) {
  if(action=="select"||action=="menu"||action=="escape")return false;
  if(action=="command")return true;
  if(group==3||group==4||action=="attack"||action=="patrol")return false;
  return current;
}
// Hiding controls must not disable the game surface. Modal/edit touches stay owned by UIKit.
inline bool acceptsSurfaceTouch(bool panel,bool editing,bool collapsed,bool overlayTouch,bool nativeModal=false) {
  if(nativeModal)return false;
  (void)collapsed; // Visibility is independent of surface input.
  return !panel&&!editing&&!overlayTouch;
}
struct KeyEdge { int code; bool down; };
class GroupChord {
  int control=0,number=0;
public:
  bool armed() const{return control!=0;}
  std::vector<KeyEdge> toggle(int ctrl) {
    if(control)return cancel();
    if(ctrl<=0||ctrl>=512)return {};
    control=ctrl;return {{control,true}};
  }
  std::vector<KeyEdge> begin(int key) {
    if(!control||number||key<=0||key>=512)return {};
    number=key;return {{number,true}};
  }
  std::vector<KeyEdge> cancel(){
    std::vector<KeyEdge> edges;
    if(number)edges.push_back({number,false});
    if(control)edges.push_back({control,false});
    control=number=0;return edges;
  }
  std::vector<KeyEdge> finish(){return cancel();}
};
// UIKit may deliver several gesture callbacks before the next layout pass.
class LayoutDrag {
  Point anchor{0,0};
public:
  Point position(Point displayedCenter,Point translation,bool began) {
    if(began)anchor=displayedCenter;
    return {anchor.x+translation.x,anchor.y+translation.y};
  }
};
// Each UI owner acquires/releases once. Only the first/last owner emits an
// SDL edge, so configurable duplicate bindings cannot release each other.
class KeyHolds {
  std::map<int,unsigned> refs;
public:
  bool press(int code){if(code<=0||code>=512)return false;auto& n=refs[code];if(n>=64)return false;return n++==0;}
  bool release(int code){auto i=refs.find(code);if(i==refs.end())return false;if(--i->second)return false;refs.erase(i);return true;}
  bool held(int code) const{return refs.count(code)!=0;}
  std::vector<int> keys() const{std::vector<int> result;for(auto [key,n]:refs)result.push_back(key);return result;}
};
enum class Kind { Move,Button,Zoom,Cancel };
// tap is set only after a completed single-finger click. Drag/cancel edges
// remain unmarked, even when their coordinates coincide with a target.
struct Output { Kind kind; Point point; int code=0; bool down=false; bool tap=false; };
// Gesture state owns at most two touches. A multi-touch sequence never falls
// back to a click when a finger lifts. Platform lifecycle cancellation calls
// cancel(), releasing every stateful output exactly once.
class Gesture {
  std::map<int64_t,Point> fingers;
  Point anchor{}, last{},center{},multiAnchor{},zoomAnchor{};
  bool dragging=false,multi=false,panning=false,zooming=false,cameraDragging=false;
  double initialSpan=0,zoomSpan=0,zoomReferenceSpan=0;
  int held=1;
  bool cancelCandidate=false,longPressed=false;
  std::chrono::steady_clock::time_point began;
  Point centroid() const { Point p{0,0};for(auto [id,q]:fingers){p.x+=q.x;p.y+=q.y;}if(!fingers.empty()){p.x/=fingers.size();p.y/=fingers.size();}return p; }
  double span() const {if(fingers.size()!=2)return 0;auto a=fingers.begin();Point p=a++->second,q=a->second;return std::hypot(p.x-q.x,p.y-q.y);}
  std::vector<Output> stopPan() {
    if(!cameraDragging)return {};
    cameraDragging=false;return {{Kind::Button,center,2,false}};
  }
  std::vector<Output> pan(Point p) {
    if(p.x==center.x&&p.y==center.y)return {};
    std::vector<Output> out;
    // The original TFT middle drag pans inversely and proportionally. Keep
    // its full coordinate stream; direction keys discard distance and coast.
    if(!cameraDragging){out={{Kind::Move,center},{Kind::Button,center,2,true}};cameraDragging=true;}
    out.push_back({Kind::Move,p});center=p;return out;
  }

public:
  bool singleFingerPan=false;
  int button=1;
  std::vector<Output> begin(int64_t id,Point p) {
    if(fingers.count(id))return {};
    if(fingers.size()>=2){cancelCandidate=false;return {};}
    fingers[id]=p;
    if(fingers.size()==1){began=std::chrono::steady_clock::now();cancelCandidate=false;longPressed=false;anchor=last=center=p;held=button;multi=false;panning=false;zooming=false;return {{Kind::Move,p}};}
    cancelCandidate=!longPressed&&!dragging&&!panning&&!cameraDragging;
    multi=true;auto stopped=stopPan();zooming=false;center=multiAnchor=centroid();initialSpan=zoomSpan=span();
    if(panning){panning=false;return stopped;}
    if(dragging){dragging=false;return {{Kind::Button,last,held,false}};}
    return {};
  }
  std::vector<Output> longPress() {
    if(fingers.size()!=1||multi||dragging||panning||cameraDragging||longPressed||held!=1)return {};
    longPressed=true;cancelCandidate=false;
    return {{Kind::Move,anchor},{Kind::Button,anchor,3,true},{Kind::Button,anchor,3,false}};
  }
  std::vector<Output> move(int64_t id,Point p) {return moveMany({{id,p}});}
  // Consume one UIKit event atomically, avoiding a false pinch between the
  // sequential updates of two fingers moving together.
  std::vector<Output> moveMany(const std::map<int64_t,Point>& changed) {
    bool found=false;Point p=last;
    for(auto [id,q]:changed){auto it=fingers.find(id);if(it==fingers.end())continue;if(!std::isfinite(q.x)||!std::isfinite(q.y))continue;it->second=q;p=q;found=true;}
    if(!found||longPressed)return {};
    if(multi){
      if(fingers.size()!=2)return {};
      Point c=centroid();double currentSpan=span();
      if(std::hypot(c.x-multiAnchor.x,c.y-multiAnchor.y)>8||std::abs(currentSpan-initialSpan)>8)cancelCandidate=false;
      if(!zooming&&std::abs(currentSpan-initialSpan)>16&&
         std::abs(currentSpan-initialSpan)>initialSpan*.08&&
         std::abs(currentSpan-initialSpan)>1.5*std::hypot(c.x-multiAnchor.x,c.y-multiAnchor.y)){
        zooming=true;zoomAnchor=c;zoomReferenceSpan=currentSpan;
      }
      if(zooming){
        // Translation must clearly dominate span change before leaving zoom.
        // Rebase to the last emitted zoom position, not the original pan,
        // so a pinch followed by a drag neither locks nor jumps the camera.
        double travel=std::hypot(c.x-zoomAnchor.x,c.y-zoomAnchor.y);
        if(travel>16&&travel>1.5*std::abs(currentSpan-zoomReferenceSpan)){
          zooming=false;center=zoomAnchor;multiAnchor=c;initialSpan=zoomSpan=currentSpan;
          return pan(c);
        }
        int ticks=static_cast<int>(std::clamp((currentSpan-zoomSpan)/16.,-4.,4.));
        auto out=stopPan();
        if(ticks){zoomSpan+=ticks*16.;zoomAnchor=c;zoomReferenceSpan=currentSpan;out.push_back({Kind::Zoom,{},ticks});}
        return out;
      }
      // Rebase only after translation clearly dominates. Keeping the old
      // gesture origin forever prevents pinch after a long pan; rebasing on
      // every sample instead loses slow pinch accumulation.
      double travel=std::hypot(c.x-multiAnchor.x,c.y-multiAnchor.y);
      if(travel>16&&travel>1.5*std::abs(currentSpan-initialSpan)){
        multiAnchor=c;initialSpan=zoomSpan=currentSpan;
      }
      return pan(c);
    }
    if(singleFingerPan){
      if(!panning&&std::hypot(p.x-anchor.x,p.y-anchor.y)<8)return {};
      panning=true;last=p;return pan(p);
    }
    last=p;
    if(!dragging){if(std::hypot(p.x-anchor.x,p.y-anchor.y)<8)return {};
      dragging=true;return {{Kind::Move,anchor},{Kind::Button,anchor,held,true},{Kind::Move,p}};}
    return {{Kind::Move,p}};
  }
  // UIKit can end both fingers in one callback. Refresh the entire final
  // sample before the first end() consumes the centroid and releases middle.
  std::vector<Output> endMany(const std::map<int64_t,Point>& ended) {
    for(auto [id,p]:ended){auto it=fingers.find(id);
      if(it!=fingers.end()&&std::isfinite(p.x)&&std::isfinite(p.y))it->second=p;
    }
    if(multi&&fingers.size()==2){auto c=centroid();
      if(std::hypot(c.x-multiAnchor.x,c.y-multiAnchor.y)>8||std::abs(span()-initialSpan)>8)cancelCandidate=false;
    }
    std::vector<Output> out;
    for(auto [id,p]:ended){auto edges=end(id,p);out.insert(out.end(),edges.begin(),edges.end());}
    return out;
  }
  std::vector<Output> end(int64_t id,Point p) {
    auto it=fingers.find(id);if(it==fingers.end())return {};
    if(longPressed){fingers.erase(it);if(fingers.empty()){longPressed=false;multi=false;}return {};}
    std::vector<Output> finalPan;
    if(multi&&fingers.size()==2&&cameraDragging&&!zooming&&std::isfinite(p.x)&&std::isfinite(p.y)){
      it->second=p;finalPan=pan(centroid());
    }
    if(multi&&std::isfinite(p.x)&&std::isfinite(p.y)&&std::hypot(p.x-it->second.x,p.y-it->second.y)>8)cancelCandidate=false;
    fingers.erase(it);
    if(multi){auto stopped=stopPan();finalPan.insert(finalPan.end(),stopped.begin(),stopped.end());
      if(fingers.empty()){
        multi=false;
        if(cancelCandidate&&std::chrono::steady_clock::now()-began<std::chrono::milliseconds(300))finalPan.push_back({Kind::Cancel,{},27});
        cancelCandidate=false;
      }return finalPan;}
    if(panning){panning=false;std::vector<Output> out;if(std::isfinite(p.x)&&std::isfinite(p.y))out=pan(p);auto stopped=stopPan();out.insert(out.end(),stopped.begin(),stopped.end());return out;}
    if(dragging){dragging=false;return {{Kind::Move,p},{Kind::Button,p,held,false}};}
    return {{Kind::Move,p},{Kind::Button,p,held,true,true},{Kind::Button,p,held,false,true}};
  }
  std::vector<Output> cancel(){
    std::vector<Output> out;if(dragging)out.push_back({Kind::Button,last,held,false});
    auto stopped=stopPan();out.insert(out.end(),stopped.begin(),stopped.end());
    fingers.clear();longPressed=false;cancelCandidate=false;dragging=false;multi=false;panning=false;zooming=false;return out;
  }
};
}
