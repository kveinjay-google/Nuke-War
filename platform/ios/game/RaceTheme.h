#pragma once
#include <cstdint>
namespace refrozen::ios {
// TFT 1.26a: GetLocalPlayer(6F3BBB60), player lookup(6F3A1650),
// GetPlayerRace(6F3C9620). Read-only; no guest execution on UIKit.
template<class Read> int localPlayerTheme(Read read) {
  uint32_t state=0, slots=0, player=0, race=0;
  if(!read(0x6FAB65F4,state)||!state||state>0xfffffd00u) return -1;
  if(!read(state+0x28,slots)) return -1;
  const uint32_t slot=slots&0xffff;
  if(slot>=16||!read(state+0x58+slot*4,player)||!player||player>0xfffffd9fu) return -1;
  if(!read(player+0x260,race)||race<1||race>4) return -1;
  uint32_t check=0;
  if(!read(0x6FAB65F4,check)||check!=state) return -1;
  return int(race)-1;
}
inline int effectiveRaceTheme(bool automatic,int detected,int manual) {
  const int selected=automatic?detected:manual;
  return selected>=0&&selected<4?selected:0;
}
}
