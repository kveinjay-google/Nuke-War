#pragma once
#include "HeroSkillModel.h"
namespace refrozen::ios::popup {
// UIKit-side gesture policy only. Actual orders use the original command grid
// on the guest owner; no guest pointer is dereferenced here.
class HeroMovement {
 Selection selection{};Point direction{};
 bool held=false,blocked=false,stopping=false,issued=false;
 uint64_t last=0,release=0;
public:
 enum class Intent {None,Move,Stop};
 bool active()const{return held&&!blocked;}
 Point vector()const{return direction;}
 void cancel(){*this={};}
 void suspend(){blocked=held;stopping=false;}
 void input(Point p,const Selection& current){
  if(!std::isfinite(p.x)||!std::isfinite(p.y)){cancel();return;}
  const double length=std::hypot(p.x,p.y);
  if(length<=.22){
   if(held&&!blocked){stopping=true;release=0;}
   held=false;blocked=false;direction={};return;
  }
  if(!held){selection=current;held=true;issued=false;stopping=false;}
  if(current!=selection){blocked=true;stopping=false;}
  direction={p.x/std::max(1.,length),p.y/std::max(1.,length)};
 }
 Intent poll(const Selection& current,uint64_t now){
  if(current!=selection){blocked=held;stopping=false;return Intent::None;}
  if(stopping){if(!release)release=now;if(now<release||now-release>750){stopping=false;return Intent::None;}return Intent::Stop;}
  if(!held||blocked||(issued&&(now<last||now-last<160)))return Intent::None;
  return Intent::Move;
 }
 void accept(Intent intent,uint64_t now){if(intent==Intent::Stop)stopping=false;else if(intent==Intent::Move){last=now;issued=true;}}
};
// Published TFT order IDs. Search the current descriptor instead of assuming
// Move/Stop occupy a particular grid index or using localized hotkeys.
inline std::optional<unsigned> heroMotionSlot(const State& state,bool stop){
 if(!state.valid)return {};
 for(unsigned i=0;i<12;++i)if(state.cells[i].occupied()&&state.cells[i].command[2]==(stop?851972u:851986u))return i;
 return {};
}
}
