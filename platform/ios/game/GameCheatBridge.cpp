#include "GameCheatBridge.h"
#include "runtime/runtime.h"
#include <cstdio>
namespace refrozen::ios {
void PumpGameCheats(recomp::Ctx& c){
 auto* thread=recomp::CurrentThread();if(!thread)return;
 auto owner=gameCheatOwner.load(); // Cleared together with the runtime session.
 if(owner&&owner!=thread->tid)return;
 owner=thread->tid;gameCheatOwner.store(owner);
 struct Restore {recomp::Ctx& c;recomp::Ctx saved;~Restore(){c=saved;}} restore{c,c};
 // Pinned CGameUI HUD readiness (same as the touch overlay), plus game state.
 const auto map=recomp::Rd32(0x6FAB4F80),state=recomp::Rd32(0x6FAB65F4);
 auto availability=CheatAvailability::NotMap;
 if(map&&map<=0xfffffc00u&&state&&recomp::Rd32(map+0x3c8)&&recomp::Rd32(map+0x3fc)){
  // Same original offline predicate used by the chat submission path at
  // 6F2FC75F; original replay predicate prevents commands during playback.
  recomp::CallGuest(c,0x6F53E670,{});const bool network=c.eax!=0;c=restore.saved;
  if(network)availability=CheatAvailability::Network;
  else {recomp::CallGuest(c,0x6F53F160,{});availability=c.eax?CheatAvailability::Replay:CheatAvailability::Ready;c=restore.saved;}
 }
 gameCheats.observe(map,state,owner,availability);
 auto request=gameCheats.take();if(!request)return;
 try{
  c.esp-=512;recomp::PutStr(c.esp,request->command);c.ecx=c.esp;c.edx=1;
  // Original ASCII dispatcher; the game's registered callbacks apply effects
  // through its simulation commands. No direct state/flag edits here.
  recomp::CallGuest(c,0x6F7B0FA0,{});
  gameCheats.finish(*request,c.eax?CheatResult::Accepted:CheatResult::Unrecognized);
  std::fprintf(stderr,"ios-cheat: epoch=%llu id=%zu original-recognized=%u\n",static_cast<unsigned long long>(request->epoch),request->index,c.eax!=0);
 }catch(...){gameCheats.finish(*request,CheatResult::Failed);throw;}
}
}
