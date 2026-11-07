#include "runtime/runtime.h"
#include "runtime/hle/native_touch_dispatch.h"
#include "TouchContext.h"
#include "TouchSelection.h"
#include "CommandPopup.h"
#include "WorkerTask.h"
#include <atomic>
#include <cstdio>
#include <cstdlib>

// Contextual native taps at the pinned 1.26a normal object-event boundary.
// Original handlers retain qualification, command dispatch and guest SEH.
namespace {
bool traceEnabled() {
  static const bool enabled = [] {
    const char* value = std::getenv("REFROZEN_TRACE_TOUCH_TARGET");
    return value && value[0] == '1' && value[1] == '\0';
  }();
  return enabled;
}
struct RawFrame {
  RawFrame* previous;
  uint64_t token;
  uint32_t button, x, y;
  uint32_t event = 0;
  bool translated = false;
  uint32_t target = 0, viewport = 0;
  bool picked = false, consumed = false;
  refrozen::ios::WorkerSelection workers{};
  uint32_t buildOrder=0;
  bool acceptedTask=false;
};
thread_local RawFrame* current = nullptr;
std::atomic<unsigned> rows{0};
bool readGuest(uint32_t a,uint32_t& v) {
  if(!a||a>0xfffffffcu)return false;
  char e[32];std::snprintf(e,sizeof(e),"[0x%x]",a);
  return recomp::EvalGuestExpr(e,&v);
}
// The original command constructors validate abilities/targets before calling
// these serializers. Never infer acceptance from the picker's consumed result.
bool workerPacket(RawFrame* frame,uint32_t packet,uint32_t expected) {
  if(!frame||!frame->workers.count||!packet||packet>0xffffffc8u)return false;
  uint32_t opcode,flags,order;
  if(!readGuest(packet+0x14,opcode)||(opcode&0xff)!=expected||
     !readGuest(packet+0x18,flags)||(flags&1)||!readGuest(packet+0x1c,order))return false;
  if(frame->buildOrder)return frame->buildOrder==order;
  if((order!=0xd0003&&order!=0xd0032&&order!=0xd0038)||expected==0x11||!frame->picked||!frame->target||frame->target>0xffffffa0u)return false;
  uint32_t index,generation,actualIndex,actualGeneration,vt,flagsTarget,owner;
  if(!readGuest(packet+0x30,index)||!readGuest(packet+0x34,generation)||
     !readGuest(frame->target+0x0c,actualIndex)||!readGuest(frame->target+0x10,actualGeneration)||
     index!=actualIndex||generation!=actualGeneration||!readGuest(frame->target,vt))return false;
  if(vt==0x6F92EAF4)return order==0xd0003||order==0xd0032;
  if(vt!=0x6F931934||!readGuest(frame->target+0x5c,flagsTarget))return false;
  if(flagsTarget&0x20000)return order==0xd0003||order==0xd0032;
  return order!=0xd0032&&(flagsTarget&0x10000)&&readGuest(frame->target+0x58,owner)&&owner==frame->workers.slot;
}
}
namespace recomp::gen {
void f_6F3983E0_lifted(Ctx&);
void f_6F397900_lifted(Ctx&);
void f_6F2C9890_lifted(Ctx&);
void f_6F2C9950_lifted(Ctx&);
void f_6F2C9AD0_lifted(Ctx&);
template<void (*Original)(Ctx&),uint32_t Opcode> void workerSend(Ctx& c) {
  auto* frame=current;
  const bool task=workerPacket(frame,c.ecx,Opcode);
  if(traceEnabled()&&frame&&frame->workers.count) {
    uint32_t order=0,flags=0,index=0,generation=0,vt=0,actualIndex=0,actualGeneration=0;
    readGuest(c.ecx+0x1c,order);readGuest(c.ecx+0x18,flags);
    readGuest(c.ecx+0x30,index);readGuest(c.ecx+0x34,generation);
    readGuest(frame->target,vt);readGuest(frame->target+0x0c,actualIndex);readGuest(frame->target+0x10,actualGeneration);
    std::fprintf(stderr,"TOUCH_WORKER opcode=%x order=%x flags=%x target=%x vt=%x ref=%x/%x picked-ref=%x/%x accepted=%u build=%x\n",Opcode,order,flags,frame->target,vt,index,generation,actualIndex,actualGeneration,task?1u:0u,frame->buildOrder);
  }
  Original(c);
  if(task&&current==frame)frame->acceptedTask=true;
}
void f_6F2C9890(Ctx& c) {workerSend<f_6F2C9890_lifted,0x11>(c);}
void f_6F2C9950(Ctx& c) {workerSend<f_6F2C9950_lifted,0x12>(c);}
void f_6F2C9AD0(Ctx& c) {workerSend<f_6F2C9AD0_lifted,0x14>(c);}
void f_6F3983E0(Ctx& c) {
  if (!traceEnabled() && !hle::CurrentNativeTouchToken()) { f_6F3983E0_lifted(c); return; }
  const auto event = Rd32(c.esp + 4);
  RawFrame frame{current, hle::CurrentNativeTouchToken(),
                 Rd32(event + 0x14), Rd32(event + 0x24), Rd32(event + 0x28)};
  frame.event = event;
  if(frame.token&&(frame.button==1||frame.button==4)) {
    frame.workers=refrozen::ios::workerSelection(readGuest);
    frame.buildOrder=refrozen::ios::workerBuildOrder(readGuest);
  }
  current = &frame;
  struct Restore { RawFrame& frame; ~Restore() { if(frame.translated) Wr32(frame.event+0x14,frame.button); current = frame.previous; } } restore{frame};
  f_6F3983E0_lifted(c);
  if(frame.token&&frame.button==1&&frame.picked&&!frame.translated&&frame.target)
    if(auto observer=refrozen::ios::popup::selectedPickObserver.load())observer(frame.target,frame.x,frame.y,frame.viewport);
  if(frame.acceptedTask&&frame.workers==refrozen::ios::workerSelection(readGuest)) {
    // ClearSelection updates the original selection/UI. ESC here could cancel
    // the newly placed building. Run only after normal raw-handler completion.
    struct ContextRestore {Ctx& c;Ctx saved;~ContextRestore(){c=saved;}} saved{c,c};
    CallGuest(c,0x6F3BBAA0,{});
    std::fprintf(stderr,"ios-worker-task: auto-deselected=%u remaining=%d build=%08x\n",frame.workers.count,refrozen::ios::localSelectionCount(readGuest),frame.buildOrder);
  }
}
void f_6F397900(Ctx& c) {
  auto* frame = current;
  // At 6F398646, original caller passes x,y,request,mode,1 on the stack.
  const bool observe = frame && Rd32(c.esp) == 0x6F39864B;
  const auto request = observe ? Rd32(c.esp + 12) : 0;
  if(observe)frame->viewport=c.ecx;
  auto read=[](uint32_t a,uint32_t& v){if(!a||a>0xfffffffcu)return false;char e[32];std::snprintf(e,sizeof(e),"[0x%x]",a);return EvalGuestExpr(e,&v);};
  // Original 398536/39855x left-selection filters differ by 0x24 from
  // right picking (original 398536/39855x; 0x236 vs 0x212).
  // Use the original right-pick filters, restoring even if picking unwinds.
  const bool commandPick=observe && frame->token && frame->button==1 &&
    refrozen::ios::normalSelectionMode(read) && refrozen::ios::contextOrder(read,0,true);
  const uint32_t flags=commandPick?Rd32(request+4):0;
  if(traceEnabled()&&observe&&rows.load(std::memory_order_relaxed)<64)std::fprintf(stderr,"TOUCH_PICK button=%u native=%u command=%u request=%08x flags=%08x\n",frame->button,frame->token?1u:0u,commandPick?1u:0u,Rd32(request),Rd32(request+4));
  struct PickRestore {uint32_t request,flags;bool active;~PickRestore(){if(active)Wr32(request+4,flags);}};
  { PickRestore restore{request,flags,commandPick};
    if(commandPick)Wr32(request+4,flags&~0x24u);
    f_6F397900_lifted(c);
  }
  if (observe) {
    frame->target = c.eax == 1 ? Rd32(request + 0x0C) : 0;
    frame->picked = true;
    // 39873B/398754 and 3988xx copy the raw button AFTER the picker.
    // Transform only this still-owned event; preserve picker result/registers.
    if(frame->token && frame->button==1 && (frame->target || c.eax==2) && !frame->consumed) {
      frame->consumed=true;
      if(refrozen::ios::normalSelectionMode(read) && (refrozen::ios::contextOrder(read,frame->target) ||
          (c.eax==2 && refrozen::ios::contextOrder(read,0,false,true)))) {
        // 39850F cached (button==4) in EBX before picking; 398761
        // otherwise falls back to ground-only 1A0068, losing the resource.
        c.ebx=1;
        Wr32(frame->event+0x14,4);frame->translated=true;
        if(traceEnabled())std::fprintf(stderr,"TOUCH_CONTEXT token=%llu target=%08x order=raw-original-right\n",static_cast<unsigned long long>(frame->token),frame->target);
      }
    }

  }
  if (traceEnabled() && observe && rows.fetch_add(1, std::memory_order_relaxed) < 64) {
    // Original picker writes target at request+0C; read it only on object result.
    const auto target = c.eax == 1 ? Rd32(request + 0x0C) : 0;
    const auto vtable = target ? Rd32(target) : 0;
    const auto field30 = target ? Rd32(target + 0x30) : 0;
    std::fprintf(stderr,
                 "TOUCH_TARGET token=%llu button=%u x=%08x y=%08x result=%u target=%08x vtable=%08x field30=%08x\n",
                 static_cast<unsigned long long>(frame->token), frame->button,
                 frame->x, frame->y, c.eax, target, vtable, field30);
  }
}
}
