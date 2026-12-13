#pragma once
#include "CommandPopupModel.h"
#include "TouchControlsModel.h"
#include <string>
#include <string_view>
#include <vector>
namespace refrozen::ios::popup {
struct CommandInfo {
 std::string name; // Copied bytes, decoded by UIKit. Never a guest pointer.
 // Original tooltip order: gold, lumber, mana, food. Missing is not zero.
 std::array<std::optional<uint32_t>,4> costs{};
};
// TFT 1.26a 6F337A00/6F337AC0 copy a 0x60-byte title to +2c.
// 6F34F300/6F34F430 pass +58c/+590/+594/+598 to the original tooltip.
template<class Read> CommandInfo readCommandInfo(Read read,const Cell& cell){
 CommandInfo info;const uint32_t data=cell.words[10];uint32_t kind=0;
 if(!cell.occupied()||data>UINT32_MAX-0x59b||!read(data+0x28,kind)||kind>1)return info;
 for(unsigned i=0;i<96;i+=4){
  uint32_t word=0;if(!read(data+0x2c+i,word)){info.name.clear();break;}
  bool ended=false;
  for(unsigned j=0;j<4;++j){const char c=char(word>>(j*8));if(!c){ended=true;break;}info.name+=c;}
  if(ended)break;
  if(i==92)info.name.clear(); // An unterminated buffer is not a usable title.
 }
 for(unsigned i=0;i<4;++i){uint32_t value=0;
  if(read(data+0x58c+i*4,value)&&value<=INT32_MAX)info.costs[i]=value;
 }
 return info;
}
inline unsigned constructionRank(uint32_t order){
 // Standard supply, barracks, altar, economy and town hall first. Unknown
 // custom-map commands retain original relative order and dispatch slots.
 constexpr std::array<std::string_view,5> rows={
  "hhouoburemowuzig", "hbarobareaomusep", "haltoalteateuaod",
  "hlumowarehunugrv", "htowogreetolunpl"};
 char code[4];for(unsigned i=0;i<4;++i)code[i]=char(order>>((3-i)*8));
 for(unsigned rank=0;rank<rows.size();++rank)
  for(size_t i=0;i+4<=rows[rank].size();i+=4)if(rows[rank].substr(i,4)==std::string_view(code,4))return rank;
 return 5;
}
inline std::vector<unsigned> displaySlots(const State& state){
 std::vector<unsigned> slots;
 for(unsigned i=0;i<12;++i)if(state.cells[i].occupied())slots.push_back(i);
 std::stable_sort(slots.begin(),slots.end(),[&](unsigned a,unsigned b){return constructionRank(state.cells[a].command[2])<constructionRank(state.cells[b].command[2]);});
 return slots;
}
struct WorkerPage {
 std::vector<unsigned> slots;
 std::optional<unsigned> buildSlot,returnSlot;
 bool buildings=false;
 bool paged()const{return buildSlot.has_value()||buildings;}
};
inline WorkerPage workerPage(const State& state,bool worker){
 WorkerPage page;page.slots=displaySlots(state);
 if(!worker)return page;
 bool rawOrder=false;
 for(unsigned i:page.slots){const auto& cell=state.cells[i];const auto order=cell.command[2];
  // Published buildhuman/buildorc/buildnightelf/buildundead orders.
  // Original AHbu descriptor at 6F35E390 also requires submenu flag 0x20.
  if(order>=0xd001b&&order<=0xd001e&&(cell.command[4]&0x20))page.buildSlot=i;
  if(order==851976)page.returnSlot=i;
  rawOrder|=order>0xffffff;
 }
 page.buildings=!page.buildSlot&&page.returnSlot&&rawOrder;
 const auto navigation=page.buildings?page.returnSlot:page.buildSlot;
 if(navigation)page.slots.erase(std::remove(page.slots.begin(),page.slots.end(),*navigation),page.slots.end());
 return page;
}
inline bool overheadVisible(bool enabled,bool hiddenHUD,bool showWithHUD){
 return enabled&&(hiddenHUD||showWithHUD);
}
inline Rect commandCellFrame(unsigned index,unsigned count,unsigned columns){
 const unsigned row=index/columns;
 const unsigned rowCount=std::min(columns,count-row*columns);
 const double left=16+(columns-rowCount)*48+(index%columns)*96;
 const double top=14+row*104;
 return {left,top,left+92,top+102};
}
struct CommandLayout {Rect frame{};unsigned columns=0;};
inline CommandLayout commandLayout(Point roof,Rect safe,double gap,unsigned count,
                                  double footer=0,const std::vector<refrozen::ios::Rect>& reserved={},double rail=0){
 if(!count||count>12||!std::isfinite(roof.x)||!std::isfinite(roof.y)||
    !std::isfinite(gap)||gap<0||!std::isfinite(footer)||footer<0||!std::isfinite(rail)||rail<0||
    !std::isfinite(safe.left)||!std::isfinite(safe.top)||
    !std::isfinite(safe.right)||!std::isfinite(safe.bottom)||
    safe.width()<=0||safe.height()<=0)return {};
 enum Side {Above,Below,Right,Left};
 const Side inward=roof.x<(safe.left+safe.right)/2?Right:Left;
 const bool horizontalEdge=roof.x<safe.left+safe.width()*.2||roof.x>safe.right-safe.width()*.2;
 const bool topEdge=roof.y<safe.top+safe.height()*.2;
 const std::array<Side,4> sides=horizontalEdge?std::array<Side,4>{inward,Above,Below,inward==Right?Left:Right}:
  topEdge?std::array<Side,4>{Below,inward,Above,inward==Right?Left:Right}:
          std::array<Side,4>{Above,inward,Below,inward==Right?Left:Right};
 const std::array<unsigned,6> preferred=count==6?std::array<unsigned,6>{3,4,5,6,2,1}:
                                                std::array<unsigned,6>{4,5,6,3,2,1};
 for(Side side:sides)for(unsigned columns:preferred){
  if(columns>count)continue;
  const double w=columns*96+28+rail,h=((count+columns-1)/columns)*104+28+footer;
  Rect room=safe;
  switch(side){
   case Above:room.bottom=std::min(roof.y-gap,safe.bottom);break;
   case Below:room.top=std::max(roof.y+gap,safe.top);break;
   case Right:room.left=std::max(roof.x+gap,safe.left);break;
   case Left:room.right=std::min(roof.x-gap,safe.right);break;
  }
  if(w>room.width()||h>room.height())continue;
  // Project only within this side's half-plane, so HUD avoidance cannot
  // flip an inward panel back across its selected unit.
  const double x=std::clamp(roof.x-w/2,room.left,room.right-w);
  const double y=std::clamp(roof.y-gap-h,room.top,room.bottom-h);
  auto center=refrozen::ios::avoidReserved({x+w/2,y+h/2},
   {room.left,room.top,room.width(),room.height()},w,h,reserved);
  if(center)return {{center->x-w/2,center->y-h/2,center->x+w/2,center->y+h/2},columns};
 }
 return {};
}
}
