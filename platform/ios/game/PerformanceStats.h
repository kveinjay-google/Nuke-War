#pragma once
#include <cmath>
#include <algorithm>
#include <cstdint>
namespace refrozen::ios {
// FPS counts completed game presentations, not UIKit refresh callbacks.
// CPU is the app share of total active logical CPU capacity (0–100%).
struct PerformanceSample {bool valid=false;double fps=0,cpuPercent=0;};
class PerformanceStats {
  bool primed_=false;
  double time_=0,cpu_=0;
  uint64_t frames_=0;
 public:
  void reset(){primed_=false;}
  PerformanceSample sample(double now,uint64_t frames,double cpu,int processors=1){
    if(!std::isfinite(now)||!std::isfinite(cpu)||cpu<0||processors<=0){reset();return {};}
    PerformanceSample result;
    if(primed_&&now>time_&&frames>=frames_&&cpu>=cpu_)
      result={true,double(frames-frames_)/(now-time_),std::clamp(100*(cpu-cpu_)/(now-time_)/processors,0.,100.)};
    primed_=true;time_=now;frames_=frames;cpu_=cpu;
    return result;
  }
};
}
