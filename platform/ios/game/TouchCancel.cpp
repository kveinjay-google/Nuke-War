#include "TouchGameQueue.h"
#include "TouchSelection.h"
#include "runtime/runtime.h"
#include "runtime/hle/native_cancel_event.h"
#include <cstdio>
namespace refrozen::touch {
namespace {
void Cancel(recomp::Ctx& c,uint32_t hwnd,uint32_t proc,bool selectionOnly){
 auto read=[](uint32_t va,uint32_t& value){value=recomp::Rd32(va);return true;};
 const int count=ios::localSelectionCount(read);
 if(count<0)return;
 const bool normal=ios::normalSelectionMode(read);
 if(normal&&count==0)return;
 // Preserve every interrupted register, including the guest HLE argument stack.
 struct Restore{recomp::Ctx& target;recomp::Ctx saved;~Restore(){target=saved;}} restore{c,c};
 // Let the original UI cancel construction, targeting or an open command page.
 if(!selectionOnly){
   recomp::CallGuest(c,proc,{hwnd,0x100,27,0x00010001});
   recomp::CallGuest(c,proc,{hwnd,0x101,27,0xc0010001});
 }
 if(normal){
   // TFT 1.26a JASS registration 6F3D65FB: ClearSelection -> 6F3BBAA0.
   // This original function updates both the selection collection and UI.
   recomp::CallGuest(c,0x6F3BBAA0,{});
 }
 std::fprintf(stderr,"ios-touch-cancel: selection=%d normal=%d\n",count,normal);
}
}
void RegisterTouchCancel(){recomp::hle::nativeCancelHandler.store(Cancel);}
}
