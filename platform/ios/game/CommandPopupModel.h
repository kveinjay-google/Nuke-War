#pragma once
#include <array>
#include <bit>
#include <cmath>
#include <algorithm>
#include <cstdint>
#include <optional>
namespace refrozen::ios::popup {
struct Rect {double left=0,top=0,right=0,bottom=0;double width()const{return right-left;}double height()const{return bottom-top;}bool operator==(const Rect&)const=default;};
struct Point {double x=0,y=0;};
struct Unit {uint32_t address=0,index=0,generation=0;bool operator==(const Unit&)const=default;};
struct Selection {uint32_t object=0,count=0;std::array<Unit,256> units{};bool contains(uint32_t p)const{for(unsigned i=0;i<count;++i)if(units[i].address==p)return true;return false;}bool operator==(const Selection&)const=default;};
struct Cell {
 uint32_t button=0,visible=0;Rect rect;std::array<uint32_t,11> words{};
 // Original CCommandButtonData can be rewritten without reallocating. Include
 // the dispatch identity, not just its pointer, in every queued command lease.
 std::array<uint32_t,6> command{};
 bool occupied()const{return visible&&words[10]&&command[0]==0x6F93C8A4;}
 bool operator==(const Cell&)const=default;
};
struct State {bool valid=false;uint32_t ui=0,bar=0;Selection selection;std::array<Cell,12> cells{};unsigned count()const{unsigned n=0;for(const auto& c:cells)if(c.occupied())++n;return n;}bool operator==(const State&)const=default;};
struct Owner {bool valid=false;uint32_t ui=0,bar=0,controller=0,game=0,slot=0,player=0;Selection selection;bool operator==(const Owner&)const=default;};
// Pinned TFT 1.26a: CGameUI+3c8 -> CGrid; rows/columns 124/128,
// row descriptors at 154, 16 bytes each, cell pointer at descriptor+8.
// CLayoutFrame rectangle is bottom,left,top,right at +44..50, valid +54.
// Pinned TFT 1.26a RTTI: CGameUI+3c0 -> CMinimap, ctor 6F36D9F0,
// vtable 6F94002C -> COL 6F9D51A8 -> type 6FA78560 (CMinimap).
// +3f4 / 6F9401E4 is CPortraitButton, NOT a minimap. +3f8 is time-of-day.
// CFrame ctor 6F608200 embeds CLayoutFrame at +b4 (ctor 6F6065C0).
// Its rectangle is +f8..104, valid +108; +12c..138 is the parent clip.
// CGameUI 6F2FF386/6F2FF3B9 sets anchors on that embedded layout.
template<class Read> std::optional<Rect> readMinimap(Read read){
 auto field=[&](uint32_t p,uint32_t off,uint32_t& v){return p&&p<=UINT32_MAX-off-3&&read(p+off,v);};
 uint32_t ui,map,vt,valid;std::array<float,4> r{};
 if(!read(0x6FAB4F80,ui)||!field(ui,0x3c0,map)||!field(map,0,vt)||vt!=0x6F94002C||!field(map,0x108,valid)||!valid)return {};
 for(unsigned i=0;i<4;++i){uint32_t bits;if(!field(map,0xf8+i*4,bits))return {};r[i]=std::bit_cast<float>(bits);if(!std::isfinite(r[i]))return {};}
 Rect a{r[1]/.8,1-r[2]/.6,r[3]/.8,1-r[0]/.6};
 if(a.left<0||a.top<0||a.right>1||a.bottom>1||a.width()<=0||a.height()<=0)return {};
 return a;
}
// Original TFT minimap raster: 6F36EEB8/6F36EEE3 store centered
// 256-texel padding at +214/+218; 6F361A2F/6F361A4C apply these offsets
// to terrain/fog/unit raster coordinates. +624 gates an initialized map.
// This deliberately does not inspect black pixels (unexplored fog is black).
template<class Read> std::optional<Rect> readMinimapContent(Read read){
 auto frame=readMinimap(read);if(!frame)return {};
 uint32_t ui=0,map=0,ready=0,x=0,y=0;
 if(!read(0x6FAB4F80,ui)||!read(ui+0x3c0,map)||map>UINT32_MAX-0x627||
    !read(map+0x624,ready)||!ready||!read(map+0x214,x)||!read(map+0x218,y))return {};
 if(x>=128||y>=128)return {};
 const double dx=frame->width()*x/256.,dy=frame->height()*y/256.;
 return Rect{frame->left+dx,frame->top+dy,frame->right-dx,frame->bottom-dy};
}
// Selection/controller identity is checked every frame; command geometry and
// descriptions can then use the existing bounded capture interval.
template<class Read> Owner readOwner(Read read,uint32_t expectedMode=0){
 Owner s;
 auto field=[&](uint32_t p,uint32_t off,uint32_t& v){return p&&p<=UINT32_MAX-off-3&&read(p+off,v);};
 uint32_t active,node,vt;
 if(!read(0x6FAB4F80,s.ui)||!field(s.ui,0x1b4,active)||!active||
    !field(s.ui,0x214,s.controller)||active!=(expectedMode?expectedMode:s.controller)||!field(s.ui,0x3c8,s.bar)||
    !read(0x6FAB65F4,s.game)||!field(s.game,0x28,s.slot))return {};
 s.slot&=0xffff;
 if(s.slot>=16||!field(s.game,0x58+s.slot*4,s.player)||!field(s.player,0x34,s.selection.object)||
    !field(s.selection.object,0x10,s.selection.count)||!s.selection.count||s.selection.count>256||
    !field(s.selection.object,0x0c,node))return {};
 for(unsigned i=0;i<s.selection.count;++i){
   if(!node||node>=0x80000000u)return {};
   auto& u=s.selection.units[i];
   if(!field(node,8,u.address)||!field(u.address,0,vt)||vt!=0x6F931934||
      !field(u.address,0x0c,u.index)||!field(u.address,0x10,u.generation))return {};
   for(unsigned j=0;j<i;++j)if(s.selection.units[j].address==u.address)return {};
   if(!field(node,4,node))return {};
 }
 if(node&&node<0x80000000u)return {};
 s.valid=true;return s;
}
template<class Read> State readState(Read read,uint32_t expectedMode=0){
 const auto owner=readOwner(read,expectedMode);if(!owner.valid)return {};
 State s;s.ui=owner.ui;s.bar=owner.bar;s.selection=owner.selection;
 auto field=[&](uint32_t p,uint32_t off,uint32_t& v){return p&&p<=UINT32_MAX-off-3&&read(p+off,v);};
 uint32_t vt,rows,cols,array;
 if(!field(s.bar,0x124,rows)||rows!=3||!field(s.bar,0x128,cols)||cols!=4||!field(s.bar,0x154,array))return {};
 for(unsigned row=0;row<3;++row){
   uint32_t count,cells;
   if(!field(array,row*16+4,count)||count!=4||!field(array,row*16+8,cells))return {};
   for(unsigned col=0;col<4;++col){
     auto& cell=s.cells[row*4+col];uint32_t valid;std::array<float,4> r{};
     if(!field(cells,col*4,cell.button)||!field(cell.button,0,vt)||vt!=0x6F93EBC4||
        !field(cell.button,0x94,cell.visible)||!field(cell.button,0x54,valid)||!valid)return {};
     for(unsigned i=0;i<4;++i){uint32_t bits;if(!field(cell.button,0x44+i*4,bits))return {};r[i]=std::bit_cast<float>(bits);if(!std::isfinite(r[i]))return {};}
     cell.rect={r[1]/.8,1-r[2]/.6,r[3]/.8,1-r[0]/.6};
     auto a=cell.rect;if(a.left<-.001||a.top<-.001||a.right>1.001||a.bottom>1.001||a.width()<=0||a.height()<=0)return {};
     for(unsigned i=0;i<cell.words.size();++i)if(!field(cell.button,0x168+i*4,cell.words[i]))return {};
     // +94 is original visibility; +190 is null for unused command cells.
     // Do not filter cost/cooldown/disabled buttons: the original game owns
     // their drawing and click validation (6F35E390 / 6F35E4E0).
     if(const auto data=cell.words[10]){
       for(unsigned i=0;i<cell.command.size();++i)if(!field(data,i*4,cell.command[i]))return {};
       if(cell.command[0]!=0x6F93C8A4)return {};
     }
   }
 }
 s.valid=true;return s;
}
inline Rect placePanel(Point roof,Rect safe,double gap=28.,unsigned count=12){
 // Never move below the model or clamp toward it to fit the screen. If there
 // is insufficient room above, suppress the popup until the camera has room.
 if(!count||count>12)return {};
 const double w=std::min(count,4u)*48+8,h=((count+3)/4)*48+8;
 if(!std::isfinite(roof.x)||!std::isfinite(roof.y)||!std::isfinite(gap)||gap<0||safe.width()<w||safe.height()<h)return {};
 const double bottom=std::min(roof.y-gap,safe.bottom);
 if(bottom-h<safe.top)return {};
 const double x=std::clamp(roof.x-w/2,safe.left,safe.right-w);
 return {x,bottom-h,x+w,bottom};
}

class Lease {
 uint32_t id_=0;unsigned slot_=0;uint64_t born_=0;State state_{};
 public:
 struct Hit{bool valid=false;unsigned slot=0;};
 bool owns(uint32_t id)const{return id_&&id==id_;}
 bool offer(uint32_t id,unsigned slot,uint64_t born,const State& state){
   if(id_&&born>born_&&born-born_>750)reset();
   if(id_||!id||slot>=12||!state.valid||!state.cells[slot].occupied())return false;
   id_=id;slot_=slot;born_=born;state_=state;return true;
 }
 Hit consume(uint32_t id,uint64_t now,const State& current,uint64_t minimumBorn){
   if(!id_||id!=id_)return {};
   id_=0;
   if(now<born_||now-born_>750||born_<minimumBorn||!current.valid||!(current==state_))return {};
   return {true,slot_};
 }
 void reset(){id_=0;}
};
}
