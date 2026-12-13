#include "runtime/runtime.h"
#if defined(REFROZEN_IOS)
#include "runtime/hle/current_graphics.h"
#endif
#include "CommandPopup.h"
#include "HudPresentation.h"
#include <cstdio>
#include <cstdlib>
namespace recomp::gen {
#if defined(REFROZEN_IOS)
namespace {
// The current-context visitor is synchronous and uses a plain function pointer.
thread_local double pixelAspectScale=1.;
void readPixelAspect(gfx::Device&,int width,int height){
 // Convert the guest's fixed .8 x .6 layout units to the framebuffer's scale.
 pixelAspectScale=width>0&&height>0?(double(width)*3)/(double(height)*4):1.;
}
}
#endif
void f_6F4E6C80_lifted(Ctx&);
void f_6F4E6C80(Ctx& c){
 const uint32_t rectangle=Rd32(c.esp+4),camera=c.ecx;
 const auto ui=Rd32(0x6fab4f80);
 const uint32_t frame=ui?Rd32(ui+0x3bc):0;
 const bool world=frame&&(rectangle==frame+0x12c||
  (rectangle==0x6face6b4&&camera==Rd32(frame+0x140)));
 const bool expand=world&&
  (refrozen::ios::hud::nativeExpanded.load()||refrozen::ios::hud::preparingViewport);
 if(std::getenv("REFROZEN_VIEWPORT_DIAGNOSTIC")&&ui){
  static unsigned reports=0;if((refrozen::ios::hud::nativeExpanded.load()||refrozen::ios::hud::preparingViewport)&&reports++<12)std::fprintf(stderr,"native-camera: camera=%08x rect=%08x worldrect=%08x world=%d expand=%d oldBottom=%g fov=%g\n",camera,rectangle,Rd32(ui+0x3bc)+0x12c,world,expand,refrozen::ios::hud::normalWorldBottom.load(),double(std::bit_cast<float>(Rd32(camera+0x114))));
 }
 double scale=1.;
#if defined(REFROZEN_IOS)
 if(world&&hle::VisitCurrentGLDevice(readPixelAspect))scale=pixelAspectScale;
#endif
 {
  // This routine reads the input rectangle only to build its projection.
  // The viewport itself remains in guest UI units for drawing and picking.
  struct Restore {
   uint32_t lens,right;
   uint32_t originalFov=0,originalRight=0;
   bool fovChanged=false,rightChanged=false;
   ~Restore(){
    if(fovChanged)Wr32(lens,originalFov);
    if(rightChanged)Wr32(right,originalRight);
   }
  } restore{camera+0x114,rectangle+12};
  if(expand||scale!=1.){
   auto number=[](uint32_t p){return double(std::bit_cast<float>(Rd32(p)));};
   const double left=number(rectangle+4),top=number(rectangle+8);
   const double width=number(rectangle+12)-left,height=top-number(rectangle);
   restore.originalFov=Rd32(restore.lens);
   double angle=std::bit_cast<float>(restore.originalFov);
   if(expand)angle=refrozen::ios::hud::expandedFov(angle,width,
     top-refrozen::ios::hud::normalWorldBottom.load(),height);
   if(scale!=1.&&std::isfinite(width)&&std::isfinite(height)&&
      width>0&&height>0&&std::isfinite(angle)&&angle>0.){
    const double legacyAspect=width/height;
    const float projectionRight=float(left+width*scale);
    const double aspect=(projectionRight-left)/height;
    // The original builder divides the diagonal angle by sqrt(1+aspect²).
    // Keep its vertical angle while giving horizontal and vertical offsets
    // the same pixel scale at any aspect ratio.
    restore.originalRight=Rd32(restore.right);
    restore.rightChanged=true;
    Wr32(restore.right,std::bit_cast<uint32_t>(projectionRight));
    angle*=std::hypot(1.,aspect)/std::hypot(1.,legacyAspect);
    if(std::getenv("REFROZEN_VIEWPORT_DIAGNOSTIC")){
     static unsigned reports=0;
     if(reports++<8)std::fprintf(stderr,
       "ios-world-aspect: legacy=%.6f projection=%.6f scale=%.6f expanded=%d\n",
       legacyAspect,aspect,scale,expand);
    }
   }
   const auto adjusted=std::bit_cast<uint32_t>(float(angle));
   restore.fovChanged=adjusted!=restore.originalFov;
   if(restore.fovChanged)Wr32(restore.lens,adjusted);
  }
  f_6F4E6C80_lifted(c);
 }
 // Observe only after successful original camera setup. No guest calls,
 // register changes, allocation of guest memory or replacement game logic.
 refrozen::ios::popup::cameraUpdated(rectangle);
}
}
