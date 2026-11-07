#include "runtime/runtime.h"
#include "HudPresentation.h"
#include "PortraitLayout.h"
#include <cstdio>
#include <bit>
#include <cstdlib>
#include "runtime/hle/current_graphics.h"
namespace {
bool diagnostic(){static const bool on=std::getenv("REFROZEN_VIEWPORT_DIAGNOSTIC")!=nullptr;return on;}
void report(const char* phase,uint32_t frame,uint32_t rectangle=0){
 if(!diagnostic())return;
 const auto ui=recomp::Rd32(0x6fab4f80);
 if(!ui||recomp::Rd32(ui+0x3bc)!=frame)return;
 static unsigned records=0;if(records++>40)return;
 auto rect=[&](uint32_t address){std::fprintf(stderr," [%g,%g,%g,%g]",std::bit_cast<float>(recomp::Rd32(address)),std::bit_cast<float>(recomp::Rd32(address+4)),std::bit_cast<float>(recomp::Rd32(address+8)),std::bit_cast<float>(recomp::Rd32(address+12)));};
 std::fprintf(stderr,"native-viewport: %s world=%08x layout",phase,frame);rect(frame+0xf8);
 std::fprintf(stderr," clip");rect(frame+0x12c);
 if(rectangle){std::fprintf(stderr," argument=%08x",rectangle);rect(rectangle);}
 std::fprintf(stderr,"\n");
}
}
namespace recomp::gen {
void f_6F39C090_lifted(Ctx&);
void f_6F6081C0_lifted(Ctx&);
void f_6F39C090(Ctx& c){
 const uint32_t frame=c.ecx;
 const uint32_t ui=Rd32(0x6fab4f80);
 const bool world=ui&&Rd32(ui+0x3bc)==frame;
 if(!world){f_6F39C090_lifted(c);return;}
 const uint32_t rectangle=Rd32(c.esp+12);
 // Only the guest presentation owner enters this boundary. Retain the
 // original shared parent rectangle and restore it even on guest unwind.
 if(!rectangle||rectangle>UINT32_MAX-15){refrozen::ios::hud::nativeExpanded=false;f_6F39C090_lifted(c);return;}
 struct Restore {uint32_t p,value;~Restore(){Wr32(p,value);}} restore{rectangle,Rd32(rectangle)};
 static uint32_t expandedFrame=0,originalBottom=0,normalBottom=0;
 auto value=[](uint32_t p){return std::bit_cast<float>(Rd32(p));};
 const bool valid=rectangle&&rectangle<=UINT32_MAX-15&&
   std::isfinite(value(rectangle))&&std::isfinite(value(rectangle+4))&&
   std::isfinite(value(rectangle+8))&&std::isfinite(value(rectangle+12))&&
   value(rectangle)>=0&&value(rectangle)<value(rectangle+8)&&value(rectangle+8)<=.6f&&
   value(rectangle+4)>=0&&value(rectangle+4)<value(rectangle+12)&&value(rectangle+12)<=.8f;
 const bool hidden=valid&&refrozen::ios::hud::requested.load()&&Rd32(ui+0x3c8)&&Rd32(ui+0x3fc);
 if(hidden){
  if(expandedFrame!=frame){expandedFrame=frame;originalBottom=Rd32(frame+0xf8);normalBottom=restore.value;}
  Wr32(rectangle,0);Wr32(frame+0xf8,0);
 }else if(expandedFrame==frame){Wr32(frame+0xf8,originalBottom);Wr32(rectangle,normalBottom);expandedFrame=0;}
 refrozen::ios::hud::nativeExpanded.store(false);
 if(hidden)refrozen::ios::hud::normalWorldBottom.store(std::bit_cast<float>(normalBottom));
 struct Preparing {bool previous;~Preparing(){refrozen::ios::hud::preparingViewport=previous;}} preparing{refrozen::ios::hud::preparingViewport};
 refrozen::ios::hud::preparingViewport=hidden;
 refrozen::ios::hud::consoleTop.store(1.-(refrozen::ios::hud::normalWorldBottom.load()+.04)/.6);
 report("update-enter",frame,rectangle);
 f_6F39C090_lifted(c);
 refrozen::ios::hud::nativeExpanded.store(hidden);
 report("update-return",frame);
}
void f_6F6081C0(Ctx& c){
 const uint32_t frame=c.ecx;
 const auto owner=Rd32(0x6fab4f80);
 if(owner&&Rd32(owner+0x3bc)==frame)refrozen::ios::portraits::apply(c);
 report("render-enter",frame);
 f_6F6081C0_lifted(c);
 report("render-return",frame);
 const auto ui=Rd32(0x6fab4f80);
 // Original world renderer has finished, console/portraits have not drawn yet.
 // This is a same-size GPU snapshot, never a cropped or enlarged world image.
 if(ui&&Rd32(ui+0x3bc)==frame&&refrozen::ios::hud::compositor.load())
  recomp::hle::VisitCurrentGLDevice(refrozen::ios::hud::captureWorld);
}
}
