#include "CommandPopup.h"
#include "CommandReadback.h"
#include "GameCheats.h"
#include "inventory_fixture.h"
#include "runtime/runtime.h"
#include "runtime/hle/present.h"
#include "runtime/hle/native_command_event.h"
#include "runtime/hle/native_touch_event.h"
#include "runtime/hle/native_runtime_options.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <stdexcept>
#include <functional>
using namespace refrozen::ios::popup;
std::map<uint32_t,uint32_t> memory;
uint64_t now=1000;SDL_Event pushed{};bool pushOK=true;unsigned worldClicks=0;
unsigned commandGridReads=0;
bool secondWindowAvailable=false;
extern "C" Uint64 SDL_GetTicks(){return now;}
extern "C" Uint64 SDL_GetTicksNS(){return now*1000000;}
extern "C" Uint32 SDL_RegisterEvents(int){static Uint32 type=0x9000;return type++;}
extern "C" bool SDL_PushEvent(SDL_Event* e);
extern "C" SDL_WindowID SDL_GetWindowID(SDL_Window* window){return window==reinterpret_cast<SDL_Window*>(1)?7:8;}
extern "C" bool SDL_GetWindowSize(SDL_Window*,int* w,int* h){*w=1180;*h=820;return true;}
namespace recomp::gfx {Presentation presentation{2360,1640,2400,1800,{20,80,2380,1720}};Presentation LastPresentation(){return presentation;}}
bool dropAllowed=true,deferDrop=false,holdTargetMode=false;
unsigned escapes=0;std::function<void()> duringClick;
bool teleportNetwork=false,teleportReplay=false,terrainOK=true,teleportThrow=false;
unsigned relocations=0,terrainPicks=0,stops=0;float teleportX=0,teleportY=0;
std::function<void()> duringTerrain;
int hitButton=0;unsigned clicked=0;int hitX=0,hitY=0;
namespace recomp {
uint32_t CallGuest(Ctx& c,uint32_t proc,std::initializer_list<uint32_t> args){
 if(proc==0x6F53E670||proc==0x6F53F160){c.eax=proc==0x6F53E670?teleportNetwork:teleportReplay;return c.eax;}
 if(proc==0x6F397900){
  auto a=args.begin();
  if(args.size()!=5||c.ecx!=0x35000||std::abs(std::bit_cast<float>(a[0])-.4f)>1e-6||std::abs(std::bit_cast<float>(a[1])-.36f)>1e-6||a[3]!=1||a[4]!=0||memory[a[2]]!=2||memory[a[2]+4]!=2)abort();
  ++terrainPicks;memory[a[2]+0x10]=std::bit_cast<uint32_t>(1234.f);memory[a[2]+0x14]=std::bit_cast<uint32_t>(-567.f);
  if(duringTerrain){auto f=std::move(duringTerrain);duringTerrain={};f();}
  if(teleportThrow)throw std::runtime_error("terrain fault");c.eax=terrainOK?2:0;return c.eax;
 }
 if(proc==0x6F2A4B80){if(c.ecx!=0x7000||args.size()!=1||*args.begin()!=1)abort();++stops;return 0;}
 if(proc==0x6F2A5D50){
  auto a=args.begin();if(c.ecx!=0x7000||args.size()!=10||a[2]!=1||a[3]!=1||a[4]!=0xffffffff||a[5]||a[6]||a[7]||a[8]!=0xffffffff||a[9])abort();
  teleportX=std::bit_cast<float>(memory[a[0]]);teleportY=std::bit_cast<float>(memory[a[1]]);++relocations;c.esp=1;c.eax=99;return 0;
 }
 if(proc!=0x1234||args.size()!=4)abort();auto a=args.begin();if(a[0]!=1||a[2]!=27||(a[1]!=0x100&&a[1]!=0x101))abort();
 if(a[1]==0x100){++escapes;memory[0x11b4]=0x9000;}c.eax=999;c.esp=3;return 0;
}
uint32_t Rd32(uint32_t p){return memory.at(p);}
void Wr32(uint32_t p,uint32_t v){memory[p]=v;}
void* g_proc=reinterpret_cast<void*>(1);
bool EvalGuestExpr(const char* text,uint32_t* v){unsigned p;if(sscanf(text,"[0x%x]",&p)!=1||!memory.count(p))return false;if(p==0x2124)++commandGridReads;*v=memory[p];return true;}
SDL_Window* SdlWindowFor(uint32_t hwnd){return hwnd==1||(hwnd==2&&secondWindowAvailable)?reinterpret_cast<SDL_Window*>(uintptr_t(hwnd)):nullptr;}
void ClientAreaSize(uint32_t,int* w,int* h){*w=2360;*h=1640;}
namespace hle {void ClickNativeCommand(Ctx&,uint32_t hwnd,uint32_t proc,int x,int y,int button){hitButton=button;if(hwnd!=1||proc!=0x1234)abort();++clicked;hitX=x;hitY=y;if(button==3&&x==1283&&dropAllowed&&!deferDrop)memory[0x11b4]=0x9004;if(button==1)memory[0x11b4]=0x9000;if(duringClick){auto f=std::move(duringClick);duringClick={};f();}}}
}
extern "C" bool SDL_PushEvent(SDL_Event* e){
 if(!pushOK)return false;
 pushed=*e;
 if(e->type==recomp::hle::NativeTargetTapType()){
  ++worldClicks;++clicked;hitButton=1;hitX=int(recomp::hle::NativeTargetData(*e).x*2360);hitY=int(recomp::hle::NativeTargetData(*e).y*1640);if(!holdTargetMode)memory[0x11b4]=0x9000;
 }
 return true;
}
void check(bool b,const char* s){if(!b){fprintf(stderr,"FAIL %s\n",s);exit(1);}}
struct Device:recomp::gfx::Device {
 unsigned copies=0,syncCopies=0,starts=0,drops=0;bool change=false,ready=true;
 std::map<uint32_t,recomp::gfx::Rect> pending;std::function<void()> duringCopy;
 uint32_t StartReadBack(const recomp::gfx::Rect& r) override {check(pending.empty(),"at most one pending GPU copy");pending[++starts]=r;return starts;}
 bool ReadBackReady(uint32_t t) override {return pending.count(t)&&ready;}
 void FinishReadBack(uint32_t t,void* dst,uint32_t pitch,recomp::gfx::Format fmt) override {
  check(pending.count(t),"ticket consumed exactly once");auto r=pending.at(t);pending.erase(t);
  if(!dst){++drops;return;}check(ready,"unfinished GPU copy never waited on");copy(r,dst,pitch,fmt);
 }

 void ReadBack(const recomp::gfx::Rect& r,void* dst,uint32_t pitch,recomp::gfx::Format) override {
  ++syncCopies;copy(r,dst,pitch,recomp::gfx::Format::X8R8G8B8);
 }
 void copy(const recomp::gfx::Rect& r,void* dst,uint32_t pitch,recomp::gfx::Format){
  ++copies;check(r.left>=0&&r.top>=0&&r.right<=2360&&r.bottom<=1640,"bounded source ROI");
  check(pitch==uint32_t((r.right-r.left)*4),"tight pitch");memset(dst,0x75,size_t(pitch)*(r.bottom-r.top));
  if(change)memory[0x7010]++;
  if(duringCopy){auto f=std::move(duringCopy);duringCopy={};f();}
 }
};
int main(){
 popupFixture(memory);install();install();check(recomp::hle::nativePhysicalCameraObserver.load()!=nullptr,"physical camera observer installed");Device dev;recomp::Ctx c{};c.eax=123;c.esp=0x10000;
 auto pick=[](uint32_t target=0x7000){selectedPickObserver.load()(target,std::bit_cast<uint32_t>(.4f),std::bit_cast<uint32_t>(.3f),0x11000);};
 int outputWidth=2360,outputHeight=1640;
 auto present=[&]{cameraUpdated(0x1112c);recomp::hle::presentObserver.load()(dev,outputWidth,outputHeight);};
 auto dispatch=[&](uint32_t hwnd=1){recomp::hle::nativeCommandHandler.load()(c,hwnd,0x1234,uint32_t(pushed.user.code));};
 setEnabled(true);const auto surfaceReads=commandGridReads;present();
 check(commandGridReads-surfaceReads==1,"one surface sample shares command state with inventory");
 check(surfaceMinimap({.1,.85}),"minimap navigation uses original frame without overhead anchor");
 check(!surfaceMinimap({.5,.5})&&!surfaceMinimap({NAN,.85}),"world and nonfinite points reject minimap");
 now+=751;check(!surfaceMinimap({.1,.85}),"expired minimap frame rejected");
 present();auto hud=surfaceCommand({.82,.92});
 check(bool(hud),"HUD hold available without overhead anchor");
 check(!surfaceCommand({.5,.5})&&!surfaceCommand({NAN,.92}),"world and nonfinite points reject HUD hold");
 now+=751;check(!surfaceCommand({.82,.92}),"expired HUD state rejected");
 setEnabled(false);now=1000;
 pick();present();check(dev.copies==0&&!latest(),"disabled hook does not read back");
 setEnabled(true);memory[0x7100]=0x6F931934;memory[0x710c]=22;memory[0x7110]=43;memory[0x7128]=memory[0x7028];pick(0x7100);present();check(dev.copies==0,"unselected object cannot anchor");
 memory[0x11b4]=0x9004;pick();present();check(!latest(),"mouse-down temporary mode waits for release");memory[0x11b4]=0x9000;now+=20;present();check(bool(latest()),"release normal mode anchors selected target");dismiss();dev.copies=0;
 pick();present();auto first=latest();check(first&&first->state.valid&&first->bgra->size()<2360*1640*4,"production ROI snapshot");
 check(std::abs(first->anchor.y-.4)<1e-7,"bridge uses actual model roof not tapped center");
 check(first->commands[0].name=="Train Peasant"&&first->commands[0].costs[0]==75&&first->commands[0].costs[3]==1,"production capture copies original title and cost");
 now=1100;present();check(dev.copies==1,"capture limited to four Hz");
 memory[0xe08c]=std::bit_cast<uint32_t>(1.f);now=1115;present();auto moved=latest();
 check(moved&&moved->id==first->id&&std::abs(moved->anchor.y-.35)<1e-7,"roof position updates between pixel captures");
 check(moved->bgra==first->bgra,"moving panel shares immutable pixels without frame copies");
 memory[0xe08c]=std::bit_cast<uint32_t>(0.f);now=1130;present();
 check(queue(first,6,7),"original command queued");check(!queue(first,6,7),"bounded pending queue");dispatch();
 check(hitButton==1,"short popup tap retains left button");
 check(clicked==1&&hitX==2050&&hitY==1503,"correct row-column original HUD point");
 check(c.eax==123&&c.esp==0x10000,"bridge does not change registers");dispatch();check(clicked==1,"duplicate event ignored");
 now=1300;present();auto frame=latest();check(frame&&queue(frame,1,7),"second request");memory[0x7010]++;dispatch();check(clicked==1,"stale generation rejected at actual callback");memory[0x7010]--;
 now=1600;present();frame=latest();check(queue(frame,2,7),"third request");now+=751;dispatch();check(clicked==1,"expired request rejected");
 present();frame=latest();check(frame&&queue(frame,0,7),"fourth request");memory[0xb168]++;dispatch();check(clicked==1,"changed original command content rejected");memory[0xb168]--;
 now+=300;present();frame=latest();check(queue(frame,0,7),"wrong window candidate");dispatch(2);check(clicked==1,"missing window rejected");
 now+=300;present();frame=latest();pushOK=false;check(!queue(frame,0,7),"SDL failure reported");pushOK=true;check(queue(frame,0,7),"failed push releases lease");dispatch();check(clicked==2,"subsequent valid input works");
 dismiss();check(!latest(),"camera/editor dismissal clears image");
 pick();dev.change=true;present();check(!latest(),"selection changed during readback cannot publish");dev.change=false;
 pick();now+=300;present();check(bool(latest()),"reselection restores panel");memory[0x11b4]=0x9004;now+=300;present();check(!latest(),"target placement hides panel");
 // A target cursor, pause screen or transient grid rebuild suppresses commands,
 // but returning to the same selection must not require another world pick.
 memory[0x11b4]=0x9000;now+=300;present();
 check(bool(latest()),"normal selection restores popup without another pick");
 frame=latest();check(queue(frame,0,7),"request before temporary mode");
 memory[0x11b4]=0x9004;now+=300;present();
 check(!latest()&&!queue(frame,0,7),"temporary mode hides and rejects old image");
 memory[0x11b4]=0x9000;now+=300;present();
 check(bool(latest()),"second normal-mode return restores popup");
 const auto beforeOldDispatch=clicked;dispatch();
 check(clicked==beforeOldDispatch,"temporary mode cancels outstanding command");
 frame=latest();check(queue(frame,6,7,0),"inspect request accepted");const auto beforeInspect=clicked;dispatch();
 check(clicked==beforeInspect&&pushed.type==SDL_EVENT_MOUSE_MOTION&&pushed.motion.which==recomp::hle::nativeHUDPointer&&pushed.motion.state==0,"inspection emits hover without click");
 check(std::abs(pushed.motion.x-float(2070.*1179/2400))<.01&&std::abs(pushed.motion.y-float(1583.*819/1800))<.01,"inspection hover accounts for Retina and letterbox");
 now+=300;present();frame=latest();check(queue(frame,6,7,0),"stale inspection queued");memory[0xb168]++;pushed.type=0;dispatch();
 check(pushed.type==0&&clicked==beforeInspect,"inspection rechecks complete owner state");memory[0xb168]--;
 now+=300;present();frame=latest();check(queue(frame,6,7,0),"resized inspection queued");recomp::gfx::presentation.src_w++;pushed.type=0;dispatch();
 check(pushed.type==0&&clicked==beforeInspect,"inspection rejects mismatched presentation");recomp::gfx::presentation.src_w--;
 memory[0xb054]=0;now+=300;present();check(!latest(),"rebuilding grid hides popup");
 memory[0xb054]=1;now+=300;present();check(bool(latest()),"rebuilt grid restores popup without another pick");
 memory[0x7010]++;now+=300;present();check(!latest(),"changed selection discards anchor");
 memory[0x7010]--;now+=300;present();check(!latest(),"discarded selection cannot revive old anchor");
 pick();now+=300;present();frame=latest();check(bool(frame),"fresh selection before overlay suspension");
 check(queue(frame,0,7),"command queued before overlay suspension");
 const auto beforeSuspension=clicked;
 setEnabled(false);check(!latest(),"background/keyboard hide");
 now+=1000;present();check(!latest(),"disabled overlay cannot recapture commands");
 setEnabled(true);present();check(bool(latest()),"same selection restores after overlay suspension without another pick");
 dispatch();check(clicked==beforeSuspension,"overlay suspension cancels outstanding command");
 setEnabled(false);memory[0x7010]++;now+=1000;setEnabled(true);present();
 check(!latest(),"selection changed while suspended rejects old anchor");
 memory[0x7010]--;now+=300;present();check(!latest(),"old selection cannot revive after suspended identity mismatch");
 now+=300;pick();present();frame=latest();check(frame&&queue(frame,6,7,3),"right popup hold queued");
 auto beforeRight=clicked;dispatch();check(clicked==beforeRight+1&&hitButton==3,"right popup hold reaches original helper");
 now+=300;present();frame=latest();check(!queue(frame,6,7,2),"middle popup command rejected");
 setEnabled(false);check(!surfaceCommand({.82,.92}),"suspension cancels HUD hold");
 check(!latest(),"background/keyboard hide");
 setEnabled(true);popupFixture(memory);now+=300;pick();present();frame=latest();
 check(frame&&queue(frame,0,7),"descriptor replacement test queued");
 const auto beforeReplacement=clicked;memory[0x50008]=0xD000F;dispatch();
 check(clicked==beforeReplacement,"in place original order change rejected by owner");
 memory[0xB094]=0;memory[0xB190]=0;now+=300;present();frame=latest();
 check(frame&&!queue(frame,0,7),"empty command rejected by production queue");
 check(!surfaceCommand({.76,.89}),"empty original HUD cell rejects touch command");
 setEnabled(false);
 inventoryFixture(memory);setEnabled(true);now+=300;present();
 auto item=surfaceInventory({.55,.77});check(bool(item),"inventory sampled without overhead anchor");
 check(!surfaceInventory({.5,.5}),"world not mistaken for inventory");
 auto beforeInventory=clicked;
 check(queueInventory(*item,7,std::nullopt,0),"inventory inspection queues hover");pushed.type=0;dispatch();
 check(clicked==beforeInventory&&pushed.type==SDL_EVENT_MOUSE_MOTION&&pushed.motion.which==recomp::hle::nativeHUDPointer&&pushed.motion.state==0,"inventory inspection never clicks");
 check(std::abs(pushed.motion.x-float((20.+1283.)*1179/2400))<.01&&std::abs(pushed.motion.y-float((80.+1270.)*819/1800))<.01,"inventory hover uses original slot and fitted Retina presentation");
 check(!queueInventory(*item,7,Point{.5,.5},0)&&!queueInventory(*item,7,Point{.5,.5},1)&&!queueInventory(*item,7,std::nullopt,2),"inventory hover and use reject targets and middle button");
 check(queueInventory(*item,7),"tap inventory queues original drop");check(!queueInventory(*item,7),"one inventory request outstanding");dispatch();
 check(clicked==beforeInventory+1&&hitButton==3&&hitX==1283&&hitY==1270,"inventory tap reaches original right slot");dispatch();check(clicked==beforeInventory+1,"inventory duplicate ignored");
 memory[0x11b4]=0x9000;now+=100;present();item=surfaceInventory({.55,.77});
 check(queueInventory(*item,7,Point{.5,.5}),"inventory dispatch consumes pending request");dispatch();
 check(clicked==beforeInventory+2&&hitButton==3,"drag waits for a presented target mode");
 now+=16;present();dispatch();
 check(clicked==beforeInventory+3&&hitButton==1&&hitX==1180&&hitY==820,"inventory drag ends at original left target");
 check(worldClicks==1,"inventory target uses atomic normal input rather than HUD helper");
 now+=100;present();item=surfaceInventory({.55,.77});
 check(!queueInventory(*item,7,Point{.4,.9}),"inventory drag never targets unrelated HUD");
 check(queueInventory(*item,7),"inventory stale generation queued");memory[0x40074]++;dispatch();check(clicked==beforeInventory+3,"owner rejects changed inventory reference");memory[0x40074]--;
 check(queueInventory(*item,7),"inventory expiry queued");now+=751;dispatch();check(clicked==beforeInventory+3,"owner rejects expired inventory transaction");
 present();item=surfaceInventory({.55,.77});check(bool(item),"fresh inventory after expiry");
 check(queueInventory(*item,7),"inventory suspension queued");setEnabled(false);dispatch();check(clicked==beforeInventory+3,"background cancels inventory transaction");
 setEnabled(true);now+=100;present();item=surfaceInventory({.55,.77});pushOK=false;check(!queueInventory(*item,7),"inventory event push failure");pushOK=true;
 check(queueInventory(*item,7),"inventory failed push releases pending request");dispatch(2);check(clicked==beforeInventory+3,"inventory wrong window rejected");
 check(queueInventory(*item,8),"inventory other SDL window candidate");dispatch();check(clicked==beforeInventory+3,"inventory wrong window rejected");
 check(queueInventory(*item,7,Point{.5,.5}),"inventory targeting transition candidate");memory[0x11b4]=0x9004;dispatch();check(clicked==beforeInventory+3,"target mode prevents inventory dispatch");
 memory[0x11b4]=0x9000;now+=100;present();item=surfaceInventory({.55,.77});dropAllowed=false;
 check(queueInventory(*item,7,Point{.5,.5}),"restricted item queued for original validation");dispatch();
 check(clicked==beforeInventory+4&&hitButton==3,"original refusal never emits stray ground move");
 setEnabled(true);check(bool(surfaceInventory({.55,.77})),"repeated enabled refresh preserves sampled inventory");
 // The actual TFT right-slot path queues its target transition for an update.
 auto deferred=[&]{setEnabled(false);inventoryFixture(memory);setEnabled(true);dropAllowed=true;deferDrop=true;now+=100;present();return surfaceInventory({.55,.77});};
 item=deferred();unsigned start=clicked;
 check(queueInventory(*item,7,Point{.5,.5}),"deferred inventory queued");dispatch();
 now+=16;present();dispatch();check(clicked==start+1,"normal mode never confirms a deferred drop");
 memory[0x11b4]=0x9004;now+=16;present();dispatch();
 check(clicked==start+2&&hitButton==1,"deferred target completes after original update");
 dispatch();check(clicked==start+2,"deferred target ticket consumed once");
 item=deferred();start=clicked;check(queueInventory(*item,7,Point{.5,.5}),"deferred identity candidate");dispatch();
 memory[0x11b4]=0x9004;now+=16;present();memory[0x40074]++;dispatch();
 check(clicked==start+1,"deferred dispatch rechecks item generation");
 item=deferred();start=clicked;check(queueInventory(*item,7,Point{.5,.5}),"deferred changed presentation candidate");dispatch();
 const auto previousTicket=pushed.user.code;memory[0x11b4]=0x9004;memory[0x40074]++;now+=16;present();
 check(pushed.user.code==previousTicket,"deferred presentation rejects changed item before queue");dispatch();
 check(clicked==start+1,"changed item cannot receive delayed target");
 item=deferred();start=clicked;check(queueInventory(*item,7,Point{.5,.5}),"deferred timeout candidate");dispatch();
 now+=751;present();memory[0x11b4]=0x9004;present();dispatch();
 check(clicked==start+1,"deferred transition expires without ground click");
 item=deferred();start=clicked;check(queueInventory(*item,7,Point{.5,.5}),"deferred wrong controller candidate");dispatch();
 memory[0x11b4]=0x9010;now+=16;present();memory[0x11b4]=0x9004;present();dispatch();
 check(clicked==start+1,"unrelated modal controller cancels deferred target");
 item=deferred();start=clicked;check(queueInventory(*item,7,Point{.5,.5}),"deferred target push candidate");dispatch();
 memory[0x11b4]=0x9004;pushOK=false;now+=16;present();pushOK=true;present();dispatch();
 check(clicked==start+1,"failed deferred event never replays target");
 item=deferred();start=clicked;check(queueInventory(*item,7,Point{.5,.5}),"deferred suspension candidate");dispatch();
 setEnabled(false);memory[0x11b4]=0x9004;setEnabled(true);present();dispatch();
 check(clicked==start+1,"suspension cancels deferred target");
 auto guarded=[&]{holdTargetMode=true;item=deferred();check(queueInventory(*item,7,Point{.5,.5}),"guard candidate queued");dispatch();memory[0x11b4]=0x9004;now+=16;present();dispatch();};
 guarded();auto validate=recomp::hle::nativeTargetTapValidator.load();
 auto token=recomp::hle::NativeTargetData(pushed).token;
 check(validate&&validate(7,uint32_t(token)),"paced target revalidates original inventory at press");
 memory[0x40074]++;
 check(!validate(7,uint32_t(token)),"changed item blocks delayed target at press");
 guarded();token=recomp::hle::NativeTargetData(pushed).token;now+=751;
 check(!validate(7,uint32_t(token)),"expired item blocks delayed target at press");
 guarded();token=recomp::hle::NativeTargetData(pushed).token;memory[0x11b4]=0x9000;
 check(!validate(7,uint32_t(token)),"cancelled original mode blocks delayed target");
 guarded();token=recomp::hle::NativeTargetData(pushed).token;memory[0x9004]++;
 check(!validate(7,uint32_t(token)),"target controller class blocks delayed target");
 guarded();token=recomp::hle::NativeTargetData(pushed).token;dismiss();
 check(!validate(7,uint32_t(token)),"dismissal blocks delayed target at press");
 item=deferred();start=clicked;
 check(queueInventory(*item,7,std::nullopt,0),"stale inventory inspection candidate");memory[0x40074]++;pushed.type=0;dispatch();
 check(clicked==start&&pushed.type==0,"inventory inspection rechecks item generation");
 item=deferred();start=clicked;
 check(!queueInventory(*item,7,Point{.55,.77}),"inventory same slot never starts drop");
 check(queueInventory(*item,7,Point{.59,.77}),"other inventory slot queues rearrange");dispatch();
 memory[0x11b4]=0x9004;now+=16;present();dispatch();
 check(clicked==start+2&&hitButton==1&&std::abs(hitX-int(.59*2360))<=1&&std::abs(hitY-int(.77*1640))<=1,"rearrange target uses paced original input");
 item=deferred();memory[0x32008]=0;memory[0x4007c]=memory[0x40080]=UINT32_MAX;now+=100;present();item=surfaceInventory({.55,.77});start=clicked;
 check(queueInventory(*item,7,Point{.59,.77}),"empty destination queues rearrange");dispatch();
 memory[0x11b4]=0x9004;now+=16;present();memory[0x32008]=123;dispatch();
 check(clicked==start+1,"rearrange rechecks destination before target");

 // Recall resolves the original standard scroll wherever the player put it.
 auto portalFixture=[&](unsigned slot){setEnabled(false);inventoryFixture(memory);
  memory[0x32000+slot*8]=0x73747770;setEnabled(true);now+=300;present();};
 setEnabled(false);inventoryFixture(memory);setEnabled(true);now+=300;present();
 check(!queueTownPortal(7),"town portal requires standard scroll");
 for(unsigned slot=0;slot<6;++slot){
  portalFixture(slot);auto before=clicked;auto targets=worldClicks;
  check(queueTownPortal(7),"town portal resolves all six inventory slots");
  check(!queueTownPortal(7),"town portal allows one pending request");dispatch();
  check(clicked==before+1&&hitButton==1&&std::abs(hitX-int((.435+.04*(slot%2))/.8*2360))<=1&&std::abs(hitY-int((1-(.135-.035*(slot/2))/.6)*1640))<=1,"town portal uses original left slot without synthesizing target");
  dispatch();now+=16;present();dispatch();
  check(clicked==before+1&&worldClicks==targets,"town portal never replays or chooses destination");
 }
 portalFixture(5);memory[0x40070+5*12]=memory[0x40074+5*12]=UINT32_MAX;now+=100;present();
 check(!queueTownPortal(7),"town portal requires live item reference");
 portalFixture(5);now+=751;check(!queueTownPortal(7),"town portal rejects expired cache");
 portalFixture(5);check(!queueTownPortal(0),"town portal rejects missing window");
 pushOK=false;check(!queueTownPortal(7),"town portal reports enqueue failure");pushOK=true;
 start=clicked;check(queueTownPortal(7),"town portal enqueue recovers");memory[0x32028]=0x73746f70;dispatch();
 check(clicked==start,"town portal owner rejects replaced scroll");
 portalFixture(5);start=clicked;check(queueTownPortal(7),"town portal changed selection candidate");memory[0x7010]++;dispatch();
 check(clicked==start,"town portal owner rejects changed selection");
 portalFixture(5);check(queueTownPortal(8),"town portal other window candidate");dispatch();
 check(clicked==start,"town portal owner rejects wrong window");
 portalFixture(5);setEnabled(false);check(!queueTownPortal(7),"town portal disabled overlay rejects use");

 // Hero skill snapshots have no dependence on a roof pick, and dispatch only
 // real current command cells. These paths execute production CommandPopup.cpp.
 auto heroFixture=[&]{setEnabled(false);inventoryFixture(memory);memory[0x7030]=0x48616d67;memory[0x705c]=0;memory[0x7058]=0;
  for(unsigned i=0;i<9;++i)memory[0x9010+i*4]=0x100+i;
  memory[0x50708]=851972;memory[0x53808]=852122; // slot8's original order descriptor
  memory[0x9010]=memory[0x53804];memory[0x9014]=memory[0x53808];memory[0x9018]=memory[0x53810];
  setEnabled(true);now+=300;cameraUpdated(0x3512c);present();};
 heroFixture();auto hero=latestHero();
 check(hero&&hero->hero&&hero->heroOrigin,"hero skills captured automatically without a world pick");
 check(hero->commands[8].name=="Train Peasant"&&hero->commands[8].costs[0]==75,"hero capture copies original title and cost");
 check(!latest(),"automatic hero dock does not fabricate overhead popup");
 auto stableGridReads=commandGridReads;
 for(unsigned tick=0;tick<5;++tick){now+=16;present();}
 fprintf(stderr,"stable hero five ticks grid reads=%u\n",commandGridReads-stableGridReads);
 check(commandGridReads==stableGridReads,"stable hero ticks avoid full command grid before capture deadline");
 auto heroCopies=dev.copies;now+=100;present();check(dev.copies==heroCopies,"hero pixel capture bounded to four Hz");
 auto copyFields=[&](uint32_t from,uint32_t to,uint32_t bytes){
  std::vector<std::pair<uint32_t,uint32_t>> fields;
  for(const auto& [address,value]:memory)if(address>=from&&address<from+bytes)fields.emplace_back(to+address-from,value);
  for(const auto& [address,value]:fields)memory[address]=value;
 };
 heroFixture();auto previousHero=latestHero();++memory[0x7010];now+=16;present();
 check(latestHero()&&latestHero()->id!=previousHero->id&&latestHero()->state.selection.units[0].generation==43,"hero generation changes refresh on next frame");
 heroFixture();memory[0x7058]=1;now+=16;present();check(!latestHero(),"hero ownership loss hides dock on next frame");
 heroFixture();previousHero=latestHero();memory[0x3028]=1;memory[0x305c]=0x4000;memory[0x7058]=1;now+=16;present();
 check(latestHero()&&latestHero()->id!=previousHero->id,"local player changes refresh on next frame");
 heroFixture();previousHero=latestHero();memory[0x1214]=memory[0x11b4]=0x9100;now+=16;present();
 check(latestHero()&&latestHero()->id!=previousHero->id,"normal controller changes refresh on next frame");
 heroFixture();memory[0x11b4]=0x9100;now+=16;present();check(!latestHero(),"non-normal controller immediately hides old dock");
 heroFixture();previousHero=latestHero();copyFields(0x3000,0x43000,0x100);memory[0x6FAB65F4]=0x43000;now+=16;present();
 check(latestHero()&&latestHero()->id!=previousHero->id,"game identity changes refresh on next frame");
 heroFixture();previousHero=latestHero();copyFields(0x4000,0x44000,0x40);memory[0x3058]=0x44000;now+=16;present();
 check(latestHero()&&latestHero()->id!=previousHero->id,"player object changes refresh on next frame");
 heroFixture();previousHero=latestHero();copyFields(0x1000,0x45000,0x400);memory[0x6FAB4F80]=0x45000;now+=16;present();
 check(latestHero()&&latestHero()->state.ui==0x45000&&latestHero()->id!=previousHero->id,"map UI changes refresh on next frame");
 heroFixture();previousHero=latestHero();outputWidth=2000;outputHeight=1400;now+=16;present();
 check(latestHero()&&latestHero()->sourceWidth==2000&&latestHero()->sourceHeight==1400&&latestHero()->id!=previousHero->id,"drawable size changes refresh on next frame");
 outputWidth=2360;outputHeight=1640;
 heroFixture();previousHero=latestHero();memory[0x53808]=852123;now+=249;present();
 check(latestHero()->id==previousHero->id,"unchanged owner retains pixels until capture deadline");
 now+=1;present();check(latestHero()&&latestHero()->id!=previousHero->id&&latestHero()->state.cells[8].command[2]==852123,"hero command changes appear within capture deadline");
 heroFixture();previousHero=latestHero();dev.duringCopy=[&]{copyFields(0x3000,0x43000,0x100);memory[0x6FAB65F4]=0x43000;};
 now+=250;present();check(!latestHero(),"owner change during readback rejects stale hero capture");
 heroFixture();hero=latestHero();
 auto castStart=clicked;
 check(queueSkill(hero,8,7,Point{.6,.4}),"hero drag requests real ability slot");dispatch();
 check(clicked==castStart+1&&hitButton==1&&hitX==1814&&hitY==1544,"hero ability click uses original slot not QWER");
 check(!latestHero(),"skill dispatch invalidates old hero capture immediately");
 now+=16;auto waitingTargets=worldClicks;present();check(worldClicks==waitingTargets,"normal mode cannot synthesize a target");
 auto noTarget=worldClicks;now+=751;present();check(worldClicks==noTarget,"refused or immediate spell never emits ground move");
 heroFixture();hero=latestHero();
 check(queueSkill(hero,8,7,Point{.6,.4}),"first no-target candidate");dispatch();now+=16;present();hero=latestHero();
 check(queueSkill(hero,8,7),"new skill supersedes pending aim without a 750ms input stall");dispatch();
 memory[0x11b4]=0x9004;auto supersededTargets=worldClicks;now+=16;present();
 check(worldClicks==supersededTargets,"superseded aim never finishes later");
 heroFixture();hero=latestHero();check(queueSkill(hero,8,7,Point{.6,.4}),"inventory supersession candidate");dispatch();now+=16;present();
 item=surfaceInventory({.55,.77});check(item&&queueInventory(*item,7,std::nullopt,0),"inventory command supersedes pending skill aim");dispatch();
 heroFixture();selectedPickObserver.load()(0x7000,std::bit_cast<uint32_t>(.4f),std::bit_cast<uint32_t>(.3f),0x35000);present();hero=latestHero();check(queueSkill(hero,8,7,Point{.6,.4}),"popup supersession candidate");dispatch();now+=16;present();
 check(queue(latest(),8,7),"popup command supersedes pending skill aim");dispatch();
 heroFixture();hero=latestHero();auto unrelatedTargets=worldClicks;
 check(queueSkill(hero,8,7,Point{.6,.4}),"target binding candidate");dispatch();
 memory[0x9014]++;memory[0x11b4]=0x9004;holdTargetMode=true;now+=16;present();dispatch();
 check(worldClicks==unrelatedTargets,"unrelated original target order cannot finish skill drag");holdTargetMode=false;
 heroFixture();hero=latestHero();castStart=clicked;auto targets=worldClicks;
 check(queueSkill(hero,8,7,Point{.6,.4}),"targeted ability request");dispatch();
 memory[0x11b4]=0x9004;holdTargetMode=true;now+=16;present();
 check(worldClicks==targets+1&&clicked==castStart+2&&hitButton==1&&std::abs(hitX-1416)<=1&&std::abs(hitY-656)<=1,"actual target mode produces one normal world target tap");
 auto skillToken=recomp::hle::NativeTargetData(pushed).token;
 check(skillToken&&recomp::hle::nativeTargetTapValidator.load()(7,skillToken),"skill target rechecked on paced event owner");
 memory[0x901c]++;check(!recomp::hle::nativeTargetTapValidator.load()(7,skillToken),"recycled target controller command rejected");memory[0x901c]--;
 memory[0x7010]++;check(!recomp::hle::nativeTargetTapValidator.load()(7,skillToken),"hero generation changed before target rejects");memory[0x7010]--;
 now+=751;check(!recomp::hle::nativeTargetTapValidator.load()(7,skillToken),"expired skill target rejects paced event");
 setEnabled(false);check(!recomp::hle::nativeTargetTapValidator.load()(7,skillToken),"background invalidates pending skill target");holdTargetMode=false;
 heroFixture();hero=latestHero();targets=worldClicks;
 check(queueSkill(hero,8,7,Point{.6,.4}),"skill target push failure candidate");dispatch();
 memory[0x11b4]=0x9004;pushOK=false;now+=16;present();pushOK=true;present();
 check(worldClicks==targets,"failed skill target never replays");
 heroFixture();hero=latestHero();castStart=clicked;
 check(queueSkill(hero,8,7),"tap hero ability queues");const auto staleTicket=uint32_t(pushed.user.code);memory[0x53808]++;dispatch();check(clicked==castStart,"rewritten hero ability order cannot use stale snapshot");
 memory[0x53808]--;now+=300;present();hero=latestHero();
 check(hero&&queueSkill(hero,8,7),"stale hero dispatch releases queue without a roof pick or reset");
 recomp::hle::nativeCommandHandler.load()(c,1,0x1234,staleTicket);dispatch();
 check(clicked==castStart+1,"duplicate old hero ticket cannot erase the newer command");
 heroFixture();hero=latestHero();check(!queueSkill(hero,0,7),"move order excluded from smart ability casting");
 check(!queueSkill(hero,8,7,Point{.5,.95})&&!queueSkill(hero,8,7,Point{NAN,.4}),"skill aim rejects HUD and nonfinite target");
 check(queueSkill(hero,8,7,std::nullopt,0),"hero skill inspection queued");pushed.type=0;dispatch();check(pushed.type==SDL_EVENT_MOUSE_MOTION,"hero skill inspect hovers original tooltip");
 heroFixture();memory[0x7058]=1;now+=300;present();check(!latestHero(),"enemy hero hides smart dock");
 heroFixture();hero=latestHero();pushOK=false;check(!queueSkill(hero,8,7),"failed hero event releases lease");pushOK=true;check(queueSkill(hero,8,7),"hero command retry after queue error");dispatch();
 heroFixture();hero=latestHero();now+=751;check(!queueSkill(hero,8,7),"expired hero capture cannot cast");
 heroFixture();hero=latestHero();check(queueSkill(hero,8,7,Point{.6,.4}),"completed spell movement candidate");dispatch();
 memory[0x11b4]=0x9004;holdTargetMode=true;now+=16;present();
 memory[0x11b4]=0x9000;holdTargetMode=false;now+=16;present();
 check(queueHeroMove(latestHero(),7,{1,0}),"completed aimed spell allows new hero movement");dispatch();
 // Movement uses original Move/Stop descriptors and the same exact target bridge.
 heroFixture();auto motion=latestHero();
 check(queueHeroMove(motion,7,{1,0}),"stick queues real Move descriptor");
 auto moves=clicked;dispatch();check(clicked==moves+1&&hitButton==1&&hitX==1814&&hitY==1462,"stick dispatches Move slot not smart right click");
 now+=16;present();check(bool(latestHero()),"Move dispatch preserves skill dock");auto beforeMoveTarget=worldClicks;
 memory[0x11b4]=0x9004;memory[0x9010]=memory[0x50004];memory[0x9014]=memory[0x50008];memory[0x9018]=memory[0x50010];holdTargetMode=true;
 now+=16;present();check(worldClicks==beforeMoveTarget+1,"Move waits for exact original target controller");
 check(bool(latestHero()),"verified Move target transition preserves skill dock");
 auto moveToken=recomp::hle::NativeTargetData(pushed).token;
 check(recomp::hle::nativeTargetTapValidator.load()(7,moveToken),"Move target validator accepts bound original command");
 holdTargetMode=false;memory[0x11b4]=0x9000;now+=300;present();motion=latestHero();
 check(queueHeroMove(motion,7,{0,0}),"stick release queues Stop");moves=clicked;dispatch();
 check(clicked==moves+1&&hitButton==1&&hitX==1932&&hitY==1462,"release uses original Stop command");
 heroFixture();motion=latestHero();check(!queueHeroMove(motion,7,{NAN,0}),"movement rejects invalid direction");
 check(queueHeroMove(motion,7,{1,0}),"movement owner revalidation candidate");memory[0x7058]=1;moves=clicked;dispatch();
 check(clicked==moves,"movement dispatch rejects hero ownership changes");
 heroFixture();motion=latestHero();auto offscreen=std::make_shared<Snapshot>(*motion);offscreen->heroOrigin=Point{-.1,.4};
 check(!queueHeroMove(offscreen,7,{1,0}),"offscreen hero cannot fabricate movement destination");
 heroFixture();motion=latestHero();check(queueSkill(motion,8,7,Point{.6,.4}),"spell preempts locomotion candidate");dispatch();
 check(!queueHeroMove(motion,7,{1,0})&&!queueHeroMove(motion,7,{0,0}),"pending spell prevents Move and Stop preemption");
 heroFixture();motion=latestHero();check(queueHeroMove(motion,7,{1,0}),"direct quick skill candidate");
 check(queueSkill(motion,8,7),"skill release itself preempts queued movement");dispatch();
 // Skill input must take priority even when movement won the SDL queue first.
 heroFixture();motion=latestHero();check(queueHeroMove(motion,7,{1,0}),"queued movement preemption candidate");
 auto queuedMove=uint32_t(pushed.user.code);moves=clicked;suspendHeroMovement();
 recomp::hle::nativeCommandHandler.load()(c,1,0x1234,queuedMove);
 check(clicked==moves,"suspend revokes queued Move before dispatch");
 check(queueSkill(motion,8,7,Point{.6,.4}),"quick skill after queued Move accepted");dispatch();
 check(clicked==moves+1&&hitX==1814&&hitY==1544,"skill supersedes queued movement");
 heroFixture();motion=latestHero();check(queueHeroMove(motion,7,{0,0}),"queued stop preemption candidate");
 queuedMove=uint32_t(pushed.user.code);moves=clicked;suspendHeroMovement();
 recomp::hle::nativeCommandHandler.load()(c,1,0x1234,queuedMove);
 check(clicked==moves,"suspend revokes queued Stop before dispatch");
 heroFixture();motion=latestHero();check(queueHeroMove(motion,7,{1,0}),"inflight movement preemption candidate");dispatch();
 suspendHeroMovement();check(queueSkill(motion,8,7,Point{.6,.4}),"quick skill waits for original Move cancellation");
 check(!queueHeroMove(motion,7,{0,0}),"deferred skill blocks release Stop");
 auto cancelStart=escapes;auto cancelWorld=worldClicks;now+=16;present();
 check(escapes==cancelStart&&worldClicks==cancelWorld,"cancel waits for original target controller");
 memory[0x11b4]=0x9004;memory[0x9010]=memory[0x50004];memory[0x9014]=memory[0x50008];memory[0x9018]=memory[0x50010];
 now+=16;present();check(bool(latestHero()),"cancelling Move preserves live skill dock");dispatch();
 check(escapes==cancelStart+1&&worldClicks==cancelWorld&&c.eax==123&&c.esp==0x10000,"selective Move Escape preserves registers and avoids stale destination");
 now+=16;present();moves=clicked;dispatch();
 check(clicked==moves+1&&hitX==1814&&hitY==1544,"deferred quick skill reaches original ability slot");
 heroFixture();motion=latestHero();check(queueHeroMove(motion,7,{1,0}),"guard cancellation candidate");dispatch();
 memory[0x11b4]=0x9004;memory[0x9010]=memory[0x50004];memory[0x9014]=memory[0x50008];memory[0x9018]=memory[0x50010];
 holdTargetMode=true;now+=16;present();moveToken=recomp::hle::NativeTargetData(pushed).token;
 suspendHeroMovement();check(!recomp::hle::nativeTargetTapValidator.load()(7,moveToken),"suspend revokes paced movement target guard");
 now+=16;present();memory[0x9014]++;cancelStart=escapes;dispatch();
 check(escapes==cancelStart,"cancel cannot Escape an unrelated original controller");holdTargetMode=false;
 heroFixture();motion=latestHero();check(queueHeroMove(motion,7,{1,0}),"mid-dispatch preemption candidate");
 duringClick=[&]{suspendHeroMovement();check(queueSkill(motion,8,7),"skill accepted while Move original handler runs");};dispatch();
 memory[0x11b4]=0x9004;memory[0x9010]=memory[0x50004];memory[0x9014]=memory[0x50008];memory[0x9018]=memory[0x50010];
 cancelWorld=worldClicks;now+=16;present();dispatch();now+=16;present();moves=clicked;dispatch();
 check(worldClicks==cancelWorld&&clicked==moves+1&&hitX==1814&&hitY==1544,"mid-dispatch skill cancels Move before targeting");
 heroFixture();motion=latestHero();check(queueHeroMove(motion,7,{1,0}),"completed Move preemption candidate");dispatch();
 memory[0x11b4]=0x9004;memory[0x9010]=memory[0x50004];memory[0x9014]=memory[0x50008];memory[0x9018]=memory[0x50010];
 holdTargetMode=true;now+=16;present();memory[0x11b4]=0x9000; // actual SDL target finished before next presentation
 suspendHeroMovement();check(queueSkill(motion,8,7),"completed Move accepts next quick skill");
 cancelStart=escapes;now+=16;present();moves=clicked;dispatch();
 check(clicked==moves+1&&hitX==1814&&hitY==1544&&escapes==cancelStart,"completed Move cannot stall next skill or Escape selection");holdTargetMode=false;
 heroFixture();motion=latestHero();check(queueHeroMove(motion,7,{1,0}),"deferred supersession candidate");dispatch();
 suspendHeroMovement();check(queueSkill(motion,8,7,Point{.6,.4}),"deferred supersession skill accepted");
 suspendHeroMovement(); // a newer explicit world/action gesture
 memory[0x11b4]=0x9004;memory[0x9010]=memory[0x50004];memory[0x9014]=memory[0x50008];memory[0x9018]=memory[0x50010];
 now+=16;present();dispatch();moves=clicked;now+=16;present();dispatch();
 check(clicked==moves,"new explicit gesture revokes older deferred skill");
 heroFixture();motion=latestHero();check(queueHeroMove(motion,7,{1,0}),"inventory deferred supersession candidate");dispatch();
 suspendHeroMovement();check(queueSkill(motion,8,7,Point{.6,.4}),"inventory deferred skill accepted");
 item=surfaceInventory({.55,.77});check(item&&queueInventory(*item,7,std::nullopt,0),"new inventory command supersedes deferred skill");dispatch();
 memory[0x11b4]=0x9004;memory[0x9010]=memory[0x50004];memory[0x9014]=memory[0x50008];memory[0x9018]=memory[0x50010];
 now+=16;present();dispatch();moves=clicked;now+=16;present();dispatch();
 check(clicked==moves,"new inventory command revokes older deferred skill");
 heroFixture();motion=latestHero();check(queueHeroMove(motion,7,{1,0}),"offered deferred supersession candidate");dispatch();
 suspendHeroMovement();check(queueSkill(motion,8,7),"offered deferred skill accepted");
 memory[0x11b4]=0x9004;memory[0x9010]=memory[0x50004];memory[0x9014]=memory[0x50008];memory[0x9018]=memory[0x50010];
 now+=16;present();dispatch();now+=16;present();moves=clicked;suspendHeroMovement();dispatch();
 check(clicked==moves,"new gesture revokes deferred skill already offered to SDL");
 // Independent contract derived from the pinned SetUnitPosition and picker ABI.
 auto teleportFixture=[&]{heroFixture();secondWindowAvailable=true;memory[0x6F931934+0x180]=0x6F2A5D50;
  refrozen::ios::gameCheats.reset();refrozen::ios::gameCheats.observe(0x1000,0x3000,1,refrozen::ios::CheatAvailability::Ready);
  for(unsigned i=0;i<64;++i)memory[c.esp-256+i*4]=0xface0000+i;
  teleportNetwork=teleportReplay=teleportThrow=false;terrainOK=true;duringTerrain={};cameraUpdated(0x3512c);
 };
 teleportFixture();check(armTeleport(7)&&teleportArmed(),"teleport arms offline owned hero");
 check(!queueTeleport(7,{.1,.85})&&teleportArmed(),"teleport minimap browsing preserves arm");
 check(!queueTeleport(7,{NAN,.4})&&!queueTeleport(7,{.5,.95}),"teleport rejects invalid and HUD targets");
 now+=3000;cameraUpdated(0x3512c);present();check(teleportArmed(),"teleport browsing is not a short command lease");
 check(queueTeleport(7,{.5,.4})&&!teleportArmed(),"teleport target queues once");
 const auto context=c;const unsigned before=relocations;dispatch();
 check(relocations==before+1&&stops==1&&teleportX==1234&&teleportY==-567,"teleport uses original terrain and collision relocation ABI");
 check(!std::memcmp(&context,&c,sizeof c),"teleport restores complete guest context");
 for(unsigned i=0;i<64;++i)check(memory[c.esp-256+i*4]==0xface0000+i,"teleport restores scratch words");
 dispatch();check(relocations==before+1,"teleport ticket cannot replay");
 teleportFixture();memory[0x7058]=1;present();check(!armTeleport(7),"teleport refuses enemy hero");
 teleportFixture();memory[0x7030]=0x68666f6f;present();check(!armTeleport(7),"teleport refuses nonhero selection");
 teleportFixture();refrozen::ios::gameCheats.observe(0x1000,0x3000,1,refrozen::ios::CheatAvailability::Network);check(!armTeleport(7),"teleport refuses network arm");
 auto rejected=[&](const char* name,auto change){teleportFixture();check(armTeleport(7)&&queueTeleport(7,{.5,.4}),"teleport rejection candidate");unsigned n=relocations;change();dispatch();check(relocations==n,name);};
 rejected("teleport rechecks live network",[&]{teleportNetwork=true;});
 rejected("teleport rechecks live replay",[&]{teleportReplay=true;});
 rejected("teleport refuses changed selection identity",[&]{++memory[0x7010];});
 rejected("teleport refuses changed game",[&]{memory[0x12328]=memory[0x3028];memory[0x12358]=memory[0x3058];memory[0x6FAB65F4]=0x12300;});
 rejected("teleport refuses changed ownership",[&]{memory[0x7058]=1;});
 rejected("teleport rejects stale queued target",[&]{now+=751;});
 rejected("teleport rejects lost terrain",[&]{terrainOK=false;});
 rejected("teleport cancel revokes queued request",[&]{cancelTeleport();});
 rejected("teleport suspension revokes request",[&]{setEnabled(false);});
 rejected("teleport session revokes queued request",[&]{refrozen::ios::gameCheats.reset();});
 rejected("teleport same-map session epoch revoked",[&]{refrozen::ios::gameCheats.observe(0x1000,0x3000,2,refrozen::ios::CheatAvailability::Ready);});
 rejected("teleport rechecks identity after terrain callbacks",[&]{duringTerrain=[&]{++memory[0x7010];};});
 rejected("teleport cancel during terrain revokes request",[&]{duringTerrain=[&]{cancelTeleport();};});
 rejected("teleport changed camera rejected",[&]{memory[0x1013c]=std::bit_cast<uint32_t>(2.f);cameraUpdated(0x3512c);});
 rejected("teleport wrong window rejected",[&]{dispatch(2);});
 teleportFixture();memory[0x3512c]=std::bit_cast<uint32_t>(0.f);now+=300;cameraUpdated(0x3512c);present();
 check(armTeleport(7)&&!queueTeleport(7,{.1,.85})&&teleportArmed(),"teleport expanded world excludes minimap");
 teleportFixture();check(armTeleport(7),"teleport event failure candidate");pushOK=false;
 check(!queueTeleport(7,{.5,.4})&&teleportArmed(),"teleport queue failure preserves targeting");pushOK=true;
 check(queueTeleport(7,{.5,.4}),"teleport queue retries after pressure");dispatch();
 teleportFixture();check(armTeleport(7)&&queueTeleport(7,{.5,.4}),"teleport exception candidate");
 teleportThrow=true;auto saved=c;bool threw=false;try{dispatch();}catch(const std::runtime_error&){threw=true;}
 check(threw&&!std::memcmp(&saved,&c,sizeof c),"teleport exception preserves context");
 for(unsigned i=0;i<64;++i)check(memory[c.esp-256+i*4]==0xface0000+i,"teleport exception restores scratch");
 // Worker classification is sampled on the guest owner with full ownership
 // and selection identities, never inferred from localized names or art.
 popupFixture(memory);install();setEnabled(true);now+=1000;
 memory[0x7058]=0;memory[0x7248]=0x10;pick();present();
 check(latest()&&latest()->worker,"owner snapshot identifies selected local worker");
 memory[0x7058]=1;now+=300;present();
 check(latest()&&!latest()->worker,"foreign worker never auto opens construction");
 memory[0x7058]=0;memory[0x7248]=0;now+=300;present();
 check(latest()&&!latest()->worker,"combat unit never auto opens construction");
 // GPU deliberately remains busy. No host sleep or real allocation storm.
 popupFixture(memory);install();setEnabled(true);now+=1000;dev.ready=false;pick();present();
 check(!latest()&&dev.syncCopies==0,"busy GPU capture returns without synchronous readback");
 const auto starts=dev.starts;
 for(int i=0;i<20;++i){now+=10;present();}
 check(dev.starts==starts&&dev.pending.size()==1,"busy GPU capture stays bounded across frames");
 dev.ready=true;present();check(latest()&&latest()->bgra->at(0)==0x75,"ready GPU copy publishes correct pixels");
 check(dev.pending.empty(),"completed ticket released");
 now+=300;dev.ready=false;present();auto old=latest();
 memory[0x7010]++;dev.ready=true;now+=10;present();
 check(!latest()||latest()->state.selection!=old->state.selection,"selection change discards delayed pixels");
 popupFixture(memory);install();setEnabled(true);now+=1000;dev.ready=false;pick();present();
 setEnabled(false);present();check(dev.pending.empty()&&!latest(),"disabled overlay cancels pending copy");
 setEnabled(true);pick();present();now+=800;dev.ready=true;present();
 check(!latest()||latest()->born>now-750,"expired download cannot refresh command lease");
 popupFixture(memory);install();setEnabled(true);now+=1000;
 {Device temporary;temporary.ready=false;pick();cameraUpdated(0x1112c);recomp::hle::presentObserver.load()(temporary,2360,1640);}
 dev.ready=true;present();check(bool(latest()),"destroyed device ticket safely discarded before replacement");
 popupFixture(memory);install();setEnabled(true);now+=1000;pick();
 dev.duringCopy=[]{setEnabled(false);setEnabled(true);};present();
 check(!latest(),"disable reenable during copy cannot publish old epoch");
 dev.ready=false;now+=1000;present();const auto beforeResize=dev.drops;
 cameraUpdated(0x1112c);recomp::hle::presentObserver.load()(dev,1180,820);
 check(dev.drops==beforeResize+1,"resolution change cancels old size download");
 dev.ready=true;cameraUpdated(0x1112c);recomp::hle::presentObserver.load()(dev,1180,820);
 check(latest()&&latest()->sourceWidth==1180,"resized download publishes matching coordinates");
 // Both UI consumers in one presentation reuse the one completed ROI.
 CommandReadback shared;Device sharedGPU;shared.begin(sharedGPU,1,true);
 auto grid=std::make_shared<Snapshot>();grid->width=8;grid->height=8;grid->sourceWidth=8;grid->sourceHeight=8;
 auto gridA=shared.capture(grid,now),gridB=shared.capture(grid,now);
 check(gridA&&gridB&&gridA->bgra==gridB->bgra&&sharedGPU.starts==1,"same presentation consumers share one GPU copy");
 shared.begin(sharedGPU,1,true);auto gridC=shared.capture(grid,now+250);
 check(gridC&&gridC->bgra!=gridA->bgra&&sharedGPU.starts==2,"next refresh captures changing cooldown pixels");
 // Item action feedback follows the original controller, never a queued click.
 setEnabled(false);inventoryFixture(memory);setEnabled(true);now+=300;present();
 auto hintItem=surfaceInventory({.55,.77});check(bool(hintItem),"item action fixture available");
 now+=100;present();
 check(refreshInventory(*hintItem).has_value(),"item action refresh renews unchanged identity");
 check(queueInventory(*hintItem,7,std::nullopt,1),"item action use queues");dispatch();present();
 check(inventoryTargetAction()==0,"instant item use never shows target hint");
 memory[0x11b4]=0x9004;now+=16;present();
 check(inventoryTargetAction()==1,"item use hint requires actual original target controller");
 now+=2000;present();check(inventoryTargetAction()==1,"item target hint survives deliberate aiming");
 now+=751;check(inventoryTargetAction()==0,"item target hint expires if presentations stop");
 present();check(inventoryTargetAction()==1,"fresh presentation restores confirmed target feedback");
 memory[0x11b4]=0x9000;now+=16;present();
 check(inventoryTargetAction()==0,"item target hint clears on original completion");
 // A still-valid but older UI snapshot must not shorten a fresh click's grace.
 now+=300;present();hintItem=surfaceInventory({.55,.77});now+=600;
 check(queueInventory(*hintItem,7,std::nullopt,1),"older item snapshot still dispatches within lease");dispatch();present();
 memory[0x11b4]=0x9004;now+=16;present();
 check(inventoryTargetAction()==1,"item target grace starts at dispatch not snapshot");
 memory[0x11b4]=0x9000;now+=16;present();
 now+=300;present();hintItem=surfaceInventory({.55,.77});
 check(queueInventory(*hintItem,7,std::nullopt,1),"refused item queues original request");dispatch();
 now+=300;present();memory[0x11b4]=0x9004;now+=16;present();
 check(inventoryTargetAction()==0,"refused item cannot acquire a later unrelated target");
 memory[0x11b4]=0x9000;now+=300;present();hintItem=surfaceInventory({.55,.77});
 deferDrop=false;dropAllowed=true;
 check(queueInventory(*hintItem,7,std::nullopt,3),"explicit drop give queues right click");dispatch();now+=16;present();
 check(inventoryTargetAction()==3,"drop give hint follows original right target");
 memory[0x40074]++;now+=100;present();
 check(inventoryTargetAction()==0&&!refreshInventory(*hintItem),"replaced item revokes menu and target hint");
 setEnabled(false);inventoryFixture(memory);setEnabled(true);now+=300;present();hintItem=surfaceInventory({.55,.77});
 now+=751;check(!refreshInventory(*hintItem),"stalled presentation revokes item action lease");
 present();hintItem=surfaceInventory({.55,.77});
 check(queueInventory(*hintItem,7,std::nullopt,3),"suspension hint candidate");dispatch();present();setEnabled(false);
 check(inventoryTargetAction()==0&&!refreshInventory(*hintItem),"suspension clears item controls");
 puts("PASS production popup capture and owner callback");
}
