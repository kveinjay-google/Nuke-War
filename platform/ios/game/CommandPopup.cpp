#include "CommandPopup.h"
#include "MouseCamera.h"
#include "CommandReadback.h"
#include "ControlGroups.h"
#include "WorkerTask.h"
#include "HeroMovementModel.h"
#include "CameraFollow.h"
#include "GameCheats.h"
#include "HudPresentation.h"
#include "runtime/runtime.h"
#include "runtime/hle/present.h"
#include "runtime/hle/native_command_event.h"
#include "runtime/hle/native_touch_event.h"
#include "runtime/hle/native_runtime_options.h"
#include "runtime/hle/user32_window.h"
#include <SDL3/SDL.h>
#include <mutex>
#include <cstdio>
#include <cstdlib>
namespace refrozen::ios::popup {
namespace {
std::mutex mutex;
bool enabled=false,anchored=false,candidatePending=false;
uint64_t captureEpoch=0;CommandReadback commandReadback;
Unit candidate;uint64_t candidateBorn=0;
Point anchor;
uint32_t viewport=0;Camera worldCamera;RoofCache roofCache;
Selection selected;
std::shared_ptr<const Snapshot> image,pendingFrame,heroImage;
uint64_t nextHeroCapture=0;bool pendingHero=false,pendingMotion=false;std::optional<Point> pendingAim;
Owner heroOwner;int heroWidth=0,heroHeight=0;
uint32_t serial=0,pendingWindow=0;
uint64_t nextCapture=0;
uint64_t activation=0;
Lease pending;
int pendingButton=1;
State surfaceState;std::optional<Rect> minimapRect;uint64_t surfaceBorn=0;
InventoryState inventoryState;int inventoryWidth=0,inventoryHeight=0;
enum class InventoryPhase {Right,AwaitTarget,Target};
struct InventoryRequest {uint32_t ticket=0,window=0;InventoryHit hit;std::optional<Point> target;InventoryPhase phase=InventoryPhase::Right;uint32_t mode=0;int button=3;};
InventoryRequest inventoryPending,inventoryGuard;
struct InventoryFocus {InventoryHit hit;uint32_t ticket=0;int button=0;bool targeting=false;uint64_t observed=0,started=0;};
InventoryFocus inventoryFocus;
struct TeleportRequest {
 bool armed=false;uint32_t ticket=0,window=0,game=0,ui=0;
 uint64_t epoch=0,generation=0,born=0;Unit unit;Point point;Camera camera;
};
TeleportRequest teleport;uint64_t teleportGeneration=0;
struct SkillRequest {
 uint32_t ticket=0,window=0,mode=0;uint64_t born=0;State state;Point target;
 std::array<uint32_t,9> identity{};
 std::array<uint32_t,3> command{};
 bool motion=false;
};
SkillRequest skillPending,skillGuard;
struct MotionCancel {SkillRequest request;uint32_t ticket=0;bool sent=false,bound=false;};
MotionCancel motionCancel;
uint64_t motionEpoch=0;uint32_t motionFlight=0;
struct DeferredSkill {std::shared_ptr<const Snapshot> frame;unsigned slot=0;uint32_t window=0;std::optional<Point> target;int button=1;};
DeferredSkill deferredSkill;
void resetMotionLocked(){++motionEpoch;motionFlight=0;motionCancel={};deferredSkill={};}
void cancelMotionLocked(){
 ++motionEpoch;
 if(pendingMotion){pending.reset();pendingFrame.reset();pendingWindow=0;pendingHero=false;pendingMotion=false;pendingAim.reset();}
 const auto request=skillPending.motion?skillPending:(skillGuard.motion?skillGuard:SkillRequest{});
 if(request.ticket){motionCancel={request,0,false,!skillPending.motion};skillPending={};skillGuard={};recomp::hle::CancelNativeTargetTap();}
}
void advanceDeferred();
// Caller holds mutex. Explicit new commands supersede deferred spell targets.
void cancelSkillLocked(){deferredSkill={};if(skillPending.ticket||skillGuard.ticket){skillPending={};skillGuard={};recomp::hle::CancelNativeTargetTap();}}
bool fresh(uint64_t born){auto now=SDL_GetTicks();return now>=born&&now-born<=750;}
thread_local std::array<std::pair<uint32_t,uint32_t>,32> readTrace{};
thread_local unsigned traceCount=0;
bool read(uint32_t p,uint32_t& v){
 if(!p||p>UINT32_MAX-3)return false;
 char expr[32];std::snprintf(expr,sizeof(expr),"[0x%x]",p);
 const bool ok=recomp::g_proc&&recomp::EvalGuestExpr(expr,&v);
 readTrace[traceCount++%readTrace.size()]={p,ok?v:0};return ok;
}
bool teleportSelection(const TeleportRequest& request){
 {std::lock_guard lock(mutex);if(!enabled||request.generation!=teleportGeneration)return false;}
 const auto session=gameCheats.snapshot();uint32_t game=0;
 if(session.availability!=CheatAvailability::Ready||session.epoch!=request.epoch||
    !read(0x6FAB65F4,game)||game!=request.game)return false;
 const auto state=readState(read);
 return state.ui==request.ui&&ownedHero(read,state)&&state.selection.units[0]==request.unit;
}
bool dispatchTeleport(recomp::Ctx& c,uint32_t hwnd,uint32_t ticket){
 TeleportRequest request;
 {std::lock_guard lock(mutex);
  if(!ticket||ticket!=teleport.ticket)return false;
  request=teleport;teleport={}; // consume before any guest callback
  auto* window=recomp::SdlWindowFor(hwnd);
  if(!enabled||!window||SDL_GetWindowID(window)!=request.window||!fresh(request.born))return true;
 }
 if(!teleportSelection(request)||c.esp<512)return true;
 const auto saved=c;
 struct RestoreContext {recomp::Ctx& c;recomp::Ctx saved;~RestoreContext(){c=saved;}} context{c,saved};
 // Revalidate original network/replay predicates on the guest event owner.
 if(recomp::CallGuest(c,0x6F53E670,{}))return true;
 c=saved;if(recomp::CallGuest(c,0x6F53F160,{}))return true;
 c=saved;
 const uint32_t scratch=c.esp-256;
 std::array<uint32_t,64> words{};
 for(unsigned i=0;i<words.size();++i)words[i]=recomp::Rd32(scratch+i*4);
 struct RestoreWords {uint32_t p;const std::array<uint32_t,64>& words;
  ~RestoreWords(){for(unsigned i=0;i<words.size();++i)recomp::Wr32(p+i*4,words[i]);}
 } restore{scratch,words};
 for(unsigned i=0;i<words.size();++i)recomp::Wr32(scratch+i*4,0);
 uint32_t world=0;
 if(!read(request.ui+0x3bc,world)||!world||world>UINT32_MAX-0x13b)return true;
 {std::lock_guard lock(mutex);
  if(worldCamera.rectangle!=world+0x12c||worldCamera.view!=request.camera.view||
     worldCamera.projection!=request.camera.projection||worldCamera.viewport!=request.camera.viewport)return true;
 }
 // Original 3983E0 request layout. Bit2 requests terrain only, +4 is the
 // original base filter. Last argument zero rejects the fallback sky plane.
 recomp::Wr32(scratch,2);recomp::Wr32(scratch+4,2);
 c=saved;c.esp=scratch;c.ecx=world;
 const auto result=recomp::CallGuest(c,0x6F397900,{
  std::bit_cast<uint32_t>(float(request.point.x*.8)),
  std::bit_cast<uint32_t>(float((1-request.point.y)*.6)),scratch,1,0});
 if(result!=2||!teleportSelection(request))return true;
 const float x=std::bit_cast<float>(recomp::Rd32(scratch+0x10));
 const float y=std::bit_cast<float>(recomp::Rd32(scratch+0x14));
 if(!std::isfinite(x)||!std::isfinite(y))return true;
 uint32_t method=0;
 if(!read(0x6F931934+0x180,method)||method!=0x6F2A5D50)return true;
 // The audited SetUnitPosition native (3C5A50) first stops current orders,
 // then calls CUnit virtual+180 with these exact ten arguments. Preserve
 // that implementation's pathing/collision handling without inventing a JASS
 // handle or writing unit coordinates from UIKit.
 c=saved;c.esp=scratch;c.ecx=request.unit.address;
 recomp::CallGuest(c,0x6F2A4B80,{1});
 if(!teleportSelection(request))return true;
 c=saved;c.esp=scratch;c.ecx=request.unit.address;
 recomp::CallGuest(c,method,{scratch+0x10,scratch+0x14,1,1,UINT32_MAX,0,0,0,UINT32_MAX,0});
 std::fprintf(stderr,"ios-teleport: offline unit=%08x destination=%.2f,%.2f ticket=%u\n",request.unit.address,x,y,ticket);
 return true;
}
uint32_t nextID(){if(++serial==0)++serial;return serial;}
void clear(){++captureEpoch;++teleportGeneration;teleport={};resetMotionLocked();heroImage.reset();nextHeroCapture=0;pendingHero=false;pendingMotion=false;pendingAim.reset();skillPending={};skillGuard={};inventoryFocus={};inventoryGuard={};recomp::hle::CancelNativeTargetTap();inventoryPending={};anchored=false;candidatePending=false;image.reset();pending.reset();pendingWindow=0;pendingFrame.reset();nextCapture=0;}
void picked(uint32_t target,uint32_t xb,uint32_t yb,uint32_t pickedViewport){
 const float x=std::bit_cast<float>(xb),y=std::bit_cast<float>(yb);
 if(!std::isfinite(x)||!std::isfinite(y)||x<0||x>.8f||y<0||y>.6f)return;
 Unit unit{target};uint32_t vt=0;
 if(!target||target>UINT32_MAX-0x13||!read(target,vt)||vt!=0x6F931934||
    !read(target+0xc,unit.index)||!read(target+0x10,unit.generation))return;
 refrozen::ios::ResumeCameraFollow();
 std::lock_guard lock(mutex);if(!enabled)return;
 // Original mouse-down temporarily leaves normal selection mode. Wait for
 // release/presentation before accepting its resulting selection and grid.
 clear();++activation;candidate=unit;candidateBorn=SDL_GetTicks();candidatePending=true;
 viewport=pickedViewport;anchor={x/.8,1-y/.6};
}
// Read game memory only on the presentation owner. The hint never assumes
// that a click succeeded: passive, refused and instant-use items stay idle.
void advanceInventoryFocus(){
 InventoryFocus value;
 {std::lock_guard lock(mutex);if(!enabled||!inventoryFocus.ticket)return;value=inventoryFocus;}
 const auto mode=inventoryTargetMode(read,value.hit.state.ui);
 const bool targeting=mode&&readInventory(read,mode)==value.hit.state;
 std::lock_guard lock(mutex);if(inventoryFocus.ticket!=value.ticket)return;
 const auto now=SDL_GetTicks();
 if(targeting){inventoryFocus.targeting=true;inventoryFocus.observed=now;}
 else if(value.targeting||now<value.started||now-value.started>250)inventoryFocus={};
}
void advanceInventory(){
 InventoryRequest request;
 {std::lock_guard lock(mutex);if(!enabled||inventoryPending.phase!=InventoryPhase::AwaitTarget)return;request=inventoryPending;}
 uint32_t active=0,normal=0;
 const auto ui=request.hit.state.ui;
 const bool modes=read(ui+0x1b4,active)&&read(ui+0x214,normal)&&active&&normal&&
                  inventoryTargetMode(read,ui)==request.mode;
 const bool ready=modes&&active==request.mode;
 const auto current=modes?readInventory(read,ready?request.mode:0):InventoryState{};
 std::lock_guard lock(mutex);
 if(inventoryPending.ticket!=request.ticket||inventoryPending.phase!=InventoryPhase::AwaitTarget)return;
 if(!fresh(request.hit.born)||!modes||current!=request.hit.state||(!ready&&active!=normal)){inventoryPending={};return;}
 if(!ready)return;
 inventoryPending.phase=InventoryPhase::Target;inventoryPending.ticket=nextID();
 if(!recomp::hle::PushNativeCommand(request.window,inventoryPending.ticket))inventoryPending={};
}
// The paced SDL down happens after another game update. Recheck the exact
// original controller and complete item identity on that guest event owner.
bool validateInventoryTarget(SDL_WindowID window,uint32_t token){
 InventoryRequest request;
 {std::lock_guard lock(mutex);if(!enabled||!token||inventoryGuard.ticket!=token||inventoryGuard.window!=window)return false;request=inventoryGuard;}
 if(!fresh(request.hit.born)||!occupied(request.hit)||inventoryTargetMode(read,request.hit.state.ui)!=request.mode||
    readInventory(read,request.mode)!=request.hit.state)return false;
 std::lock_guard lock(mutex);return enabled&&inventoryGuard.ticket==token;
}
// Only the original CTargetMode may finish a cast. Freeze its command/order
// payload (+0c..2c, constructor 2F8280), not just its recycled object pointer.
bool skillController(SkillRequest& request,bool freeze){
 uint32_t active=0;
 if(!fresh(request.born)||!read(request.state.ui+0x1b4,active)||active!=request.mode||
    inventoryTargetMode(read,request.state.ui)!=request.mode)return false;
 const auto current=readState(read,request.mode);
 if(!current.valid||current.selection!=request.state.selection||!ownedHero(read,current))return false;
 std::array<uint32_t,9> words{};
 for(unsigned i=0;i<words.size();++i)if(!read(request.mode+0xc+i*4,words[i]))return false;
 // Original 6F37AAA0 installs descriptor[1], [2], [4] at mode+0c,+10,+14.
 if(words[0]!=request.command[0]||words[1]!=request.command[1]||words[2]!=request.command[2])return false;
 if(freeze)request.identity=words;else if(words!=request.identity)return false;
 return true;
}
// Only the exact outstanding Move controller can receive Escape. No generic
// cancel-selection action is used: it could cancel construction or deselect.
void advanceMotionCancel(){
 MotionCancel value;
 {std::lock_guard lock(mutex);value=motionCancel;}
 if(!value.request.ticket)return;
 uint32_t active=0,normal=0;
 const bool modes=read(value.request.state.ui+0x1b4,active)&&read(value.request.state.ui+0x214,normal);
 auto request=value.request;
 const bool normalMode=modes&&active==normal;
 const bool target=modes&&!normalMode&&skillController(request,true);
 std::lock_guard lock(mutex);if(motionCancel.request.ticket!=value.request.ticket)return;
 if(!fresh(value.request.born)||!modes||(normalMode&&(value.sent||value.bound))||(!normalMode&&!target)){motionCancel={};return;}
 if(target&&!motionCancel.ticket&&!value.sent){
  const auto ticket=nextID();
  if(recomp::hle::PushNativeCommand(request.window,ticket)){motionCancel.request=request;motionCancel.ticket=ticket;}
 }
}
void advanceSkill(){
 SkillRequest request;
 {std::lock_guard lock(mutex);if(!enabled||!skillPending.ticket)return;request=skillPending;}
 uint32_t active=0,normal=0;
 bool cancel=!fresh(request.born)||!read(request.state.ui+0x1b4,active)||!read(request.state.ui+0x214,normal);
 if(!cancel&&active==normal){
  auto current=readState(read);cancel=!current.valid||current.selection!=request.state.selection;
  if(!cancel)return; // Refused/no-target commands never issue a world tap.
 }
 if(!cancel)cancel=!skillController(request,true);
 std::lock_guard lock(mutex);if(skillPending.ticket!=request.ticket)return;skillPending={};
 if(cancel)return;skillGuard=request;
 if(!recomp::hle::PushNativeTargetTap(request.window,float(request.target.x),float(request.target.y),request.ticket))skillGuard={};
}
bool validateTarget(SDL_WindowID window,uint32_t token){
 SkillRequest request;
 {std::lock_guard lock(mutex);if(enabled&&token&&skillGuard.ticket==token&&skillGuard.window==window)request=skillGuard;}
 if(!request.ticket)return validateInventoryTarget(window,token);
 if(!skillController(request,false))return false;
 std::lock_guard lock(mutex);return enabled&&skillGuard.ticket==token;
}
bool selectedWorkers(const State& state){
 const auto workers=refrozen::ios::workerSelection(read);
 if(!state.valid||workers.selection!=state.selection.object||workers.count!=state.selection.count||!workers.count)return false;
 for(unsigned i=0;i<workers.count;++i){const auto& unit=state.selection.units[i];
  if(workers.units[i]!=std::array<uint32_t,3>{unit.address,unit.index,unit.generation})return false;
 }
 return true;
}
std::shared_ptr<Snapshot> captureGrid(int w,int h,const State& state){
 if(!state.valid||w<=0||h<=0||w>8192||h>8192)return {};
 Rect bounds=state.cells[0].rect;
 for(const auto& c:state.cells){bounds.left=std::min(bounds.left,c.rect.left);bounds.top=std::min(bounds.top,c.rect.top);bounds.right=std::max(bounds.right,c.rect.right);bounds.bottom=std::max(bounds.bottom,c.rect.bottom);}
 const int left=std::clamp(int(std::floor(bounds.left*w)),0,w-1),top=std::clamp(int(std::floor(bounds.top*h)),0,h-1);
 const int right=std::clamp(int(std::ceil(bounds.right*w)),left+1,w),bottom=std::clamp(int(std::ceil(bounds.bottom*h)),top+1,h);
 const int width=right-left,height=bottom-top;if(uint64_t(width)*height>1024*1024)return {};
 auto frame=std::make_shared<Snapshot>();frame->width=width;frame->height=height;frame->sourceWidth=w;frame->sourceHeight=h;frame->left=left;frame->top=top;frame->state=state;frame->worker=selectedWorkers(state);

 frame=commandReadback.capture(std::move(frame),SDL_GetTicks());
 if(!frame)return {};
 for(unsigned i=0;i<12;++i)frame->commands[i]=readCommandInfo(read,state.cells[i]);
 if(!(readState(read)==state))return {};return frame;
}
void captureHero(int w,int h,uint64_t epoch){
 {std::lock_guard lock(mutex);if(!enabled||captureEpoch!=epoch)return;}
 const auto owner=readOwner(read);const bool hero=ownedHero(read,owner);
 if(!hero){
  SkillRequest motion;
  {std::lock_guard lock(mutex);motion=motionCancel.request.ticket?motionCancel.request:(skillPending.motion?skillPending:(skillGuard.motion?skillGuard:SkillRequest{}));}
  // Preserve artwork through this bounded, identity-checked original Move
  // transition only. Emissions still revalidate normal state on the owner.
  if(motion.ticket&&skillController(motion,true)){
   std::lock_guard lock(mutex);if(heroImage&&heroImage->state==motion.state&&fresh(heroImage->born))return;
  }
 }
 Camera camera;
 {std::lock_guard lock(mutex);
  if(!hero){heroImage.reset();nextHeroCapture=0;return;}
  if(skillGuard.ticket){skillGuard={};recomp::hle::CancelNativeTargetTap();}
  if(heroImage&&(heroOwner!=owner||heroWidth!=w||heroHeight!=h)){heroImage.reset();nextHeroCapture=0;}
  if(SDL_GetTicks()<nextHeroCapture)return;
  camera=worldCamera;
 }
 auto state=readState(read);
 if(!state.valid||state.ui!=owner.ui||state.bar!=owner.bar||state.selection!=owner.selection||!ownedHero(read,state)){
  std::lock_guard lock(mutex);heroImage.reset();nextHeroCapture=0;return;
 }
 auto frame=captureGrid(w,h,state);if(!frame)return;
 // GPU completion and command metadata reads may span a guest-owner change.
 // Equal command cells do not prove the same game/controller/player session.
 if(readOwner(read)!=owner||!ownedHero(read,owner)){
  std::lock_guard lock(mutex);heroImage.reset();nextHeroCapture=0;return;
 }
 frame->hero=true;uint32_t world=0;std::array<double,4> r{};
 if(read(state.ui+0x3bc,world)&&world&&world<=UINT32_MAX-0x13b){
  bool valid=true;for(unsigned i=0;i<4;++i){uint32_t bits=0;if(!read(world+0x12c+i*4,bits)){valid=false;break;}r[i]=std::bit_cast<float>(bits);valid&=std::isfinite(r[i]);}
  if(valid){frame->world={r[1]/.8,1-r[2]/.6,r[3]/.8,1-r[0]/.6};
   uint32_t sprite=0,instance=0;std::array<double,3> position{};bool positioned=read(state.selection.units[0].address+0x28,sprite)&&sprite&&sprite<=UINT32_MAX-0x23&&read(sprite+0x20,instance)&&instance&&instance<=UINT32_MAX-0x93;
   for(unsigned i=0;positioned&&i<3;++i){uint32_t bits=0;positioned=read(instance+0x88+i*4,bits);position[i]=std::bit_cast<float>(bits);positioned&=std::isfinite(position[i]);}
   if(positioned&&camera.rectangle==world+0x12c&&SDL_GetTicks()>=camera.born&&SDL_GetTicks()-camera.born<=250)frame->heroOrigin=projectVertex(position,camera);
  }
 }
 std::lock_guard lock(mutex);if(!enabled||captureEpoch!=epoch)return;heroOwner=owner;heroWidth=w;heroHeight=h;nextHeroCapture=frame->born+250;frame->id=nextID();heroImage=frame;
}
void present(recomp::gfx::Device& dev,int w,int h){
 struct Compose {recomp::gfx::Device& device;int w,h;~Compose(){if(auto f=hud::compositor.load())f(device,w,h);}} compose{dev,w,h};
 // Observe the original control groups even when overhead commands are off.
 // This is the guest presentation owner, not the UIKit display-link thread.
 static uint64_t groupSample=0;const auto groupNow=SDL_GetTicks();
 if(!groupSample||groupNow<groupSample||groupNow-groupSample>=100){
  groups::publish(groups::readSnapshot(read),groupNow);groupSample=groupNow;
 }
 uint64_t epoch;bool capturing;
 {std::lock_guard lock(mutex);epoch=captureEpoch;capturing=enabled;}
 commandReadback.begin(dev,epoch,capturing);
 advanceInventory();advanceInventoryFocus();advanceMotionCancel();advanceSkill();captureHero(w,h,epoch);advanceDeferred();
 // Sample only on the guest owner. UIKit holds use copied command geometry,
 // including box selections which never acquired an overhead anchor.
 bool sample=false;const auto sampleNow=SDL_GetTicks();
 {std::lock_guard lock(mutex);sample=enabled&&(!surfaceBorn||sampleNow<surfaceBorn||sampleNow-surfaceBorn>=100);}
 if(sample){auto current=readState(read);auto items=readInventoryCells(read,current);auto minimap=readMinimap(read);
  std::lock_guard lock(mutex);if(enabled){surfaceState=current;minimapRect=minimap;inventoryState=items;surfaceBorn=sampleNow;inventoryWidth=w;inventoryHeight=h;}}

 Point point;Selection selection;Unit unit;Camera camera;bool waiting=false;uint64_t born=0;
 {std::lock_guard lock(mutex);if(!enabled||(!anchored&&!candidatePending))return;
  const auto now=SDL_GetTicks();if(now<nextCapture){
   if(image&&worldCamera.rectangle==viewport+0x12c&&now>=worldCamera.born&&now-worldCamera.born<=250){
    if(auto roof=readRoof(read,candidate,worldCamera,&roofCache)){
     if(std::abs(image->anchor.x-roof->x)>1e-7||std::abs(image->anchor.y-roof->y)>1e-7){auto moved=std::make_shared<Snapshot>(*image);moved->anchor=*roof;image=moved;}
    }else image.reset();
   }
   return;
  }
  waiting=candidatePending;unit=candidate;born=candidateBorn;point=anchor;selection=selected;camera=worldCamera;}
 traceCount=0;auto state=readState(read);
 if(std::getenv("REFROZEN_POPUP_DIAGNOSTIC")&&state.valid){
  static State previous;static unsigned records=0;
  if(records<16&&(!previous.valid||previous.cells!=state.cells)){
   ++records;previous=state;
   for(unsigned i=0;i<state.cells.size();++i){
    const auto& cell=state.cells[i];uint32_t vt=0;read(cell.button,vt);
    std::fprintf(stderr,"ios-command-descriptor: record=%u slot=%u button=%08x vt=%08x",records,i,cell.button,vt);
    for(auto word:cell.words)std::fprintf(stderr," %08x",word);
    for(auto off:{0x94u,0x138u}){uint32_t value=0;read(cell.button+off,value);std::fprintf(stderr," b+%x=%08x",off,value);}
    if(const auto data=cell.words[10];data&&data<=UINT32_MAX-0x5af){
     for(auto off:{0u,4u,8u,12u,16u,20u,0x28u,0x5acu}){uint32_t value=0;read(data+off,value);std::fprintf(stderr," d+%x=%08x",off,value);}
    }
    std::fprintf(stderr,"\n");
   }
  }
 }
 if(waiting){
  if(SDL_GetTicks()<born||SDL_GetTicks()-born>750){std::lock_guard lock(mutex);if(candidate==unit){
   std::fprintf(stderr,"ios-command-popup: anchor expired valid=%u reads=%u\n",state.valid,traceCount);
   for(unsigned i=traceCount>32?traceCount-32:0;i<traceCount;++i){auto [p,v]=readTrace[i%32];std::fprintf(stderr,"ios-command-popup: read %08x=%08x\n",p,v);}
   clear();}return;}
  if(!state.valid)return;
  bool found=false;for(unsigned i=0;i<state.selection.count;++i)if(state.selection.units[i]==unit)found=true;
  if(!found)return;
  {std::lock_guard lock(mutex);if(!enabled||!candidatePending||candidate!=unit||candidateBorn!=born)return;
   candidatePending=false;anchored=true;selected=state.selection;selection=selected;}
  std::fprintf(stderr,"ios-command-popup: selected=%08x count=%u anchor=%.3f,%.3f\n",unit.address,selection.count,point.x,point.y);
 }
 if(!state.valid){
  // Targeting, pause and command-grid rebuilds temporarily make the original
  // UI unavailable. Hide all commands and invalidate queued presses, keeping
  // only the selected identity so normal mode can capture a fresh grid.
  // A later valid but different selection still discards this anchor below.
  std::lock_guard lock(mutex);
  image.reset();pending.reset();pendingWindow=0;pendingFrame.reset();nextCapture=0;
  return;
 }
 if(state.selection!=selection){std::lock_guard lock(mutex);clear();return;}
 // Never fall back to the original tap when the roof is unavailable. That
 // tap can be at the foot of a tall building and would hide its model.
 auto roof=camera.rectangle==viewport+0x12c&&SDL_GetTicks()>=camera.born&&SDL_GetTicks()-camera.born<=250?readRoof(read,unit,camera,&roofCache):std::nullopt;
 if(!roof){
  static unsigned failures=0;
  if(failures++<4){
   std::fprintf(stderr,"ios-command-roof: missing viewport=%08x camera=%08x age=%llu reads=%u\n",viewport,camera.rectangle,static_cast<unsigned long long>(SDL_GetTicks()-camera.born),traceCount);
   for(unsigned i=traceCount>32?traceCount-32:0;i<traceCount;++i){auto [p,v]=readTrace[i%32];std::fprintf(stderr,"ios-command-roof: read %08x=%08x\n",p,v);}
   if(failures==1){std::fprintf(stderr,"ios-command-roof: viewport %.9g %.9g %.9g %.9g\n",camera.viewport.left,camera.viewport.top,camera.viewport.right,camera.viewport.bottom);for(double v:camera.view)std::fprintf(stderr,"ios-command-roof: view %.9g\n",v);for(double v:camera.projection)std::fprintf(stderr,"ios-command-roof: projection %.9g\n",v);}
  }
  std::lock_guard lock(mutex);image.reset();return;
 }
 point=*roof;
 auto frame=captureGrid(w,h,state);if(!frame)return;
 frame->anchor=point;
 std::lock_guard lock(mutex);if(!enabled||captureEpoch!=epoch||!anchored||selected!=selection)return;
 nextCapture=frame->born+250;
 frame->id=nextID();frame->activation=activation;image=frame;
 const int width=frame->width,height=frame->height,left=frame->left,top=frame->top;
 static unsigned reports=0;if(reports++<4)std::fprintf(stderr,"ios-command-popup: roi=%dx%d source=%dx%d async-age=%llums id=%u roof=%.6f,%.6f\n",width,height,w,h,static_cast<unsigned long long>(SDL_GetTicks()-frame->born),frame->id,point.x,point.y);
 if(reports==1&&std::getenv("REFROZEN_POPUP_DIAGNOSTIC")){
  // Reproducible local UIKit fixtures use the actual guest grid, never guessed
  // HUD spacing. Only geometry is logged; game pixels remain in local captures.
  std::fprintf(stderr,"ios-command-fixture: {\"roof\":[%.9g,%.9g],\"sourceWidth\":%d,\"sourceHeight\":%d,\"left\":%d,\"top\":%d,\"width\":%d,\"height\":%d,\"cells\":[",point.x,point.y,w,h,left,top,width,height);
  for(unsigned i=0;i<state.cells.size();++i){const auto r=state.cells[i].rect;std::fprintf(stderr,"%s[%.9g,%.9g,%.9g,%.9g]",i?",":"",r.left,r.top,r.right,r.bottom);}
  std::fprintf(stderr,"]}\n");
 }
}
void hoverOriginal(uint32_t hwnd,int x,int y,int width,int height){
 // Original tooltips use absolute SDL touch motion in window points.
 auto* window=recomp::SdlWindowFor(hwnd);int ww=0,wh=0;
 const auto p=recomp::gfx::LastPresentation();const auto r=p.rect;
 if(!window||!SDL_GetWindowSize(window,&ww,&wh)||ww<=1||wh<=1||
    p.src_w!=width||p.src_h!=height||p.out_w<=0||p.out_h<=0||
    r.left<0||r.top<0||r.right>p.out_w||r.bottom>p.out_h||r.right<=r.left||r.bottom<=r.top)return;
 SDL_Event e{};e.type=SDL_EVENT_MOUSE_MOTION;e.motion.windowID=SDL_GetWindowID(window);e.motion.which=recomp::hle::nativeHUDPointer;
 e.motion.x=float((r.left+double(x)/width*(r.right-r.left))*(ww-1)/p.out_w);
 e.motion.y=float((r.top+double(y)/height*(r.bottom-r.top))*(wh-1)/p.out_h);
 SDL_PushEvent(&e);
}
void dispatch(recomp::Ctx& c,uint32_t hwnd,uint32_t proc,uint32_t ticket){
 if(dispatchTeleport(c,hwnd,ticket))return;
 MotionCancel cancel;
 {std::lock_guard lock(mutex);if(ticket&&motionCancel.ticket==ticket){cancel=motionCancel;motionCancel.ticket=0;motionCancel.sent=true;}}
 if(cancel.request.ticket){
  auto request=cancel.request;auto* window=recomp::SdlWindowFor(hwnd);
  if(!window||SDL_GetWindowID(window)!=request.window||!skillController(request,false))return;
  struct Restore {recomp::Ctx& c;recomp::Ctx saved;~Restore(){c=saved;}} restore{c,c};
  recomp::CallGuest(c,proc,{hwnd,0x100,27,0x00010001});
  recomp::CallGuest(c,proc,{hwnd,0x101,27,0xc0010001});
  return;
 }
 InventoryRequest inventory;
 {std::lock_guard lock(mutex);if(inventoryPending.ticket==ticket&&ticket&&inventoryPending.phase!=InventoryPhase::AwaitTarget){inventory=inventoryPending;inventoryPending={};}}
 if(inventory.ticket){
  const bool targetPhase=inventory.phase==InventoryPhase::Target;
  auto current=readInventory(read,targetPhase?inventory.mode:0);int width=0,height=0;recomp::ClientAreaSize(hwnd,&width,&height);
  {std::lock_guard lock(mutex);auto* window=recomp::SdlWindowFor(hwnd);
   if(!enabled||!window||SDL_GetWindowID(window)!=inventory.window||!fresh(inventory.hit.born)||
      !occupied(inventory.hit)||current!=inventory.hit.state||width!=inventory.hit.width||height!=inventory.hit.height)return;}
  auto r=current.cells[inventory.hit.slot].rect;
  const int x=int((r.left+r.right)*.5*width),y=int((r.top+r.bottom)*.5*height);
  if(inventory.button==0){hoverOriginal(hwnd,x,y,width,height);return;}
  std::fprintf(stderr,"ios-inventory: action slot=%u button=%d point=%d,%d target=%d ticket=%u\n",inventory.hit.slot,inventory.button,x,y,bool(inventory.target),ticket);
  if(targetPhase){
   if(inventory.target&&inventoryTargetMode(read,current.ui)==inventory.mode){
    {std::lock_guard lock(mutex);if(!enabled)return;inventoryGuard=inventory;}
    if(!recomp::hle::PushNativeTargetTap(inventory.window,float(inventory.target->x),float(inventory.target->y),inventory.ticket)){
     std::lock_guard lock(mutex);if(inventoryGuard.ticket==inventory.ticket)inventoryGuard={};
    }
   }
   return;
  }
  recomp::hle::ClickNativeCommand(c,hwnd,proc,x,y,inventory.button);
  if(!inventory.target){
   std::lock_guard lock(mutex);
   if(enabled)inventoryFocus={inventory.hit,inventory.ticket,inventory.button,false,0,SDL_GetTicks()};
  }
  // TFT switches modes during its next update, not synchronously inside
  // WndProc. A refused item remains normal and expires without a ground click.
  if(inventory.target){
   inventory.mode=inventoryTargetMode(read,current.ui);
   std::lock_guard lock(mutex);
   if(enabled&&inventory.mode&&fresh(inventory.hit.born)){
    inventory.phase=InventoryPhase::AwaitTarget;inventory.ticket=nextID();inventoryPending=inventory;
   }
  }
  return;
 }
 const auto state=readState(read);uint64_t epoch=0;int button=1;bool heroRequest=false,motionRequest=false;std::optional<Point> aim;Lease::Hit hit;std::shared_ptr<const Snapshot> frame;
 {std::lock_guard lock(mutex);
  if(!pending.owns(ticket))return;
  hit=pending.consume(ticket,SDL_GetTicks(),state,0);frame=pendingFrame;
  pendingFrame.reset();
  auto* window=recomp::SdlWindowFor(hwnd);
  const bool valid=enabled&&(anchored||pendingHero)&&hit.valid&&frame&&window&&SDL_GetWindowID(window)==pendingWindow;
  heroRequest=pendingHero;motionRequest=pendingMotion;aim=pendingAim;pendingHero=false;pendingMotion=false;pendingAim.reset();
  pendingWindow=0;button=pendingButton;
  if(!valid||(motionRequest&&!ownedHero(read,state)))return;
  if(motionRequest){epoch=motionEpoch;motionFlight=ticket;}
 }
 struct EndMotion {uint32_t ticket;~EndMotion(){std::lock_guard lock(mutex);if(motionFlight==ticket)motionFlight=0;}} endMotion{motionRequest?ticket:0};
 // The request's state was compared in its entirety on this owner thread.
 // Use its current layout, and let the original UI validate cost/availability.
 int width=0,height=0;recomp::ClientAreaSize(hwnd,&width,&height);
 if(width!=frame->sourceWidth||height!=frame->sourceHeight)return;
 auto r=state.cells[hit.slot].rect;
 const int x=int((r.left+r.right)*.5*frame->sourceWidth),y=int((r.top+r.bottom)*.5*frame->sourceHeight);
 std::fprintf(stderr,"ios-command-popup: command slot=%u point=%d,%d ticket=%u button=%d\n",hit.slot,x,y,ticket,button);
 if(button==0)hoverOriginal(hwnd,x,y,width,height);
 else recomp::hle::ClickNativeCommand(c,hwnd,proc,x,y,button);
 if(heroRequest&&aim&&button==1){
  const auto mode=inventoryTargetMode(read,state.ui);
  std::lock_guard lock(mutex);if(enabled&&mode){skillGuard={};inventoryGuard={};recomp::hle::CancelNativeTargetTap();skillPending={nextID(),SDL_GetWindowID(recomp::SdlWindowFor(hwnd)),mode,SDL_GetTicks(),state,*aim,{},{state.cells[hit.slot].command[1],state.cells[hit.slot].command[2],state.cells[hit.slot].command[4]},motionRequest};if(motionRequest&&motionEpoch!=epoch)cancelMotionLocked();}
 }
 {std::lock_guard lock(mutex);image.reset();nextCapture=0;if(!motionRequest)heroImage.reset();nextHeroCapture=0;}
}
}
void cameraUpdated(uint32_t rectangle){
 static unsigned calls=0;
 {std::lock_guard lock(mutex);if(enabled&&(anchored||candidatePending)&&calls++<4)std::fprintf(stderr,"ios-command-camera: rectangle=%08x expected=%08x\n",rectangle,viewport+0x12c);}
 uint32_t ui=0,world=0;{std::lock_guard lock(mutex);if(!enabled)return;}
 if(read(0x6FAB4F80,ui)&&ui&&ui<=UINT32_MAX-0x3bf&&read(ui+0x3bc,world)&&world&&world<=UINT32_MAX-0x13b){
  if(rectangle!=world+0x12c)return;
 }else{
  std::lock_guard lock(mutex);if(!viewport||rectangle!=viewport+0x12c)return;
 }
 Camera value;value.rectangle=rectangle;value.born=SDL_GetTicks();uint32_t dev;
 auto values=[&](uint32_t p,uint32_t off,auto& out){if(!p||p>UINT32_MAX-off-uint32_t(out.size()*4))return false;for(unsigned i=0;i<out.size();++i){uint32_t bits;if(!read(p+off+i*4,bits))return false;out[i]=std::bit_cast<float>(bits);if(!std::isfinite(out[i]))return false;}return true;};
 std::array<double,4> r;
 if(!values(rectangle,0,r)||!read(0x6facbd40,dev)||!values(dev,0xfc,value.projection)||!values(dev,0x13c,value.view))return;
 value.viewport={r[1]/.8,1-r[2]/.6,r[3]/.8,1-r[0]/.6};
 std::lock_guard lock(mutex);worldCamera=value;
}
void install(){
 installPhysicalCameraWatch();
 {std::lock_guard lock(mutex);enabled=false;clear();}
 recomp::hle::nativeTargetTapValidator.store(validateTarget);
 selectedPickObserver.store(picked);recomp::hle::presentObserver.store(present);recomp::hle::nativeCommandHandler.store(dispatch);
}
void setEnabled(bool value){
 std::lock_guard lock(mutex);
 if(enabled==value)return;
 enabled=value;++captureEpoch;++teleportGeneration;teleport={};resetMotionLocked();heroImage.reset();nextHeroCapture=0;pendingHero=false;pendingMotion=false;pendingAim.reset();skillPending={};skillGuard={};inventoryGuard={};surfaceState={};minimapRect.reset();inventoryState={};surfaceBorn=0;inventoryPending={};inventoryFocus={};
 // Settings, editing and activation changes only suspend presentation. Keep
 // the selected identity; present() revalidates it before publishing new pixels.
 // Never keep an image or queued command across that suspension.
 if(!value){recomp::hle::CancelNativeTargetTap();image.reset();pending.reset();pendingWindow=0;pendingFrame.reset();nextCapture=0;}
}
void dismiss(){std::lock_guard lock(mutex);clear();}
std::shared_ptr<const Snapshot> latest(){
 std::lock_guard lock(mutex);if(!enabled||!image||SDL_GetTicks()<image->born||SDL_GetTicks()-image->born>750)return {};return image;
}
std::shared_ptr<const Snapshot> latestHero(){
 std::lock_guard lock(mutex);return enabled&&heroImage&&fresh(heroImage->born)?heroImage:nullptr;
}
static bool queueHeroCommandLocked(std::shared_ptr<const Snapshot> frame,unsigned slot,uint32_t window,std::optional<Point> target,int button,bool motion){
 if(slot>=12)return false;
 if(!enabled||!window||!frame||!heroImage||!frame->hero||frame->state!=heroImage->state||!fresh(frame->born)||
    frame->sourceWidth!=heroImage->sourceWidth||frame->sourceHeight!=heroImage->sourceHeight||
    inventoryPending.ticket||pendingWindow||(motion&&(skillPending.ticket||skillGuard.ticket||motionCancel.request.ticket||motionFlight||deferredSkill.frame))||(button!=0&&button!=1&&button!=3)||
    (target&&(button!=1||!contains(frame->world,*target))))return false;
 if(motion){const auto& cell=frame->state.cells[slot];if(!cell.occupied()||
  (cell.command[2]!=851986&&cell.command[2]!=851972))return false;}
 else {const auto slots=heroSlots(frame->state);if(std::find(slots.begin(),slots.end(),slot)==slots.end())return false;}
 const auto ticket=nextID();if(!pending.offer(ticket,slot,frame->born,frame->state))return false;
 pendingWindow=window;pendingFrame=frame;pendingButton=button;pendingHero=true;pendingMotion=motion;pendingAim=target;
 if(!recomp::hle::PushNativeCommand(window,ticket)){pending.reset();pendingWindow=0;pendingFrame.reset();pendingHero=false;pendingMotion=false;pendingAim.reset();return false;}
 cancelSkillLocked();return true;
}
static bool queueHeroCommand(std::shared_ptr<const Snapshot> frame,unsigned slot,uint32_t window,std::optional<Point> target,int button,bool motion){
 std::lock_guard lock(mutex);return queueHeroCommandLocked(std::move(frame),slot,window,target,button,motion);
}
namespace {
void advanceDeferred(){
 // Extraction and offer share the queue lock: newer explicit input either
 // revokes this deferred value or its resulting pending hero lease.
 std::lock_guard lock(mutex);if(motionCancel.request.ticket||motionFlight||!deferredSkill.frame)return;
 auto value=std::move(deferredSkill);deferredSkill={};
 queueHeroCommandLocked(value.frame,value.slot,value.window,value.target,value.button,false);
}
}
void suspendHeroMovement(){
 std::lock_guard lock(mutex);deferredSkill={};cancelMotionLocked();
 if(pendingHero){pending.reset();pendingFrame.reset();pendingWindow=0;pendingHero=false;pendingAim.reset();}
}
bool queueSkill(std::shared_ptr<const Snapshot> frame,unsigned slot,uint32_t window,std::optional<Point> target,int button){
 {
  std::lock_guard lock(mutex);cancelMotionLocked();
  if(motionCancel.request.ticket||motionFlight){
   if(!enabled||!window||!frame||!heroImage||!frame->hero||!fresh(frame->born)||frame->state!=heroImage->state||
      frame->sourceWidth!=heroImage->sourceWidth||frame->sourceHeight!=heroImage->sourceHeight||
      inventoryPending.ticket||pendingWindow||deferredSkill.frame||(button!=0&&button!=1&&button!=3)||
      (target&&(button!=1||!contains(frame->world,*target))))return false;
   const auto slots=heroSlots(frame->state);if(std::find(slots.begin(),slots.end(),slot)==slots.end())return false;
   deferredSkill={frame,slot,window,target,button};return true;
  }
 }
 return queueHeroCommand(std::move(frame),slot,window,target,button,false);
}
bool queueHeroMove(std::shared_ptr<const Snapshot> frame,uint32_t window,Point stick){
 if(!frame||!std::isfinite(stick.x)||!std::isfinite(stick.y))return false;
 const bool stop=std::hypot(stick.x,stick.y)<=.22;
 const auto slot=heroMotionSlot(frame->state,stop);if(!slot)return false;
 std::optional<Point> target;
 if(!stop){if(!frame->heroOrigin)return false;
  target=aimTarget(*frame->heroOrigin,stick,frame->world,double(frame->sourceWidth)/std::max(1,frame->sourceHeight));if(!target)return false;}
 return queueHeroCommand(std::move(frame),*slot,window,target,1,true);
}

bool surfaceMinimap(Point point){
 std::lock_guard lock(mutex);
 return enabled&&fresh(surfaceBorn)&&minimapRect&&contains(*minimapRect,point);
}
std::optional<State> surfaceCommand(Point point){
 std::lock_guard lock(mutex);const auto now=SDL_GetTicks();
 if(!enabled||!surfaceState.valid||now<surfaceBorn||now-surfaceBorn>750||!std::isfinite(point.x)||!std::isfinite(point.y))return {};
 for(const auto& cell:surfaceState.cells){const auto r=cell.rect;
  if(cell.occupied()&&point.x>=r.left&&point.x<r.right&&point.y>=r.top&&point.y<r.bottom)return surfaceState;
 }return {};
}
std::optional<InventoryHit> surfaceInventory(Point point){
 std::lock_guard lock(mutex);
 if(!enabled||!inventoryState.valid||!fresh(surfaceBorn)||inventoryWidth<=0||inventoryHeight<=0||inventoryWidth>8192||inventoryHeight>8192)return {};
 for(unsigned slot=0;slot<6;++slot){InventoryHit h{inventoryState,slot,surfaceBorn,inventoryWidth,inventoryHeight};
  if(occupied(h)&&contains(h.state.cells[slot].rect,point))return h;
 }return {};
}
std::optional<InventoryHit> refreshInventory(const InventoryHit& hit){
 std::lock_guard lock(mutex);
 if(!enabled||!fresh(surfaceBorn)||!occupied(hit)||inventoryState!=hit.state||
    inventoryWidth!=hit.width||inventoryHeight!=hit.height)return {};
 return InventoryHit{inventoryState,hit.slot,surfaceBorn,inventoryWidth,inventoryHeight};
}
int inventoryTargetAction(){
 std::lock_guard lock(mutex);
 return enabled&&inventoryFocus.targeting&&fresh(inventoryFocus.observed)?inventoryFocus.button:0;
}
bool queueInventory(const InventoryHit& hit,uint32_t window,std::optional<Point> target,int button){
 std::lock_guard lock(mutex);
 if(inventoryPending.ticket&&!fresh(inventoryPending.hit.born))inventoryPending={};
 if((button!=0&&button!=1&&button!=3)||(button!=3&&target)||!enabled||!window||inventoryPending.ticket||pendingWindow||!occupied(hit)||!fresh(hit.born)||
    hit.state!=inventoryState||hit.width!=inventoryWidth||hit.height!=inventoryHeight||
    hit.width<=0||hit.height<=0||(target&&!inventoryDestination(hit,*target)))return false;
 inventoryGuard={};recomp::hle::CancelNativeTargetTap();
 const auto ticket=nextID();inventoryPending={ticket,window,hit,target};
 inventoryPending.button=button;
 if(!recomp::hle::PushNativeCommand(window,ticket)){inventoryPending={};return false;}
 cancelSkillLocked();return true;
}
void cancelTeleport(){std::lock_guard lock(mutex);++teleportGeneration;teleport={};}
bool teleportArmed(){
 std::lock_guard lock(mutex);
 if(!enabled||!teleport.armed)return false;
 const auto session=gameCheats.snapshot();
 if(session.availability!=CheatAvailability::Ready||session.epoch!=teleport.epoch||
    !heroImage||!fresh(heroImage->born)||heroImage->state.ui!=teleport.ui||
    heroImage->state.selection.count!=1||heroImage->state.selection.units[0]!=teleport.unit){teleport={};return false;}
 return true;
}
bool armTeleport(uint32_t window){
 std::lock_guard lock(mutex);++teleportGeneration;teleport={};
 const auto session=gameCheats.snapshot();uint32_t game=0;
 if(!enabled||!window||session.availability!=CheatAvailability::Ready||!heroImage||
    !fresh(heroImage->born)||!ownedHero(read,heroImage->state)||!read(0x6FAB65F4,game)||!game)return false;
 cancelMotionLocked();cancelSkillLocked();inventoryPending={};inventoryGuard={};
 pending.reset();pendingFrame.reset();pendingWindow=0;pendingHero=false;pendingMotion=false;pendingAim.reset();
 teleport.generation=teleportGeneration;
 teleport.armed=true;teleport.window=window;teleport.game=game;teleport.ui=heroImage->state.ui;
 teleport.epoch=session.epoch;teleport.unit=heroImage->state.selection.units[0];return true;
}
bool queueTeleport(uint32_t window,Point point){
 if(!teleportArmed())return false;
 std::lock_guard lock(mutex);
 if(!teleport.armed||window!=teleport.window||!heroImage||!contains(heroImage->world,point)||
    (minimapRect&&contains(*minimapRect,point))||!fresh(worldCamera.born))return false;
 teleport.point=point;teleport.camera=worldCamera;teleport.born=SDL_GetTicks();teleport.ticket=nextID();
 if(!recomp::hle::PushNativeCommand(window,teleport.ticket)){teleport.ticket=0;return false;}
 teleport.armed=false;return true;
}
bool queueTownPortal(uint32_t window){
 std::optional<InventoryHit> scroll;
 {
  std::lock_guard lock(mutex);
  for(unsigned slot=0;slot<6;++slot){
   InventoryHit hit{inventoryState,slot,surfaceBorn,inventoryWidth,inventoryHeight};
   if(hit.state.cells[slot].type==0x73747770&&occupied(hit)){scroll=hit;break;}
  }
 }
 // queueInventory revalidates the complete snapshot after releasing the lock.
 return scroll&&queueInventory(*scroll,window,std::nullopt,1);
}
bool queue(std::shared_ptr<const Snapshot> frame,unsigned slot,uint32_t window,int button){
 std::lock_guard lock(mutex);
 if(inventoryPending.ticket||(button!=0&&button!=1&&button!=3)||!enabled||!anchored||!window||!image||!frame||frame->state!=image->state||
    frame->sourceWidth!=image->sourceWidth||frame->sourceHeight!=image->sourceHeight||
    SDL_GetTicks()<frame->born||SDL_GetTicks()-frame->born>750)return false;
 const auto ticket=nextID();
 if(!pending.offer(ticket,slot,frame->born,frame->state))return false;
 pendingWindow=window;pendingFrame=frame;pendingButton=button;
 if(!recomp::hle::PushNativeCommand(window,ticket)){pending.reset();pendingWindow=0;pendingFrame.reset();return false;}
 cancelSkillLocked();return true;
}
}
