#include "CameraFollow.h"
#include "CameraFollowModel.h"
#include "runtime/runtime.h"
#include <bit>
#include <chrono>
namespace refrozen::ios {
namespace {
uint64_t epoch=0,last=0;uint32_t owner=0,map=0,game=0;
uint64_t session=0;FollowSelection previousSelection;
std::atomic_flag running=ATOMIC_FLAG_INIT;
// Dedicated owner-side analog navigator. Exact integration of first-order
// velocity response avoids both eight-way snapping and frame-count speed.
void PumpStick(recomp::Ctx& c,uint64_t now){
 static uint64_t stamp=0,seenEpoch=0;static uint32_t tid=0,uiOwner=0,stateOwner=0;
 static double vx=0,vy=0;static bool fault=false;
 auto reset=[&](){stamp=0;vx=vy=0;};
 const auto sample=cameraStickSample.load();
 if(!sample){reset();fault=false;return;}
 if(!cameraFollowAvailable.load()){reset();return;}
 auto* thread=recomp::CurrentThread();if(!thread)return;
 const auto current=cameraFollowEpoch.load();
 if(seenEpoch!=current){seenEpoch=current;reset();tid=uiOwner=stateOwner=0;fault=false;}
 if(fault||(tid&&tid!=thread->tid))return;
 tid=thread->tid;
 try{
  const auto ui=recomp::Rd32(0x6FAB4F80),state=recomp::Rd32(0x6FAB65F4);
  if(!ui||ui>0xfffffc00u||!state){reset();return;}
  if(uiOwner&&(uiOwner!=ui||stateOwner!=state)){uiOwner=ui;stateOwner=state;reset();return;}
  uiOwner=ui;stateOwner=state;
  auto read=[](uint32_t a,uint32_t& v){v=recomp::Rd32(a);return true;};
  if(!recomp::Rd32(ui+0x3c8)||!recomp::Rd32(ui+0x3fc)||!normalSelectionMode(read)||c.esp<128){reset();return;}
  if(stamp&&now>=stamp&&now-stamp<1)return;
  const double dt=(stamp&&now>=stamp?std::min<uint64_t>(now-stamp,50):16)/1000.;stamp=now;
  const double tx=std::bit_cast<float>(uint32_t(sample))*1600.,ty=-std::bit_cast<float>(uint32_t(sample>>32))*1600.;
  constexpr double tau=.055;
  const double blend=-std::expm1(-dt/tau);
  const double dx=tx*dt+(vx-tx)*tau*blend,dy=ty*dt+(vy-ty)*tau*blend;
  vx+=(tx-vx)*blend;vy+=(ty-vy)*blend;
  const auto saved=c;const uint32_t scratch=c.esp-64;
  const std::array<uint32_t,2> words{recomp::Rd32(scratch),recomp::Rd32(scratch+4)};
  struct Restore{recomp::Ctx& c;recomp::Ctx saved;uint32_t p;std::array<uint32_t,2> words;
   ~Restore(){for(unsigned i=0;i<2;++i)recomp::Wr32(p+4*i,words[i]);c = saved;}
  }restore{c,saved,scratch,words};
  c=saved;c.esp=scratch;const float x=std::bit_cast<float>(recomp::CallGuest(c,0x6F3B4D00,{}));
  c=saved;c.esp=scratch;const float y=std::bit_cast<float>(recomp::CallGuest(c,0x6F3B4D30,{}));
  if(!std::isfinite(x)||!std::isfinite(y)){reset();return;}
  if(cameraStickSample.load()!=sample||!cameraFollowAvailable.load()||current!=cameraFollowEpoch.load()){reset();return;}
  recomp::Wr32(scratch,std::bit_cast<uint32_t>(float(x+dx)));recomp::Wr32(scratch+4,std::bit_cast<uint32_t>(float(y+dy)));
  c=saved;c.esp=scratch;recomp::CallGuest(c,0x6F3B45D0,{scratch,4+scratch});
 }catch(...){reset();fault=true;throw;}
}

}
void PumpCameraFollow(recomp::Ctx& c){
 auto now=std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now().time_since_epoch()).count();
 PumpCameraFollowAt(c,uint64_t(now));
}
void PumpCameraFollowAt(recomp::Ctx& c,uint64_t now){
 if(running.test_and_set())return;
 struct Reentry {~Reentry(){running.clear();}} reentry;
 PumpStick(c,now);
 if(!cameraFollowEnabled.load()||!cameraFollowAvailable.load()){last=0;return;}
 if(cameraFollowFaulted.load()||cameraFollowManual.load()){last=0;return;}
 auto* thread=recomp::CurrentThread();if(!thread)return;
 auto current=cameraFollowEpoch.load();
 // Called only by the two original UI input polls, never render/SDL threads.
 if(epoch!=current){epoch=current;owner=map=game=0;last=0;}
 if(owner&&owner!=thread->tid)return;
 owner=thread->tid;
 try {
  const auto ui=recomp::Rd32(0x6FAB4F80),state=recomp::Rd32(0x6FAB65F4);
  if(!ui||ui>0xfffffc00u||!state){last=0;return;}
  if(map&&(map!=ui||game!=state)){map=ui;game=state;last=0;return;}
  map=ui;game=state;
  if(!recomp::Rd32(ui+0x3c8)||!recomp::Rd32(ui+0x3fc)){last=0;return;}
  auto read=[](uint32_t a,uint32_t& v){v=recomp::Rd32(a);return true;};
  auto selection=readFollowSelection(read,state);
  if(!selection.valid){last=0;return;}
  if(session!=cameraFollowSession.load()){session=cameraFollowSession.load();previousSelection={};}
  const bool changed=previousSelection.valid&&selection!=previousSelection;
  previousSelection=selection;
  if(cameraFollowExploring.load()){
   if(changed&&selection.count)ResumeCameraFollow();
   else {last=0;return;}
   // Resume invalidates this iteration; acquire on the next owner poll.
   current=cameraFollowEpoch.load();epoch=current;
  }
  // Empty is a legitimate selection, not a broken target. Keep user intent
  // armed, make no guest calls, and reset smoothing time before reacquisition.
  if(!selection.count){last=0;return;}
  if(!normalSelectionMode(read)){last=0;return;} // ability/build targeting owns camera input
  for(unsigned i=0;i<selection.count;++i){
   if(!followCoordinateReady(read,selection.units[i])){last=0;return;}
  }
  // Millisecond clocks report 15/16 ms at 60 Hz and 8/9 ms at 120 Hz.
  // A 16 ms cutoff skips valid frames, producing visible 30 Hz stepping.
  if(last&&now>=last&&now-last<8)return;
  const uint64_t elapsed=last&&now>=last?now-last:16;last=now;
  if(c.esp<128){last=0;return;}
  // Original GetUnitX/Y: unit vtable+B8 -> unit+164, then 4743A0
  // converts its position component to world coordinates. Scratch is below
  // interrupted ESP, and CallGuest grows its own stack below this reservation.
  const auto saved=c;const uint32_t scratch=c.esp-64;
  std::array<uint32_t,3> words{recomp::Rd32(scratch),recomp::Rd32(scratch+4),recomp::Rd32(scratch+8)};
  struct Restore {recomp::Ctx& c;recomp::Ctx saved;uint32_t p;std::array<uint32_t,3> words;
   ~Restore(){for(unsigned i=0;i<3;++i)recomp::Wr32(p+i*4,words[i]);c=saved;}
  } restore{c,saved,scratch,words};
  std::array<FollowPoint,256> points{};
  for(unsigned i=0;i<selection.count;++i){
   c=saved;c.esp=scratch;c.ecx=selection.units[i]+0x164;
   recomp::CallGuest(c,0x6F4743A0,{scratch});
   points[i]={std::bit_cast<float>(recomp::Rd32(scratch)),std::bit_cast<float>(recomp::Rd32(scratch+4))};
  }
  auto center=selectionCenter(std::span(points.data(),selection.count));
  if(!center){last=0;return;}
  FollowPoint position=*center;
  if(cameraFollowMode.load()==FollowMode::Buffered){
   c=saved;c.esp=scratch;
   const float x=std::bit_cast<float>(recomp::CallGuest(c,0x6F3B4D00,{}));
   c=saved;c.esp=scratch;
   const float y=std::bit_cast<float>(recomp::CallGuest(c,0x6F3B4D30,{}));
   position=followStep({x,y},*center,FollowMode::Buffered,elapsed,cameraFollowHalfLifeMs.load());
  }
  // Recheck cancellation after position callbacks before applying camera state.
  if(!cameraFollowEnabled.load()||!cameraFollowAvailable.load()||cameraFollowEpoch.load()!=current)return;
  recomp::Wr32(scratch,std::bit_cast<uint32_t>(position.x));recomp::Wr32(scratch+4,std::bit_cast<uint32_t>(position.y));
  c=saved;c.esp=scratch;
  // JASS registration 6F3D8C92: SetCameraPosition(real*,real*).
  // Original implementation retains terrain bounds and camera semantics.
  recomp::CallGuest(c,0x6F3B45D0,{scratch,scratch+4});
 }catch(...){
  // Preserve the saved preference, but do not repeatedly call a failing guest
  // path. A new map/session or an explicit toggle can safely retry.
  cameraFollowFaulted.store(true);last=0;throw;
 }
}
}
