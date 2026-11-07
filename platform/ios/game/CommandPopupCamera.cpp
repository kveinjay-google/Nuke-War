#include "runtime/runtime.h"
#include "CommandPopup.h"
#include "HudPresentation.h"
#include <cstdio>
#include <cstdlib>
namespace recomp::gen {
void f_6F4E6C80_lifted(Ctx&);
void f_6F4E6C80(Ctx& c){
 const uint32_t rectangle=Rd32(c.esp+4),camera=c.ecx;
 const auto ui=Rd32(0x6fab4f80);
 const uint32_t frame=ui?Rd32(ui+0x3bc):0;
 const bool world=frame&&(rectangle==frame+0x12c||
  (rectangle==0x6face6b4&&camera==Rd32(frame+0x140)));
 const bool expand=world&&refrozen::ios::hud::requested.load()&&
  (refrozen::ios::hud::nativeExpanded.load()||refrozen::ios::hud::preparingViewport);
 if(std::getenv("REFROZEN_VIEWPORT_DIAGNOSTIC")&&ui){
  static unsigned reports=0;if((refrozen::ios::hud::nativeExpanded.load()||refrozen::ios::hud::preparingViewport)&&reports++<12)std::fprintf(stderr,"native-camera: camera=%08x rect=%08x worldrect=%08x world=%d expand=%d oldBottom=%g fov=%g\n",camera,rectangle,Rd32(ui+0x3bc)+0x12c,world,expand,refrozen::ios::hud::normalWorldBottom.load(),double(std::bit_cast<float>(Rd32(camera+0x114))));
 }
 const uint32_t fov=expand?Rd32(camera+0x114):0;
 struct Restore {uint32_t camera,fov;bool active;~Restore(){if(active)Wr32(camera+0x114,fov);}} restore{camera,fov,expand};
 if(expand){
  auto number=[](uint32_t p){return double(std::bit_cast<float>(Rd32(p)));};
  const double top=number(rectangle+8),width=number(rectangle+12)-number(rectangle+4);
  const double adjusted=refrozen::ios::hud::expandedFov(std::bit_cast<float>(fov),width,
    top-refrozen::ios::hud::normalWorldBottom.load(),top-number(rectangle));
  Wr32(camera+0x114,std::bit_cast<uint32_t>(float(adjusted)));
 }
 f_6F4E6C80_lifted(c);
 // Observe only after successful original camera setup. No guest calls,
 // register changes, allocation of guest memory or replacement game logic.
 refrozen::ios::popup::cameraUpdated(rectangle);
}
}
