#pragma once
#include <array>
#include <cstdint>

namespace refrozen::ios {
// Pinned 1.26a selection list and object identities. This is deliberately
// stricter than contextOrder: every selected unit must be a local worker.
struct WorkerSelection {
  uint32_t state=0,slot=0,selection=0,count=0;
  std::array<std::array<uint32_t,3>,256> units{};
  bool operator==(const WorkerSelection&) const = default;
};
template<class Read> WorkerSelection workerSelection(Read read) {
  WorkerSelection s;
  auto field=[&](uint32_t p,uint32_t o,uint32_t& v){return p&&p<=0xfffffffcu-o&&read(p+o,v);};
  uint32_t player,node;
  if(!read(0x6FAB65F4,s.state)||!field(s.state,0x28,s.slot))return {};
  s.slot&=0xffff;
  if(s.slot>=16||!field(s.state,0x58+s.slot*4,player)||!field(player,0x34,s.selection)||
     !field(s.selection,0x10,s.count)||!s.count||s.count>256||!field(s.selection,0x0c,node))return {};
  std::array<uint32_t,256> seen{};
  for(uint32_t i=0;i<s.count;++i){
    if(!node||node>=0x80000000u)return {};
    for(uint32_t j=0;j<i;++j)if(node==seen[j])return {};
    seen[i]=node;
    uint32_t unit,vt,owner,category;
    if(!field(node,8,unit)||!field(node,4,node)||!field(unit,0,vt)||vt!=0x6F931934||
       !field(unit,0x58,owner)||owner!=s.slot||!field(unit,0x248,category)||!(category&0x10)||
       !field(unit,0x0c,s.units[i][1])||!field(unit,0x10,s.units[i][2]))return {};
    s.units[i][0]=unit;
  }
  if(node&&node<0x80000000u)return {};
  return s;
}
template<class Read> uint32_t workerBuildOrder(Read read) {
  uint32_t ui,mode,vt,controller,order;
  if(!read(0x6FAB4F80,ui)||!ui||ui>0xfffffe48u||!read(ui+0x1b4,mode)||
     !mode||mode>0xfffffff0u||!read(mode,vt)||vt!=0x6F941748||!read(mode+0x0c,controller)||
     !controller||controller>0xfffffe8cu||!read(controller+0x170,order))return 0;
  return order;
}
}
