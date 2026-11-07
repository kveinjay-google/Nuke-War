#pragma once
#include <algorithm>
namespace refrozen::ios {
inline bool keepDisplayAwake(bool installed,bool active) {return installed&&active;}
// No application thermal frame cap. Zero disables the runtime presentation
// pacer for every NSProcessInfo thermal state; iOS and display sync govern it.
inline int thermalFrameLimit(long /*state*/) { return 0; }
struct DisplaySize { int width, height; };
// UIKit may report the pre-window portrait orientation during startup. The
// game is landscape-only. Reject bad dimensions instead of allocating blindly.
inline DisplaySize landscapeDisplay(int width, int height) {
  if(width<320||height<320||width>8192||height>8192)return {1280,720};
  return {std::max(width,height),std::min(width,height)};
}
}
