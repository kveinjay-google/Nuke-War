// UI integration boundaries only. These cannot produce game acceptance.
#include <SDL3/SDL.h>
#include "runtime/runtime.h"
#include "runtime/log.h"
#include "runtime/display.h"
#include "CommandPopup.h"
#include "CameraFollow.h"
#include "HudPresentation.h"
namespace recomp {void SetSoftwareCursor(bool) {}}
namespace refrozen::ios::hud {void install(){}}
namespace refrozen::ios {void PumpCameraFollow(recomp::Ctx&) {}}
#ifdef RF_POPUP_PRODUCTION_BRIDGE
#include "inventory_fixture.h"
#include "runtime/hle/present.h"
#include "runtime/hle/native_command_event.h"
#include "runtime/hle/native_touch_event.h"
#include "runtime/hle/native_text_event.h"
#include <cstring>
#endif
namespace layout_test {
bool teleportReady=false,teleportActive=false,teleportOK=true;
unsigned teleportArms=0,teleportTargets=0;refrozen::ios::popup::Point teleportPoint;
unsigned portalCalls=0;uint32_t portalWindow=0;bool portalOK=true;
unsigned motionCalls=0;refrozen::ios::popup::Point motionVector;

std::shared_ptr<const refrozen::ios::popup::Snapshot> frame;
recomp::gfx::Presentation presentation{800,600,1600,1200,{0,0,1600,1200}};
bool enabled=false;
bool liveWindow=false;
#ifdef RF_TEST_HARDWARE_REFRESH
void* refreshWindow=nullptr;
bool refreshMap=true;
bool refreshUserControl=true;
#endif
std::vector<SDL_Event> keyEdges;
std::vector<SDL_Event> inputEvents;
std::optional<refrozen::ios::popup::Point> queuedAim;
int queuedButton=0;unsigned queuedSlot=12,queueCalls=0;
std::shared_ptr<const refrozen::ios::popup::Snapshot> queuedFrame;
#ifdef RF_POPUP_PRODUCTION_BRIDGE
std::map<uint32_t,uint32_t> memory;
uint64_t now=1000;
SDL_Event event{};
unsigned clicks=0;int originalButton=0;
unsigned relocations=0;float relocatedX=0,relocatedY=0;
unsigned targetTaps=0;
float targetX=0,targetY=0;
struct Device:recomp::gfx::Device {
 recomp::gfx::Rect region{};bool pending=false;
 uint32_t StartReadBack(const recomp::gfx::Rect& r) override {region=r;pending=true;return 1;}
 bool ReadBackReady(uint32_t t) override {return t==1&&pending;}
 void FinishReadBack(uint32_t,void* data,uint32_t pitch,recomp::gfx::Format f) override {if(data)ReadBack(region,data,pitch,f);pending=false;}

 void ReadBack(const recomp::gfx::Rect& r,void* data,uint32_t pitch,recomp::gfx::Format) override {
  memset(data,0x75,size_t(pitch)*(r.bottom-r.top));
 }
} device;
void inventory(){inventoryFixture(memory);}
void prepare(){refrozen::ios::popup::install();popupFixture(memory);}
void pick(){refrozen::ios::popup::selectedPickObserver.load()(0x7000,std::bit_cast<uint32_t>(.4f),std::bit_cast<uint32_t>(.3f),0x11000);}
void present(){now+=300;refrozen::ios::popup::cameraUpdated(0x1112c);recomp::hle::presentObserver.load()(device,2360,1640);}
void presentHero(){now+=300;refrozen::ios::popup::cameraUpdated(0x3512c);recomp::hle::presentObserver.load()(device,2360,1640);}
void dispatch(){recomp::Ctx c{};c.esp=0x800000;recomp::hle::nativeCommandHandler.load()(c,1,0x1234,uint32_t(event.user.code));}
#endif
}
namespace recomp {
#ifdef RF_POPUP_PRODUCTION_BRIDGE
uint32_t Rd32(uint32_t p){return layout_test::memory[p];}
void Wr32(uint32_t p,uint32_t v){layout_test::memory[p]=v;}
uint32_t CallGuest(Ctx&,uint32_t proc,std::initializer_list<uint32_t> args){
 auto a=args.begin();
 if(proc==0x6F397900){layout_test::memory[a[2]+0x10]=std::bit_cast<uint32_t>(1234.f);layout_test::memory[a[2]+0x14]=std::bit_cast<uint32_t>(-567.f);return 2;}
 if(proc==0x6F2A5D50){++layout_test::relocations;layout_test::relocatedX=std::bit_cast<float>(layout_test::memory[a[0]]);layout_test::relocatedY=std::bit_cast<float>(layout_test::memory[a[1]]);return 0;}
 layout_test::memory[0x11b4]=0x9000;return 0;
}
Process* g_proc=reinterpret_cast<Process*>(1);
bool EvalGuestExpr(const char* text,uint32_t* value){
#ifdef RF_TEST_HARDWARE_REFRESH
 if(!strcmp(text,"[0x6FAB4F80]")){*value=layout_test::refreshMap?0x100000:0;return true;}
 if(!strcmp(text,"[0x100000+0x3c8]")||!strcmp(text,"[0x100000+0x3fc]")){*value=1;return true;}
 if(!strcmp(text,"[0x1001ac]")){*value=layout_test::refreshUserControl?1:0;return true;}
#endif
 unsigned p;if(sscanf(text,"[0x%x]",&p)!=1||!layout_test::memory.count(p))return false;*value=layout_test::memory[p];return true;
}
SDL_Window* SdlWindowFor(uint32_t hwnd){return hwnd==1?reinterpret_cast<SDL_Window*>(1):nullptr;}
void ClientAreaSize(uint32_t,int* w,int* h){*w=2360;*h=1640;}
namespace hle {void ClickNativeCommand(Ctx&,uint32_t,uint32_t,int x,int,int button){layout_test::originalButton=button;++layout_test::clicks;if(button==3&&x==1283)layout_test::memory[0x11b4]=0x9004;if(button==1)layout_test::memory[0x11b4]=0x9000;}}
#else
Process* g_proc=nullptr;
bool EvalGuestExpr(const char*,uint32_t*){return false;}
#endif
const char* Env(const char*){return nullptr;}
[[noreturn]] void FatalF(const char*,...){abort();}
namespace hle{void SetPresentationMaxFPS(int){}}
namespace gfx{Presentation LastPresentation(){return layout_test::presentation;}}
}
namespace refrozen::ios {
void PumpGameCheats(recomp::Ctx&){}
#ifndef RF_POPUP_PRODUCTION_BRIDGE
namespace popup {
void install(){}void setEnabled(bool value){layout_test::enabled=value;if(!value)layout_test::teleportActive=false;}void dismiss(){layout_test::frame.reset();}
std::shared_ptr<const Snapshot> latest(){return layout_test::enabled?layout_test::frame:nullptr;}
std::shared_ptr<const Snapshot> latestHero(){return layout_test::enabled&&layout_test::frame&&layout_test::frame->hero?layout_test::frame:nullptr;}
void suspendHeroMovement(){}
bool queueHeroMove(std::shared_ptr<const Snapshot>,uint32_t,Point stick){++layout_test::motionCalls;layout_test::motionVector=stick;return true;}
bool queueSkill(std::shared_ptr<const Snapshot> snapshot,unsigned slot,uint32_t window,std::optional<Point> target,int button){layout_test::queuedAim=target;return queue(snapshot,slot,window,button);}
bool surfaceMinimap(Point){return false;}
std::optional<State> surfaceCommand(Point){return {};}
std::optional<InventoryHit> surfaceInventory(Point){return {};}
std::optional<InventoryHit> refreshInventory(const InventoryHit&){return {};}
int inventoryTargetAction(){return 0;}
bool queueInventory(const InventoryHit&,uint32_t,std::optional<Point>,int){return false;}
bool armTeleport(uint32_t window){++layout_test::teleportArms;layout_test::teleportActive=window&&layout_test::teleportReady;return layout_test::teleportActive;}
bool teleportArmed(){return layout_test::teleportActive;}
void cancelTeleport(){layout_test::teleportActive=false;}
bool queueTeleport(uint32_t,Point p){if(!layout_test::teleportActive||!layout_test::teleportOK)return false;layout_test::teleportActive=false;++layout_test::teleportTargets;layout_test::teleportPoint=p;return true;}
bool queueTownPortal(uint32_t window){++layout_test::portalCalls;layout_test::portalWindow=window;return layout_test::portalOK;}
bool queue(std::shared_ptr<const Snapshot> snapshot,unsigned slot,uint32_t,int button){
 layout_test::queuedButton=button;
 layout_test::queuedFrame=std::move(snapshot);layout_test::queuedSlot=slot;++layout_test::queueCalls;return true;
}
}
#endif
}
extern "C" {
SDL_Keycode SDL_GetKeyFromScancode(SDL_Scancode,SDL_Keymod,bool){return 0;}
SDL_Window* SDL_GetKeyboardFocus(){
#if defined(RF_TEST_TEXT_PROMPT) || defined(RF_TEST_TEXT_INTERACTION)
return layout_test::liveWindow?reinterpret_cast<SDL_Window*>(1):nullptr;
#else
return nullptr;
#endif
}
SDL_Window* SDL_GetWindowFromID(SDL_WindowID){return layout_test::liveWindow?reinterpret_cast<SDL_Window*>(1):nullptr;}
SDL_WindowID SDL_GetWindowID(SDL_Window*){return 1;}
SDL_PropertiesID SDL_GetWindowProperties(SDL_Window*){return 0;}
void* SDL_GetPointerProperty(SDL_PropertiesID,const char*,void* fallback){
#ifdef RF_TEST_HARDWARE_REFRESH
 return layout_test::refreshWindow?layout_test::refreshWindow:fallback;
#else
 return fallback;
#endif
}
bool SDL_GetWindowSize(SDL_Window*,int*w,int*h){*w=1180;*h=820;return true;}
SDL_Window** SDL_GetWindows(int*count){
#ifdef RF_TEST_HARDWARE_REFRESH
 if(layout_test::refreshWindow){*count=1;auto windows=static_cast<SDL_Window**>(calloc(1,sizeof(SDL_Window*)));windows[0]=reinterpret_cast<SDL_Window*>(1);return windows;}
#endif
 *count=0;return nullptr;
}
#ifdef RF_POPUP_PRODUCTION_BRIDGE
Uint64 SDL_GetTicks(){return layout_test::now;}
Uint64 SDL_GetTicksNS(){return layout_test::now*1000000;}
bool SDL_PushEvent(SDL_Event* event){
#ifdef RF_TEST_CHAT_EDGE_CASES
 // Deterministic queue-pressure boundary: one text byte accepted, next rejected.
 if(event->type==recomp::hle::NativeTextByteType()) {static unsigned count=0;if(++count==2)return false;}
#endif
 layout_test::event=*event;layout_test::inputEvents.push_back(*event);if(event->type==SDL_EVENT_KEY_DOWN||event->type==SDL_EVENT_KEY_UP)layout_test::keyEdges.push_back(*event);if(event->type==recomp::hle::NativeTargetTapType()){++layout_test::targetTaps;layout_test::targetX=recomp::hle::NativeTargetData(*event).x;layout_test::targetY=recomp::hle::NativeTargetData(*event).y;}return true;}
Uint32 SDL_RegisterEvents(int count){static Uint32 type=0x9000;auto first=type;type+=count;return first;}
#else
Uint64 SDL_GetTicks(){return 1000;}
bool SDL_PushEvent(SDL_Event* event){layout_test::inputEvents.push_back(*event);return true;}
Uint32 SDL_RegisterEvents(int){return 0;}
#endif
SDL_InitFlags SDL_WasInit(SDL_InitFlags){
#ifdef RF_TEST_HARDWARE_REFRESH
 return layout_test::refreshWindow?SDL_INIT_VIDEO:0;
#else
 return 0;
#endif
}
void SDL_free(void*p){free(p);}
}
