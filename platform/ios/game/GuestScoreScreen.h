#pragma once
#include <cstdint>

namespace refrozen::ios {
template<class Read>
bool guestScoreScreenActive(const Read& read) {
  // TFT 1.26a: 6F593390 reads the screen controller singleton.
  // 6F5934F0 installs screen 12 and its factory result at +0x180/+0x184.
  // Require the CScoreScreen vtable from 6F5A9B45 as well as the screen ID.
  uint32_t controller=0, screen=0, object=0, vtable=0;
  return read(0x6faccc44,controller)&&controller&&controller<=UINT32_MAX-0x187&&
         read(controller+0x180,screen)&&screen==12&&
         read(controller+0x184,object)&&object&&
         read(object,vtable)&&vtable==0x6f96748c;
}
}
