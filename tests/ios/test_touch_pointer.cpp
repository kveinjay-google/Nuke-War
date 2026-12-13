#include "runtime/hle/touch_pointer.h"
#include "runtime/gfx/device.h"
#include <cstdio>
#include <cstdlib>
// Geometry test links production device.cpp; no GPU is created.
namespace recomp::gfx {
std::unique_ptr<Device> CreateGpuDevice(SDL_Window*) { return nullptr; }
}
using recomp::hle::TouchScreenPoint;
void Expect(bool ok, const char* label) {
  if (!ok) { std::fprintf(stderr, "FAIL %s\n", label); std::exit(1); }
}
void Position(int sw, int sh, float hx, float hy, int ox, int oy,
              bool clip, int l, int t, int r, int b, int ex, int ey, const char* label) {
  int cx, cy;
  recomp::gfx::FramePoint(800, 600, sw, sh, hx, hy, &cx, &cy);
  auto p = TouchScreenPoint(cx, cy, ox, oy, clip, l, t, r, b);
  Expect(p.x == ex && p.y == ey, label);
}
int main() {
  using recomp::hle::UseAbsoluteTouch;
  Expect(UseAbsoluteTouch(true, true), "iOS synthesized touch takes absolute route");
  Expect(!UseAbsoluteTouch(true, false), "iOS external mouse retains relative route");
  Expect(!UseAbsoluteTouch(false, true), "desktop synthesized mouse route unchanged");
  Position(800,600,400,300,0,0,false,0,0,0,0,400,300,"native center");
  Position(800,600,100,200,37,53,false,0,0,0,0,137,253,"window origin once");
  // SDL events/window dimensions are points, not drawable pixels (e.g. 2x Retina).
  Position(400,300,200,150,0,0,false,0,0,0,0,400,300,"Retina logical points center");
  Position(1200,600,0,300,37,53,false,0,0,0,0,37,353,"pillarbox left edge");
  Position(1200,600,1199,300,37,53,false,0,0,0,0,836,353,"pillarbox right edge");
  Position(800,1000,400,0,0,0,false,0,0,0,0,400,0,"letterbox top edge");
  Position(800,1000,400,999,0,0,false,0,0,0,0,400,599,"letterbox bottom edge");
  Position(800,600,0,0,37,53,true,100,120,500,450,100,120,"clip left top screen coords");
  Position(800,600,799,599,37,53,true,100,120,500,450,499,449,"clip exclusive right bottom");
  Position(800,600,400,300,37,53,true,100,120,500,450,437,353,"clip interior touch target");
  Position(800,600,799,599,0,0,true,50,60,50,60,50,60,"degenerate clip deterministic");
  // iPad Air presets are smaller framebuffers presented into the same
  // 1180x820 UIKit area. Coordinates must enter that framebuffer exactly once.
  for(auto size:{std::pair{2360,1640},std::pair{1888,1312},std::pair{1416,984}}){
    int x=0,y=0;
    recomp::gfx::FramePoint(size.first,size.second,1180,820,590,410,&x,&y);
    Expect(x==size.first/2&&y==size.second/2,"preset center uses actual framebuffer");
    recomp::gfx::FramePoint(size.first,size.second,1180,820,295,205,&x,&y);
    Expect(x==size.first/4&&y==size.second/4,"preset quarter target remains aligned");
    recomp::gfx::FramePoint(size.first,size.second,1180,820,1180,820,&x,&y);
    Expect(x==size.first-1&&y==size.second-1,"preset edge clamps in guest pixels");
    auto r=recomp::gfx::FitRect(size.first,size.second,2360,1640);
    Expect(r.left==0&&r.top==0&&r.right==2360&&r.bottom==1640,"preset fills native landscape");
  }
  int x=0,y=0;
  recomp::gfx::FramePoint(2237,1032,932,430,466,215,&x,&y);
  Expect(x==1118&&y==516,"rounded phone preset center stays aligned");
  std::puts("PASS touch absolute route/origin/Retina/black-bars/clip; physical mouse unchanged");
}
