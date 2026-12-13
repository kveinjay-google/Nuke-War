#pragma once
#include <algorithm>
#include <cmath>
namespace refrozen::ios {
// Called by the existing main-thread wake timer. Constant storage, including
// during long matches; invalid samples must not disturb the next deadline.
class DisplaySampleClock {
 public:
  bool take(double now) {
    if(!std::isfinite(now)||now<0)return false;
    if(last_>=0&&now>=last_&&now-last_<10.)return false;
    last_=now;
    return true;
  }
 private:
  double last_=-1;
};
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
