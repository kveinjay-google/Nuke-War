#pragma once
#include <algorithm>
#include <array>
#include <atomic>
#include <cstdint>
namespace refrozen::ios::groups {
struct Snapshot {bool valid=false;uint16_t mask=0;};
inline int digitGroup(char digit){return digit=='0'?9:digit>='1'&&digit<='9'?digit-'1':-1;}
struct Unit {uint32_t address=0,index=0,generation=0;auto operator<=>(const Unit&)const=default;};
// Pinned TFT 1.26a: 6F421F00 copies group manager+14+index*14h;
// 6F421A80 enumerates list+0C/count+10, node+08 unit/node+04 next.
// Called only at a guest presentation boundary, never from UIKit.
template<class Read> Snapshot readSnapshot(Read read){
 auto word=[&](uint32_t p,uint32_t off,uint32_t& v){return p&&p<=UINT32_MAX-off-3&&read(p+off,v);};
 uint32_t state=0,slot=0,player=0,manager=0;
 if(!read(0x6FAB65F4,state)||!word(state,0x28,slot)||(slot&0xffff)>=16||
    !word(state,0x58+(slot&0xffff)*4,player)||!word(player,0x34,manager))return {};
 struct List {uint32_t head=0,count=0;std::array<Unit,256> units{};};
 auto list=[&](uint32_t p,List& out){
  if(!word(p,0x10,out.count)||out.count>256||!word(p,0xc,out.head))return false;
  uint32_t node=out.head,vt=0;
  for(unsigned i=0;i<out.count;++i){
   Unit& u=out.units[i];
   if(!node||node>=0x80000000u||!word(node,8,u.address)||!word(u.address,0,vt)||vt!=0x6F931934||
      !word(u.address,0xc,u.index)||!word(u.address,0x10,u.generation)||!word(node,4,node))return false;
  }
  if(node&&node<0x80000000u)return false;
  std::sort(out.units.begin(),out.units.begin()+out.count);
  for(unsigned i=1;i<out.count;++i)if(out.units[i].address==out.units[i-1].address)return false;
  uint32_t check=0;
  return word(p,0x10,check)&&check==out.count&&word(p,0xc,check)&&check==out.head;
 };
 List selected;
 if(!list(manager,selected))return {};
 uint16_t mask=0;
 if(selected.count)for(unsigned i=0;i<10;++i){
  const uint32_t off=0x14+i*0x14;uint32_t count=0;
  if(manager>UINT32_MAX-off-0x13||!word(manager,off+0x10,count)||count>256)return {};
  if(count!=selected.count)continue;
  List stored;if(!list(manager+off,stored))return {};
  if(stored.count==selected.count&&std::equal(selected.units.begin(),selected.units.begin()+selected.count,stored.units.begin()))mask|=uint16_t(1u<<i);
 }
 uint32_t check=0;
 if(!read(0x6FAB65F4,check)||check!=state||!word(state,0x28,check)||check!=slot||
    !word(state,0x58+(slot&0xffff)*4,check)||check!=player||!word(player,0x34,check)||check!=manager||
    !word(manager,0xc,check)||check!=selected.head||!word(manager,0x10,check)||check!=selected.count)return {};
 return {true,mask};
}
// One atomic word keeps the timestamp and mask coherent across the guest/UI
// boundary. Expiry also hides old map data if presentation stops or suspends.
inline std::atomic<uint64_t> observation{0};
inline void publish(Snapshot value,uint64_t now){observation.store((now<<10)|(value.valid?(value.mask&1023):0),std::memory_order_release);}
inline uint16_t current(uint64_t now){const auto value=observation.load(std::memory_order_acquire),born=value>>10;return now>=born&&now-born<=750?uint16_t(value&1023):0;}
}
