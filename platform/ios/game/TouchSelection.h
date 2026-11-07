#pragma once
#include <cstdint>
namespace refrozen::ios {
template<class Read> bool normalSelectionMode(Read read) {
  // TFT 1.26a CGameUI constructor stores a CSelectMode pointer at +214;
  // 6F2FB7E0 switches the active mode at +1B4. Never call these on UIKit.
  uint32_t ui=0,active=0,normal=0,check=0;
  if(!read(0x6FAB4F80,ui)||!ui||ui>0xfffffde8u)return false;
  if(!read(ui+0x1b4,active)||!active||!read(ui+0x214,normal)||!normal||active!=normal)return false;
  if(!read(0x6FAB4F80,check)||check!=ui)return false;
  if(!read(ui+0x1b4,check)||check!=active||!read(ui+0x214,check)||check!=normal)return false;
  return true;
}
// TFT 1.26a GroupEnumUnitsSelected(6F3CE590): player+34 is the
// selection object; 6F421A80 copies selection+10 elements. Read-only.
template<class Read> int localSelectionCount(Read read) {
  uint32_t state=0,slot=0,player=0,selection=0,count=0,check=0;
  if(!read(0x6FAB65F4,state)||!state||state>0xfffffd00u||!read(state+0x28,slot))return -1;
  slot&=0xffff;
  if(slot>=16||!read(state+0x58+slot*4,player)||!player||player>0xffffffc8u)return -1;
  if(!read(player+0x34,selection)||!selection||selection>0xffffffecu)return -1;
  if(!read(selection+0x10,count)||count>256)return -1;
  if(!read(0x6FAB65F4,check)||check!=state||!read(player+0x34,check)||check!=selection)return -1;
  return static_cast<int>(count);
}
}
