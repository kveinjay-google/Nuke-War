#pragma once
#include "InventoryTouchModel.h"
#include <vector>
namespace refrozen::ios::popup {
// TFT IsUnitType(HERO=0): 3C7EB7 -> 03FDC0. Ownership is the same
// player-slot test used by context orders. Never classify by localized name.
template<class Read,class Selected> bool ownedHero(Read read,const Selected& state) {
 if(!state.valid||state.selection.count!=1)return false;
 const auto u=state.selection.units[0].address;uint32_t type,flags,owner,game,slot;
 return u&&u<=UINT32_MAX-0x5f&&read(u+0x30,type)&&read(u+0x5c,flags)&&
  ((type>>24)>='A'&&(type>>24)<='Z')&&!(flags&0x40000000)&&
  read(u+0x58,owner)&&read(0x6FAB65F4,game)&&game&&game<=UINT32_MAX-0x2b&&
  read(game+0x28,slot)&&(slot&0xffff)<16&&owner==(slot&0xffff);
}
inline std::vector<unsigned> heroSlots(const State& state) {
 std::vector<unsigned> slots;if(!state.valid)return slots;
 for(unsigned i=0;i<12;++i){const auto& cell=state.cells[i];if(!cell.occupied())continue;
  // Published original order IDs: smart, stop, cancel, rally, attack,
  // attackground, move, patrol, holdposition and skillmenu. Other orders
  // retain their real slots, including custom-map spells and spell books.
  switch(cell.command[2]){case 0:case 851971:case 851972:case 851976:case 851980:
   case 851983:case 851984:case 851986:case 851990:case 851993:case 852000:continue;}
  slots.push_back(i);
 }return slots;
}
class SkillAim {
 Point origin{},delta{};bool active=false,inspected=false;
public:
 enum Result {None,Tap,Cast};
 void begin(Point p){origin=p;delta={};active=std::isfinite(p.x)&&std::isfinite(p.y);inspected=false;}
 void cancel(){active=false;}
 void move(Point p){if(!active)return;if(!std::isfinite(p.x)||!std::isfinite(p.y)){cancel();return;}delta={p.x-origin.x,p.y-origin.y};}
 bool inspect(){if(!active||inspected||std::hypot(delta.x,delta.y)>8)return false;inspected=true;return true;}
 bool cancelled()const{return !active||std::hypot(delta.x,delta.y)>156;}
 Point vector()const{const double length=std::hypot(delta.x,delta.y),scale=std::max(56.,length);return {delta.x/scale,delta.y/scale};}
 Result end(Point p){move(p);const bool valid=!cancelled()&&!inspected;active=false;return !valid?None:std::hypot(delta.x,delta.y)>8?Cast:Tap;}
};
// Screen-space aiming, never fabricated world units/range. The original target
// picker validates unit targets and the spell's real cast range at execution.
inline std::optional<Point> aimTarget(Point hero,Point stick,Rect world,double aspect) {
 if(!contains(world,hero)||!std::isfinite(stick.x)||!std::isfinite(stick.y)||
    !std::isfinite(aspect)||aspect<=0||aspect>16||world.width()<=0||world.height()<=0)return {};
 const double length=std::max(1.,std::hypot(stick.x,stick.y));
 return Point{std::clamp(hero.x+stick.x/length*world.width()*.4,world.left,world.right-1e-6),
  std::clamp(hero.y+stick.y/length*world.width()*.4*aspect,world.top,world.bottom-1e-6)};
}
}
