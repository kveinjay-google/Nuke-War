#pragma once

#include <array>
#include <bit>
#include <cmath>
#include <cstdint>

namespace refrozen::ios::hud {

// TFT 1.26a CLayoutFrame stores nine anchor pointers at +8. The
// relative point constructor (6F629490) supplies this vtable and stores
// the parent, parent anchor index and horizontal offset at +4/+8/+C.
inline constexpr uint32_t absolutePointType = 0x6f970758;
inline constexpr uint32_t relativePointType = 0x6f97076c;
inline constexpr uint32_t layoutWidthOffset = 0x58;

template<class Read>
bool descendsFromConsole(Read read, uint32_t frame, uint32_t console) {
 std::array<uint32_t,64> queue{};
 unsigned size=1;
 queue[0]=frame;
 for(unsigned head=0;head<size;++head){
  const auto layout=queue[head];
  if(layout==console)return true;
  if(!layout||layout>UINT32_MAX-layoutWidthOffset-3)continue;
  for(unsigned i=0;i<9;++i){
   uint32_t point=0,type=0,parent=0;
   if(!read(layout+8+4*i,point)||!point||point>UINT32_MAX-15||
      !read(point,type)||type!=relativePointType||
      !read(point+4,parent)||!parent)continue;
   if(parent==console)return true;
   bool visited=false;
   for(unsigned n=0;n<size;++n)if(queue[n]==parent){visited=true;break;}
   if(!visited&&size<queue.size())queue[size++]=parent;
  }
 }
 return false;
}

// The console is pinned to the stock full-width UI root. Its two outside
// anchors need opposite insets. Descendants already inherit that inset
// from their parent, so their local offsets are only scaled.
inline float consoleAnchorX(float x,unsigned anchor,float scale,bool rootAnchor){
 const float inset=rootAnchor?.4f*(1.f-scale):0.f;
 const unsigned column=anchor%3;
 return x*scale+(column==0?inset:column==2?-inset:0.f);
}
}
