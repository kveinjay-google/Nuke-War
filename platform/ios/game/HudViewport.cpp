#include "runtime/runtime.h"
#include "HudPresentation.h"
#include "PortraitLayout.h"
#include "ConsoleAspect.h"
#include <cstdio>
#include <bit>
#include <cstdlib>
#include "runtime/hle/current_graphics.h"
namespace {
#if defined(REFROZEN_IOS) || defined(__ANDROID__)
thread_local int drawableWidth=0,drawableHeight=0;
thread_local uint32_t consoleLayout=0,minimapLayout=0,minimapHostLayout=0,inventoryLayout=0,portraitLayout=0,portraitHostLayout=0,consoleUIRoot=0;
thread_local float consoleScale=1.f;
bool readLayoutWord(uint32_t address,uint32_t& value){
 char expression[32];
 std::snprintf(expression,sizeof(expression),"[0x%x]",address);
 return recomp::g_proc&&recomp::EvalGuestExpr(expression,&value);
}
void updateConsoleAspect(recomp::Ctx& c,uint32_t ui){
 const auto console=recomp::Rd32(ui+0x428);
 if(!console||drawableWidth<=0||drawableHeight<=0)return;
 const float scale=std::min(1.f,4.f*drawableHeight/(3.f*drawableWidth));
 // 6F2FF28C anchors this sibling to the same UI root; the minimap
 // attaches to its embedded CLayoutFrame at 6F2FF386/6F2FF3B9.
 const auto minimapHost=recomp::Rd32(ui+0x41c);
 const uint32_t map=recomp::Rd32(ui+0x3c0);
 const uint32_t minimap=map?map+0xb4:0;
 const uint32_t hostLayout=minimapHost?minimapHost+0xb4:0;
 // The inventory container is anchored by SetAbsPoint at 6F371615.
 const auto commandPanel=recomp::Rd32(ui+0x3c4);
 const auto inventory=commandPanel?recomp::Rd32(commandPanel+0x14c):0;
 // CPortraitButton is a separate render/input frame. Its constructor
 // attaches the embedded layout to the UI+424 host, outside SimpleConsole.
 const auto portraitButton=recomp::Rd32(ui+0x3f4);
 const auto portraitHost=recomp::Rd32(ui+0x424);
 const uint32_t portrait=portraitButton?portraitButton+0xb4:0;
 const uint32_t portraitHostFrame=portraitHost?portraitHost+0xb4:0;
 const bool sameConsole=consoleLayout==console&&minimapLayout==minimap&&minimapHostLayout==hostLayout&&inventoryLayout==inventory&&portraitLayout==portrait&&portraitHostLayout==portraitHostFrame&&consoleUIRoot==ui+0xb4;
 if(sameConsole&&consoleScale==scale)return;
 const bool wasScaled=sameConsole&&consoleScale!=1.f;
 consoleLayout=console;
 minimapLayout=minimap;
 minimapHostLayout=hostLayout;
 inventoryLayout=inventory;
 portraitLayout=portrait;
 portraitHostLayout=portraitHostFrame;
 consoleUIRoot=ui+0xb4;
 consoleScale=scale;
 if(scale==1.f&&!wasScaled)return;
 struct Restore {recomp::Ctx& context;recomp::Ctx saved;~Restore(){context=saved;}} restore{c,c};
 // Refresh the minimap host without changing the host itself: other
 // children (including top-bar artwork) use its full-width anchors.
 for(const auto root:{consoleLayout,minimapHostLayout,portraitHostLayout}){
  if(!root)continue;
  c=restore.saved;
  c.ecx=root;
  recomp::CallGuest(c,0x6f6067f0,{consoleUIRoot,1});
 }
 if(inventoryLayout){
  c=restore.saved;
  c.ecx=inventoryLayout;
  recomp::CallGuest(c,0x6f605cc0,{0});
 }
}
void readDrawableSize(recomp::gfx::Device&,int width,int height){
 drawableWidth=width;
 drawableHeight=height;
}
#endif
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
void f_6F6058F0_lifted(Ctx&);
void f_6F606770_lifted(Ctx&);
void f_6F606770(Ctx& c){
#if defined(REFROZEN_IOS) || defined(__ANDROID__)
 using namespace refrozen::ios::hud;
 const uint32_t caller=Rd32(c.esp);
 // Both CGrid callers derive x from resolved bounds, which already include
 // the console scale. Store the offset in authored units for later resolves.
 if(consoleScale!=1.f&&(caller==0x6f612520||caller==0x6f61276c)){
  const uint32_t parent=Rd32(c.esp+8);
  const auto ui=Rd32(0x6fab4f80);
  if(ui&&consoleUIRoot==ui+0xb4&&Rd32(ui+0x428)==consoleLayout&&
     (descendsFromConsole(readLayoutWord,parent,consoleLayout)||
      (inventoryLayout&&descendsFromConsole(readLayoutWord,parent,inventoryLayout)))){
   const uint32_t x=c.esp+16;
   const uint32_t authored=Rd32(x);
   const float offset=std::bit_cast<float>(authored);
   if(std::isfinite(offset)){
    struct Restore {uint32_t address,value;~Restore(){Wr32(address,value);}} restore{x,authored};
    Wr32(x,std::bit_cast<uint32_t>(offset/consoleScale));
    f_6F606770_lifted(c);
    return;
   }
  }
 }
#endif
 f_6F606770_lifted(c);
}
void f_6F6058F0(Ctx& c){
#if defined(REFROZEN_IOS) || defined(__ANDROID__)
 using namespace refrozen::ios::hud;
 const uint32_t layout=c.ecx;
 const auto ui=consoleScale!=1.f?Rd32(0x6fab4f80):0;
 // CUberToolTipWar3 embeds CLayoutFrame at +0 (constructor 6F365FA0).
 // Its font strings already measure in drawable coordinates. Scaling them
 // again after height caching changes wrapping and clips the final lines.
 // Keep the tooltip and its children in the text engine's measured units;
 // the console anchor still supplies the docked position.
 const auto tooltip=ui?Rd32(ui+0x1cc):0;
 if(tooltip&&descendsFromConsole(readLayoutWord,layout,tooltip)){
  f_6F6058F0_lifted(c);
  return;
 }

 if(ui&&consoleUIRoot==ui+0xb4&&Rd32(ui+0x428)==consoleLayout&&
    (descendsFromConsole(readLayoutWord,layout,consoleLayout)||
     (minimapLayout&&descendsFromConsole(readLayoutWord,layout,minimapLayout))||
     (portraitLayout&&descendsFromConsole(readLayoutWord,layout,portraitLayout))||
     (inventoryLayout&&descendsFromConsole(readLayoutWord,layout,inventoryLayout)))){
  struct Restore {
   std::array<std::pair<uint32_t,uint32_t>,10> words{};
   unsigned count=0;
   void write(uint32_t address,uint32_t old,float value){
    const auto bits=std::bit_cast<uint32_t>(value);
    if(bits==old)return;
    for(unsigned i=0;i<count;++i)if(words[i].first==address)return;
    words[count++]={address,old};
    Wr32(address,bits);
   }
   ~Restore(){while(count){const auto [p,v]=words[--count];Wr32(p,v);}}
  } restore;
  uint32_t width=0,height=0;
  const bool hasWidth=readLayoutWord(layout+layoutWidthOffset,width);
  // ConsoleUI.fdf's top slices all have height .032 and top-edge
  // anchors directly on SimpleConsole. The bottom slices use bottom anchors.
  const bool topArtwork=hasWidth&&readLayoutWord(layout+0x5c,height)&&
      std::bit_cast<float>(height)==.032f&&
      [&]{
       for(const unsigned anchor:{0u,2u}){
        uint32_t point=0,type=0,parent=0,target=0;
        if(readLayoutWord(layout+8+4*anchor,point)&&point&&point<=UINT32_MAX-15&&
           readLayoutWord(point,type)&&type==relativePointType&&
           readLayoutWord(point+4,parent)&&parent==consoleLayout&&
           readLayoutWord(point+8,target)&&target==anchor)return true;
       }
       return false;
      }();
  if(hasWidth&&!topArtwork){
   const auto value=std::bit_cast<float>(width);
   if(std::isfinite(value)&&value>0.f&&value<=.8f)
    restore.write(layout+layoutWidthOffset,width,value*consoleScale);
  }
  for(unsigned i=0;i<9;++i){
   uint32_t point=0,type=0,parent=0,anchor=0,x=0;
   if(!readLayoutWord(layout+8+4*i,point)||!point||point>UINT32_MAX-15||
      !readLayoutWord(point,type))continue;
   if(layout==inventoryLayout&&type==absolutePointType&&readLayoutWord(point+4,x)){
    const auto offset=std::bit_cast<float>(x);
    if(std::isfinite(offset))restore.write(point+4,x,consoleAnchorX(offset,0,consoleScale,true));
    continue;
   }
   if(type!=relativePointType||
      !readLayoutWord(point+4,parent)||!readLayoutWord(point+8,anchor)||anchor>8||
      !readLayoutWord(point+12,x))continue;
   const float offset=std::bit_cast<float>(x);
   if(topArtwork){
    // Undo the centered console inset so these pixels use the same edge
    // coordinates as the separately anchored buttons and resource labels.
    if(parent==consoleLayout&&std::isfinite(offset)&&(anchor==0||anchor==2)){
     const float inset=.4f*(1.f-consoleScale);
     restore.write(point+12,x,offset+(anchor==0?-inset:inset));
    }
    continue;
   }
   if(std::isfinite(offset))
    restore.write(point+12,x,consoleAnchorX(offset,anchor,consoleScale,parent==consoleUIRoot||
      (layout==minimapLayout&&parent==minimapHostLayout)||
      (layout==portraitLayout&&parent==portraitHostLayout)));
  }
  f_6F6058F0_lifted(c);
  return;
 }
#endif
 f_6F6058F0_lifted(c);
}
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
 bool extendWorld=refrozen::ios::hud::requested.load();
#if defined(REFROZEN_IOS) || defined(__ANDROID__)
 if(valid&&!extendWorld&&Rd32(ui+0x428)){
  // The centered 4:3 console leaves both sides free on wider drawables.
  // Render terrain there using the same native viewport as hidden HUD mode.
  drawableWidth=drawableHeight=0;
  hle::VisitCurrentGLDevice(readDrawableSize);
  extendWorld=drawableHeight>0&&3.*drawableWidth>4.*drawableHeight;
 }
#endif
 const bool expanded=valid&&extendWorld&&Rd32(ui+0x3c8)&&Rd32(ui+0x3fc);
 if(expanded){
  if(expandedFrame!=frame){expandedFrame=frame;originalBottom=Rd32(frame+0xf8);normalBottom=restore.value;}
  Wr32(rectangle,0);Wr32(frame+0xf8,0);
 }else if(expandedFrame==frame){Wr32(frame+0xf8,originalBottom);Wr32(rectangle,normalBottom);expandedFrame=0;}
 refrozen::ios::hud::nativeExpanded.store(false);
 if(expanded)refrozen::ios::hud::normalWorldBottom.store(std::bit_cast<float>(normalBottom));
 struct Preparing {bool previous;~Preparing(){refrozen::ios::hud::preparingViewport=previous;}} preparing{refrozen::ios::hud::preparingViewport};
 refrozen::ios::hud::preparingViewport=expanded;
 refrozen::ios::hud::consoleTop.store(1.-(refrozen::ios::hud::normalWorldBottom.load()+.04)/.6);
 report("update-enter",frame,rectangle);
 f_6F39C090_lifted(c);
 refrozen::ios::hud::nativeExpanded.store(expanded);
 report("update-return",frame);
}
void f_6F6081C0(Ctx& c){
 const uint32_t frame=c.ecx;
 const auto owner=Rd32(0x6fab4f80);
 if(owner&&Rd32(owner+0x3bc)==frame){
#if defined(REFROZEN_IOS) || defined(__ANDROID__)
  drawableWidth=drawableHeight=0;
  hle::VisitCurrentGLDevice(readDrawableSize);
  updateConsoleAspect(c,owner);
  refrozen::ios::portraits::apply(c,drawableWidth,drawableHeight);
#else
  refrozen::ios::portraits::apply(c);
#endif
 }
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
