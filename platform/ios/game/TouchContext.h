#pragma once
#include <cstdint>
#include <array>
namespace refrozen::ios {
// Pinned TFT 1.26a layouts: GroupEnumUnitsSelected/421A80 linked list,
// IsUnitType(PEON), GetResourceAmount, IsUnitAlly and 03FA30 reference resolver.
// Called only synchronously on the guest game thread, after its fresh picker.
// This selects the original right-command path; that path still validates the
// actual ability/target. No qualification callbacks or game-state mutation here.
template<class Read> bool contextOrder(Read read,uint32_t target,bool commandPickerOnly=false,bool ground=false) {
 auto field=[&](uint32_t p,uint32_t offset,uint32_t& v){return p&&p<=0xfffffffcu-offset&&read(p+offset,v);};
 uint32_t state,slot,player,selection,count,node;
 if(!read(0x6FAB65F4,state)||!field(state,0x28,slot))return false;
 slot&=0xffff;
 if(slot>=16||!field(state,0x58+slot*4,player)||!field(player,0x34,selection)||
    !field(selection,0x10,count)||!count||count>256||!field(selection,0x0c,node))return false;
 bool owned=false,worker=false,structure=false;
 std::array<uint32_t,256> seen{};
 for(uint32_t i=0;i<count;++i){
   if(!node||node>=0x80000000u)return false;
   for(uint32_t j=0;j<i;++j)if(seen[j]==node)return false;
   seen[i]=node;
   uint32_t unit,vt,owner,category,unitFlags;
   if(!field(node,8,unit)||!field(node,4,node))return false;
   if(!unit)continue;
   if(!field(unit,0,vt)||vt!=0x6F931934||!field(unit,0x58,owner))return false;
   if(owner!=slot)continue;
   owned=true;
   if(!field(unit,0x248,category))return false;
   worker|=(category&0x10)!=0;
   if(!field(unit,0x5c,unitFlags))return false;
   structure|=(unitFlags&0x10000)!=0;
 }
 // 421ABB/421AD9 use signed-positive links; negative sentinels end the list.
 if((node && node<0x80000000u)||!owned)return false;
 // Rally-capable structures use the same original resource picker as workers.
 // The game right handler validates the rally ability and retains the target;
 // no order IDs or spawned-unit behaviour are synthesized here.
 const bool resourceCommander=worker||structure;
 // All owned selections use the original right-command picker, including
 // heroes targeting ground items. Target routing below still preserves ally
 // selection and delegates inventory/ability qualification to the game.
 if(commandPickerOnly)return true;
 // Terrain is authorized only for a freshly classified ground pick.
 if(ground)return target==0;
 uint32_t vt,flags,owner;
 if(!field(target,0,vt))return false;
 // The full original command handler decides whether a destructible can be
 // harvested (trees) or attacked; never pretend every destructible is a tree.
 if(vt==0x6F92EAF4)return resourceCommander;
 // CItem RTTI and constructor 6F2B754D, pinned 1.26a. Never read unit
 // ownership/flags from an item; the original right handler validates pickup.
 if(vt==0x6F9320B4)return true;
 if(vt!=0x6F931934||!field(target,0x5c,flags))return false;
 if(resourceCommander&&(flags&0x20000))return true;
 if(!field(target,0x58,owner)||owner>=16)return false;
 // IsUnitType(STRUCTURE=2): 3C7ECA -> 26DE50(arg0), unit+5C bit16.
 // Preserve own-unit selection; only workers route own buildings through the
 // original right handler, which validates assist/repair abilities and state.
 if(owner==slot)return worker&&(flags&0x10000);

 uint32_t relation,index,generation,table,limit,array,tag,obj,actual,mask;
 if(!field(player,0x38,relation)||!field(relation,0x40,index)||!field(relation,0x44,generation)||
    !read(0x6FAB7788,table))return false;
 bool secondary=(index&0x80000000u)!=0;index&=0x7fffffff;
 if(!field(table,secondary?0x3c:0x1c,limit)||index>=limit||
    !field(table,secondary?0x2c:0x0c,array)||index>0x1ffffffeu||
    !array||array>0xfffffff8u-index*8)return false;
 uint32_t entry=array+index*8;
 if(!field(entry,0,tag)||tag!=0xfffffffe||!field(entry,4,obj)||
    !field(obj,0x18,actual)||actual!=generation||!field(obj,0x78,mask))return false;
 return !(mask&(1u<<owner));
}
}
