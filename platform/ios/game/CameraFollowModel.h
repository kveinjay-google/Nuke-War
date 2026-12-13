#pragma once
#include "TouchSelection.h"
#include "CameraFollow.h"
#include <algorithm>
#include <array>
#include <optional>
#include <span>
#include <cmath>
namespace refrozen::ios {
struct FollowPoint {float x=0,y=0;};
inline std::optional<FollowPoint> selectionCenter(std::span<const FollowPoint> points){
 if(points.empty()||points.size()>256)return {};
 double x=0,y=0;
 for(auto p:points){if(!std::isfinite(p.x)||!std::isfinite(p.y))return {};x+=p.x;y+=p.y;}
 return FollowPoint{float(x/points.size()),float(y/points.size())};
}
// Exponential damping with a specified residual half-life. Uses real elapsed
// time, not a per-frame blend. Large relocations reacquire immediately so a
// teleport or a distant newly selected group cannot stay outside the view.
inline FollowPoint followStep(FollowPoint camera,FollowPoint target,FollowMode mode,uint64_t elapsedMs,int halfLifeMs){
 if(mode!=FollowMode::Buffered||!std::isfinite(camera.x)||!std::isfinite(camera.y))return target;
 const double dx=double(target.x)-camera.x,dy=double(target.y)-camera.y;
 if(std::hypot(dx,dy)>2048||std::hypot(dx,dy)<.25)return target;
 const double alpha=-std::expm1(-std::log(2.)*std::min<uint64_t>(elapsedMs,250)/std::clamp(halfLifeMs,60,300));
 return {float(camera.x+dx*alpha),float(camera.y+dy*alpha)};
}
// 4742F0 resolves component+8/+C through 03FA30, then unconditionally
// dereferences the result in 497460. A selected unit can outlive that reference
// during replacement/removal. Validate on the same guest owner before calling.
template<class Read> bool followCoordinateReady(Read read,uint32_t unit){
 auto word=[&](uint32_t p,uint32_t off,uint32_t& v){return p&&p<=UINT32_MAX-off-3&&read(p+off,v);};
 uint32_t index,generation,table,limit,array,tag,obj,actual;
 if(!word(unit,0x16c,index)||!word(unit,0x170,generation)||!read(0x6FAB7788,table))return false;
 const bool secondary=(index&0x80000000u)!=0;index&=0x7fffffffu;
 if(!word(table,secondary?0x3c:0x1c,limit)||index>=limit||
    !word(table,secondary?0x2c:0xc,array)||index>0x1ffffffeu||
    !array||array>0xfffffff8u-index*8)return false;
 const uint32_t entry=array+index*8;
 return word(entry,0,tag)&&tag==0xfffffffeu&&word(entry,4,obj)&&
        word(obj,0x18,actual)&&actual==generation;
}
struct FollowSelection {bool valid=false;uint32_t count=0;std::array<uint32_t,256> units{},indices{},generations{};bool operator==(const FollowSelection&)const=default;};
// Same selection graph as original GroupEnumUnitsSelected and popup snapshot,
// but independent of the command grid (empty/disabled command cells are legal).
template<class Read> FollowSelection readFollowSelection(Read read,uint32_t state){
 FollowSelection s;
 auto word=[&](uint32_t p,uint32_t off,uint32_t& v){return p&&p<=UINT32_MAX-off-3&&read(p+off,v);};
 uint32_t slot,player,selection,node,vt;
 if(!word(state,0x28,slot)||(slot&0xffff)>=16||!word(state,0x58+(slot&0xffff)*4,player)||
    !word(player,0x34,selection)||!word(selection,0x10,s.count)||s.count>256)return {};
 if(!s.count){s.valid=true;return s;}
 if(!word(selection,0xc,node))return {};
 for(unsigned i=0;i<s.count;++i){
  if(!node||node>=0x80000000u||!word(node,8,s.units[i])||!word(s.units[i],0,vt)||vt!=0x6F931934||
     !word(s.units[i],0xc,s.indices[i])||!word(s.units[i],0x10,s.generations[i]))return {};
  for(unsigned j=0;j<i;++j)if(s.units[i]==s.units[j])return {};
  if(!word(node,4,node))return {};
 }
 if(node&&node<0x80000000u)return {};
 s.valid=true;return s;
}
}
