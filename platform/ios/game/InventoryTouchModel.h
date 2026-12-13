#pragma once
#include "CommandPopupModel.h"
namespace refrozen::ios::popup {
// Own an inventory-origin sequence until every finger lifts. No game event is
// sent while deciding: a drag can never accidentally consume an item.
class InventoryGesture {
 Point origin;uint64_t began=0;bool valid=false,held=false,moved=false,inspected=false;
public:
 enum Result {None,Use,Drop};
 void begin(Point p,uint64_t now){origin=p;began=now;valid=std::isfinite(p.x)&&std::isfinite(p.y);held=moved=inspected=false;}
 void cancel(){valid=false;}
 // Called by the owning recognizer's 550ms timer, after identity validation.
 // Inspection consumes a stationary release but preserves direct dragging.
 bool inspect(){if(!valid||moved||inspected)return false;held=inspected=true;return true;}
 void move(Point p,uint64_t now){
  if(!valid)return;
  if(!std::isfinite(p.x)||!std::isfinite(p.y)||now<began){cancel();return;}
  if(!moved&&std::hypot(p.x-origin.x,p.y-origin.y)<=8&&now-began>=550)held=true;
  if(std::hypot(p.x-origin.x,p.y-origin.y)>8){
   // A finger held stationary may first report movement after the timer.
   if(!moved&&now-began>=550)held=true;
   moved=true;
  }
 }
 Result end(Point p,uint64_t now){
  const bool accept=valid&&now>=began&&std::isfinite(p.x)&&std::isfinite(p.y);
  valid=false;
  if(!accept)return None;
  if(std::hypot(p.x-origin.x,p.y-origin.y)<=8&&!moved&&!held&&now-began<550)return Use;
  return moved&&std::hypot(p.x-origin.x,p.y-origin.y)>8?Drop:None;
 }
};
struct InventoryCell {
 uint32_t type=0,button=0;std::array<uint32_t,2> reference{};Rect rect;
 bool operator==(const InventoryCell&)const=default;
};
struct InventoryState {
 bool valid=false;uint32_t ui=0,bar=0,ability=0;Selection selection;Rect world;
 std::array<InventoryCell,6> cells{};
 bool operator==(const InventoryState&)const=default;
};
inline bool contains(Rect r,Point p){return std::isfinite(p.x)&&std::isfinite(p.y)&&p.x>=r.left&&p.x<r.right&&p.y>=r.top&&p.y<r.bottom;}
// Pinned TFT: CGameUI+3c4 -> CInfoPanel+148 -> CInventoryBar. Six
// eight-byte slots at bar+130: type ID, button. Unit+1f8 is inventory ability;
// 26EC20 -> 0F0F00 reads the two-word item reference at ability+70+slot*12.
// Buttons use CLayoutFrame+44..50/+54. The world frame is UI+3bc,
// bottom/left/top/right at +12c..138 (original 6072e0); UI+3fc is
// CChatEditBar, whose offsets must never be interpreted as world geometry.
// Only for a checked state captured on the same guest owner, with no guest
// call or GPU readback boundary in between. Interactive dispatch below still
// obtains a fresh complete state instead of trusting a UIKit snapshot.
template<class Read> InventoryState readInventoryCells(Read read,const State& state){
 InventoryState s;
 if(!state.valid||state.selection.count!=1)return s;
 auto field=[&](uint32_t p,uint32_t o,uint32_t& v){return p&&p<=UINT32_MAX-o-3&&read(p+o,v);};
 auto rect=[&](uint32_t p,Rect& out,bool world=false){
  uint32_t valid;std::array<float,4> r;
  if(!world&&(!field(p,0x54,valid)||!valid))return false;
  for(unsigned i=0;i<4;++i){uint32_t b;if(!field(p,(world?0x12c:0x44)+i*4,b))return false;r[i]=std::bit_cast<float>(b);if(!std::isfinite(r[i]))return false;}
  out={r[1]/.8,1-r[2]/.6,r[3]/.8,1-r[0]/.6};
  return out.left>=-.001&&out.top>=-.001&&out.right<=1.001&&out.bottom<=1.001&&out.width()>0&&out.height()>0;
 };
 uint32_t info,vt,visible,count,array,world;
 s.ui=state.ui;s.selection=state.selection;
 if(!field(s.ui,0x3c4,info)||!field(info,0x148,s.bar)||!field(s.bar,0,vt)||vt!=0x6F93EEAC||
    !field(s.bar,0x90,visible)||visible!=1||!field(s.bar,0x12c,count)||count!=6||!field(s.bar,0x130,array)||
    !field(s.selection.units[0].address,0x1f8,s.ability)||!s.ability||
    !field(s.ui,0x3bc,world)||!rect(world,s.world,true))return {};
 for(unsigned i=0;i<6;++i){auto& cell=s.cells[i];
  if(!field(array,i*8,cell.type)||!field(array,i*8+4,cell.button)||!rect(cell.button,cell.rect)||
     !field(s.ability,0x70+i*12,cell.reference[0])||!field(s.ability,0x74+i*12,cell.reference[1]))return {};
 }
 s.valid=true;return s;
}
template<class Read> InventoryState readInventory(Read read,uint32_t expectedMode=0){
 return readInventoryCells(read,readState(read,expectedMode));
}
// Original CTargetMode constructor 2f8280 writes vtable 935dec;
// CGameUI constructs this controller at +210. Only this exact controller
// may complete our right-slot operation, never an arbitrary modal state.
template<class Read> uint32_t inventoryTargetMode(Read read,uint32_t ui){
 uint32_t mode=0,vt=0;
 return ui&&ui<=UINT32_MAX-0x213&&read(ui+0x210,mode)&&mode&&
        mode<=UINT32_MAX-3&&read(mode,vt)&&vt==0x6F935DEC?mode:0;
}
struct InventoryHit {InventoryState state;unsigned slot=0;uint64_t born=0;int width=0,height=0;};
inline bool occupied(const InventoryHit& h){return h.state.valid&&h.slot<6&&h.state.cells[h.slot].type&&
 (h.state.cells[h.slot].reference[0]&h.state.cells[h.slot].reference[1])!=UINT32_MAX;}
// Only the original world or another inventory frame may complete a drag.
// Empty cells remain destinations; TFT decides move/swap eligibility itself.
inline bool inventoryDestination(const InventoryHit& h,Point p){
 if(!occupied(h))return false;
 if(contains(h.state.world,p))return true;
 for(unsigned slot=0;slot<6;++slot)if(slot!=h.slot&&contains(h.state.cells[slot].rect,p))return true;
 return false;
}
}
