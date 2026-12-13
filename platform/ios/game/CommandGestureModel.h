#pragma once
#include "TouchControlsModel.h"
namespace refrozen::ios {
// Own the entire skill-cell sequence. A drag never becomes a world drag,
// and inspecting or toggling consumes the eventual finger release.
class CommandGesture {
 Point origin{};bool active=false,stationary=false,holdAuto=false;
public:
 enum Intent {None,Tap,Right,Inspect};
 void begin(Point p,bool holdForAutocast=false){holdAuto=holdForAutocast;origin=p;active=stationary=std::isfinite(p.x)&&std::isfinite(p.y);}
 void cancel(){active=stationary=false;}
 Intent move(Point p){
  if(!active)return None;
  if(!std::isfinite(p.x)||!std::isfinite(p.y)){cancel();return None;}
  const double dx=std::abs(p.x-origin.x),dy=p.y-origin.y;
  if(std::hypot(dx,dy)>8)stationary=false;
  if(dy>=24&&dy>=1.5*dx){cancel();return holdAuto?Inspect:Right;}
  if(dx>=24||dy<=-24)cancel();
  return None;
 }
 Intent inspect(){if(!active||!stationary)return None;cancel();return holdAuto?Right:Inspect;}
 Intent end(Point p){
  const auto swipe=move(p);if(swipe!=None)return swipe;
  const bool tap=active&&stationary;cancel();return tap?Tap:None;
 }
};
}
