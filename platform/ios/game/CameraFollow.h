#pragma once
#include <atomic>
#include <cstdint>
#include <bit>
#include <cmath>
#include <algorithm>
namespace recomp {struct Ctx;}
namespace refrozen::ios {
enum class FollowMode : int { Absolute=0, Buffered=1 };
inline std::atomic<FollowMode> cameraFollowMode{FollowMode::Absolute};
inline std::atomic<int> cameraFollowHalfLifeMs{120};
// Persisted intent is published by UIKit; execution gates and targets are session-only.
// Guest calls stay on the original guest UI owner.
inline std::atomic<bool> cameraFollowEnabled{false},cameraFollowAvailable{false};
inline std::atomic<bool> cameraFollowFaulted{false};
inline std::atomic<bool> cameraFollowExploring{false};
inline std::atomic<uint64_t> cameraFollowSession{1};
enum class FollowManual : unsigned { Pan=1, Joystick=2 };
inline std::atomic<unsigned> cameraFollowManual{0};
inline std::atomic<uint64_t> cameraFollowEpoch{1};
// One coherent sample; UIKit never calls guest functions. Positive UIKit Y
// points down, opposite to the original world's positive Y.
inline std::atomic<uint64_t> cameraStickSample{0};
inline std::atomic<void(*)(recomp::Ctx&)> cameraFollowPump{nullptr};
inline void ResetCameraFollowSession(){cameraStickSample.store(0);cameraFollowAvailable.store(false);cameraFollowFaulted.store(false);cameraFollowManual.store(0);cameraFollowExploring.store(false);cameraFollowSession.fetch_add(1);cameraFollowEpoch.fetch_add(1);}
inline void ResetCameraFollow(){cameraFollowEnabled.store(false);ResetCameraFollowSession();}
inline void SetCameraFollowEnabled(bool enabled){cameraFollowEnabled.store(false);cameraFollowFaulted.store(false);cameraFollowExploring.store(false);cameraFollowEpoch.fetch_add(1);cameraFollowEnabled.store(enabled);}
inline void BeginCameraExploration(){if(cameraFollowEnabled.load()){cameraFollowExploring.store(true);cameraFollowEpoch.fetch_add(1);}}
inline void ResumeCameraFollow(){cameraFollowExploring.store(false);cameraFollowEpoch.fetch_add(1);}
inline void SetCameraFollowManual(FollowManual source,bool active){
 const unsigned bit=static_cast<unsigned>(source);
 const auto previous=active?cameraFollowManual.fetch_or(bit):cameraFollowManual.fetch_and(~bit);
 if(bool(previous&bit)!=active){if(active)BeginCameraExploration();cameraFollowEpoch.fetch_add(1);}
}
inline void SetCameraStick(float x,float y){
 if(!std::isfinite(x)||!std::isfinite(y)){x=0;y=0;}
 const float length=std::hypot(x,y);
 if(length<=.22f){x=0;y=0;}
 else {const float speed=(std::min(length,1.f)-.22f)/.78f;x=x/length*speed;y=y/length*speed;}
 cameraStickSample.store(uint64_t(std::bit_cast<uint32_t>(x))|(uint64_t(std::bit_cast<uint32_t>(y))<<32));
 SetCameraFollowManual(FollowManual::Joystick,x!=0||y!=0);
}
// Suspension may stop all guest input polls. Invalidate elapsed time on the
// publishing thread so the first resumed tick cannot consume the whole pause.
inline void SetCameraFollowAvailable(bool available){if(cameraFollowAvailable.exchange(available)&&!available)cameraFollowEpoch.fetch_add(1);}
void PumpCameraFollow(recomp::Ctx&);
void PumpCameraFollowAt(recomp::Ctx&,uint64_t monotonicMilliseconds);
}
