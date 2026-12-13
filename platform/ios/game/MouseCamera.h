#pragma once
#include "CameraFollow.h"
#include "runtime/hle/native_runtime_options.h"
namespace refrozen::ios {
// Only the HLE physical-input path calls this, after clipping/scaling/inversion.
// Guest SetCursorPos and native touch/HUD events never request exploration.
inline bool physicalCameraIntent(int x,int y,int w,int h,bool focused,bool arrow){
 if(!focused||w<=1||h<=1)return false;
 if(arrow)return true;
 if(x<0||y<0||x>=w||y>=h)return false;
 return x<=1||y<=1||x>=w-2||y>=h-2;
}
inline void applyPhysicalCameraIntent(int x,int y,int w,int h,bool focused,bool arrow){
 if(cameraFollowAvailable.load()&&cameraFollowEnabled.load()&&!cameraFollowExploring.load()&&physicalCameraIntent(x,y,w,h,focused,arrow))BeginCameraExploration();
}
inline void installPhysicalCameraWatch(){
 recomp::hle::nativePhysicalCameraObserver.store(applyPhysicalCameraIntent);
}
}
