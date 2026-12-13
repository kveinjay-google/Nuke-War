#include "PortraitLayout.h"
#include "HudPresentation.h"
#include "runtime/runtime.h"
#include <cstdio>
#if defined(__APPLE__)
#include <TargetConditionals.h>
#include <cstdlib>
#endif
namespace refrozen::ios::portraits {
namespace {
bool read(uint32_t p,uint32_t& v){char expression[32];std::snprintf(expression,sizeof(expression),"[0x%x]",p);return recomp::g_proc&&recomp::EvalGuestExpr(expression,&v);}
struct Original {
 uint32_t object=0;
 Point center{};
 bool moved=false;
 float width=0,lastWidth=0;
};
struct RestoreContext {
 recomp::Ctx& context;
 recomp::Ctx saved;
 ~RestoreContext(){context=saved;}
};
std::array<Original,count> originals;
uint32_t session=0;
}
// Guest graphics owner only. UIKit publishes targets and never accesses guest
// pointers. Use the original layout API so drawing, health bars and hit testing
// share the same native rectangle; no framebuffer surrogate is involved.
void apply(recomp::Ctx& c,int width,int height){
 const double horizontalScale=width>0&&height>0?4.*height/(3.*width):1.;
 auto state=sample(read,now());
 if(session!=state.ui){originals={};session=state.ui;}
 if(!state.ui)return;
#if defined(__APPLE__) && !TARGET_OS_IPHONE
 // Explicit local diagnostic, never enabled in the iOS App. It exercises the
 // same native anchor path when UIKit is unavailable on the Mac baseline.
 if(const char* test=std::getenv("REFROZEN_PORTRAIT_TEST")){
  unsigned slot=0;double x=0,y=0;static uint64_t start=0;static unsigned records=0;
  if(std::sscanf(test,"%u,%lf,%lf",&slot,&x,&y)==3&&slot<count&&state.frames[slot].object){
   if(!start){start=now();setTarget(slot,Point{x,y});}
   if(++records<=3||records%120==0){
    const auto r=state.frames[slot].rect;
    std::fprintf(stderr,"portrait-test: ms=%llu ui=%08x slot=%u object=%08x rect=%g,%g,%g,%g\n",static_cast<unsigned long long>(now()-start),state.ui,slot,state.frames[slot].object,r.left,r.top,r.right,r.bottom);
   }
  }
 }
#endif
 const auto desired=savedTargets();
 for(unsigned i=0;i<count;++i){
  const auto frame=state.frames[i];if(!frame.object)continue;
  auto& original=originals[i];
  if(original.object!=frame.object)original={frame.object,center(frame.rect),false};
  // SetWidth updates the native layout, so the portrait, its children and
  // the normal button hit test share the resolved rectangle.
  if(width>0&&height>0){
   uint32_t bits=0;
   if(read(frame.object+0x58,bits)){
    const float authored=std::bit_cast<float>(bits);
    if(std::isfinite(authored)&&authored>0&&authored<=.2f){
     if(authored!=original.lastWidth)original.width=authored;
     const float adjusted=float(original.width*horizontalScale);
     if(adjusted!=authored){
      RestoreContext restore{c,c};
      c.ecx=frame.object;
      recomp::CallGuest(c,0x6F605D90,{std::bit_cast<uint32_t>(adjusted)});
     }
     original.lastWidth=adjusted;
    }
   }
  }
  if(!desired[i]&&!original.moved)continue;
  // Revalidate persisted centers against this device's current native size.
  // A layout saved on a wider display cannot strand the hit area offscreen.
  const auto layout=hud::current();
  auto placement=placeCenter(desired[i].value_or(original.center),frame.rect,
   {.01,.065,.99,std::clamp(hud::consoleTop.load(),.5,.95)},layout.sidebar?layout.sidebarBounds:layout.active?layout.mapDestination:Rect{});
  if(!placement)continue;
  const auto target=*placement;
  const auto actual=center(frame.rect);
  if(std::abs(actual.x-target.x)<.0001&&std::abs(actual.y-target.y)<.0001){original.moved=bool(desired[i]);continue;}
  RestoreContext restore{c,c};
  c.ecx=frame.object;recomp::CallGuest(c,0x6F606160,{});
  c.ecx=frame.object;recomp::CallGuest(c,0x6F606770,{4,state.ui+0xb4,0,
   std::bit_cast<uint32_t>(float(target.x*.8)),std::bit_cast<uint32_t>(float(-target.y*.6)),1});
  original.moved=bool(desired[i]);
 }
}
}
