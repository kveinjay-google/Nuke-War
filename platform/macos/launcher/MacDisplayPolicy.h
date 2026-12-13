#pragma once
#include <charconv>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <string_view>

namespace refrozen::mac {
struct RenderSize { int width=0,height=0; };
// Render dimensions, never a request to change the physical monitor's mode.
inline bool parseResolution(std::string_view text,RenderSize& result) {
  const auto split=text.find('x');
  if(split==std::string_view::npos)return false;
  int w=0,h=0;
  auto a=std::from_chars(text.data(),text.data()+split,w);
  auto b=std::from_chars(text.data()+split+1,text.data()+text.size(),h);
  if(a.ec!=std::errc{}||a.ptr!=text.data()+split||b.ec!=std::errc{}||b.ptr!=text.data()+text.size())return false;
  if(w<640||h<480||w>8192||h>8192||int64_t(w)*h>40000000)return false;
  result={w,h};return true;
}
inline RenderSize scaleResolution(RenderSize native,int percent) {
  if(native.width<640||native.height<480||native.width>8192||native.height>8192)native={1280,720};
  const double factor=std::min(1.,std::max({percent/100.,640./native.width,480./native.height}));
  return {int(std::lround(native.width*factor)),int(std::lround(native.height*factor))};
}
inline bool validResolution(std::string_view text) {
  RenderSize size;return text=="auto"||text=="game"||parseResolution(text,size);
}
}
