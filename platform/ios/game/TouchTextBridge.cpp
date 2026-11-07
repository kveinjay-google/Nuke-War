#include "TouchTextBridge.h"
#include "PlayerName.h"
#include "runtime/runtime.h"
#include "runtime/hle/native_touch_dispatch.h"
#include <cstdio>
namespace refrozen::ios {
namespace {
std::atomic<uint32_t> textOwner{0};
// Pinned TFT 1.26a CEditBox / CGlueEditBoxWar3 RTTI-backed primary vtables.
bool edit(uint32_t field){if(!field)return false;auto v=recomp::Rd32(field);return v==0x6F96ECEC||v==0x6F95CA6C;}
std::string text(uint32_t field){
 auto size=recomp::Rd32(field+0x1e8),p=recomp::Rd32(field+0x1e4);
 if(size>256||(!p&&size))return {};
 std::string value;for(uint32_t i=0;i<size;i++)value+=char(recomp::g_proc->mem.read<uint8_t>(p+i));return value;
}
}
void PumpGameText(recomp::Ctx& c){
 if(!recomp::CurrentThread()||recomp::CurrentThread()->tid!=textOwner.load())return;
 auto pending=gameTextSession.take();if(!pending)return;
 // Reject focus changes and edits made after the snapshot; no stale overwrite.
 if(!edit(pending->field)||text(pending->field)!=pending->before)return;
 auto limit=recomp::Rd32(pending->field+0x1f0);
 if(pending->after.size()>limit||pending->after.size()>256)return;
 struct Restore {recomp::Ctx& c;recomp::Ctx saved;~Restore(){c=saved;}} restore{c,c};
 // Use this guest thread's stack, below its caller frame, for bounded clipboard
 // text. CallGuest handles stack cleanup; CEditBox owns the inserted copy.
 c.esp-=512;auto buffer=c.esp;recomp::PutStr(buffer,pending->after);
 if(pending->after!=pending->before){
 c.ecx=pending->field;
 recomp::CallGuest(c,0x6F615810,{0,uint32_t(pending->before.size()),1,0});
 c.ecx=pending->field;
 recomp::CallGuest(c,0x6F615700,{buffer});
 std::fprintf(stderr,"ios-text: original edit replacement bytes=%zu result=%s\n",pending->after.size(),text(pending->field)==pending->after?"matched":"guest-filtered");
 }
 // Finish native editing through the original focus dispatcher. It calls the
 // field's focus-loss virtual and clears the guest focus global; a subsequent
 // tap can then acquire focus again, including after Cancel.
 if(recomp::Rd32(0x6FACE67C)==pending->field){
  c.ecx=pending->field;recomp::CallGuest(c,0x6F5FAF10,{0,0,0});
 }
 gameTextSession.close(pending->field);
}
}
namespace recomp::gen {
void f_6F594CB0_lifted(Ctx&);
// Profile dialog initializes NewProfileEditBox independently of userlocal.
void f_6F594CB0(Ctx& c){
 const auto dialog=c.ecx;
 f_6F594CB0_lifted(c);
 if(!c.eax)return;
 const auto field=Rd32(dialog+0x27c);
 if(!refrozen::ios::edit(field)||Rd32(field+0x1e8)!=0)return;
 struct Restore{Ctx& c;Ctx saved;~Restore(){c=saved;}} restore{c,c};
 c.esp-=512;const auto buffer=c.esp;PutStr(buffer,refrozen::ios::defaultPlayerName);c.ecx=field;
 CallGuest(c,0x6F615B50,{buffer,1});
 std::fprintf(stderr,"ios-text: NewProfileEditBox default=%s\n",refrozen::ios::text(field).c_str());
}
void f_6F615940_lifted(Ctx&);
void f_6F615940(Ctx& c){
 const auto field=c.ecx;
 const auto source=hle::CurrentNativeTouchToken();
 f_6F615940_lifted(c);
 // The game's mouse focus dispatcher consumes the tap before +0x54 event
 // dispatch. Observe its +0xAC focus operation, preserving normal guest focus.
 auto prompt=refrozen::ios::gameTextPrompt.load();
 if(!source||!prompt||!refrozen::ios::edit(field))return;
 auto limit=Rd32(field+0x1f0),size=Rd32(field+0x1e8);
 if(!limit||limit>256||size>256)return;
 refrozen::ios::gameTextPump.store(refrozen::ios::PumpGameText);
 refrozen::ios::textOwner.store(CurrentThread()->tid);
 auto value=refrozen::ios::text(field);
 auto token=refrozen::ios::gameTextSession.open(field,value,limit);
 std::fprintf(stderr,"ios-text: native focus editor field=%08x\n",field);
 prompt(token,value,limit);
}
void f_6F6159B0_lifted(Ctx&);
void f_6F6159B0(Ctx& c){
 refrozen::ios::gameTextSession.close(c.ecx);
 f_6F6159B0_lifted(c);
}
}
