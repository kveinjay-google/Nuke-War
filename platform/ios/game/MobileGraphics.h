#pragma once
#include "DisplayPolicy.h"
#include <cmath>
#include <vector>

namespace recomp { struct GameConfig; }
namespace refrozen::ios::graphics {
// These are linear dimensions: 80% and 60% render about 64% and 36% as
// many pixels. This does not promise the same reduction in total frame time.
inline bool validPercent(int percent) { return percent>=50&&percent<=100&&percent%10==0; }
inline DisplaySize scaled(DisplaySize native,int percent) {
  native=landscapeDisplay(native.width,native.height);
  if(native.width<640||native.height<480)native={1280,720};
  if(!validPercent(percent))percent=100;
  const double scale=std::min(1.,std::max({percent/100.,640./native.width,480./native.height}));
  return {int(std::lround(native.width*scale)),int(std::lround(native.height*scale))};
}
inline std::vector<DisplaySize> sizes(DisplaySize native) {
  std::vector<DisplaySize> result;
  for(int percent:{100,90,80,70,60,50}){
    auto s=scaled(native,percent);
    if(result.empty()||result.back().width!=s.width||result.back().height!=s.height)result.push_back(s);
  }
  return result;
}
// Installed by the native entry before Config; absent on ordinary host tests
// and Android. No UIKit/Foundation dependency in the generated game's TU.
inline void (*configure)(recomp::GameConfig&,DisplaySize)=nullptr;
}
