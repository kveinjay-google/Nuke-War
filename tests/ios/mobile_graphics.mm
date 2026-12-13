// Actual Config, registry HLE, guest memory and Foundation preference storage.
#define RF_RESOLUTION_HOST_LIBRARY
#include "resolution_persistence.cpp"
#include "GraphicsPreferences.h"
#include <cmath>
#include "display_modes_under_test.inc"

static NSUserDefaults* testDefaults;
using namespace refrozen::ios;
namespace graphics = refrozen::ios::graphics;

int main(int argc, char** argv) { @autoreleasepool {
  check(argc == 7, "graphics test arguments");
  dataDirectory=argv[1];const std::string action=argv[2];
  desktopWidth=2360;desktopHeight=1640;
  testDefaults=[[NSUserDefaults alloc] initWithSuiteName:@(argv[3])];
  int expectedWidth=std::stoi(argv[4]),expectedHeight=std::stoi(argv[5]),expectedPending=std::stoi(argv[6]);
  graphics::configure=+[](recomp::GameConfig& game,DisplaySize native){graphics::configureStartup(game,native,testDefaults);};
  if(action=="policy"){
    auto expect=[](DisplaySize native,int percent,int w,int h){auto s=graphics::scaled(native,percent);check(s.width==w&&s.height==h,"preset literal pixel dimensions");};
    expect({2360,1640},100,2360,1640);expect({2360,1640},80,1888,1312);expect({2360,1640},60,1416,984);
    expect({1290,2796},80,2237,1032);expect({2796,1290},60,1678,774);
    expect({1334,750},50,854,480);expect({640,480},50,640,480);expect({-1,0},80,1024,576);
    for(auto native:{DisplaySize{2360,1640},DisplaySize{2796,1290},DisplaySize{1334,750}})
      for(auto s:graphics::sizes(native)){
        check(s.width<=native.width&&s.height<=native.height&&s.width>=640&&s.height>=480,"bounded usable modes");
        check(std::abs(double(s.width)*native.height/native.width-s.height)<=1,"aspect within one pixel");
      }
    [testDefaults setObject:@{@"percent":@"80",@"revision":@"invalid"} forKey:graphics::preferenceKey];
    check(graphics::pending(testDefaults)==0,"invalid preference type rejected");
    [testDefaults setObject:@{@"percent":@-1,@"revision":@"invalid"} forKey:graphics::preferenceKey];
    check(graphics::pending(testDefaults)==0,"invalid preference range rejected");
    graphics::cancel(testDefaults);graphics::select(testDefaults,-1);check(graphics::pending(testDefaults)==0,"invalid selection not persisted");
    process.game=Config();
    auto modes=recomp::DisplayModeSizes();
    for(auto expected:{DisplaySize{2360,1640},DisplaySize{1888,1312},DisplaySize{1416,984}}){
      check(std::any_of(modes.begin(),modes.end(),[&](auto m){return m.w==expected.width&&m.h==expected.height;}),"preset enumerated as accepted display mode");
    }
    process.game.extra_display_modes={{-1,480},{2147483647,480},{800,0},{8193,480}};
    for(auto m:recomp::DisplayModeSizes())check(m.w>0&&m.h>0&&m.w<=8192&&m.h<=8192,"runtime rejects unbounded display modes");
    std::puts("PASS policy and actual mode enumeration");return 0;
  }
  if(action=="stage80"||action=="stage60")graphics::select(testDefaults,action=="stage80"?80:60);
  if(action=="cleanup"){[testDefaults removePersistentDomainForName:@(argv[3])];[testDefaults synchronize];return 0;}
  if(action=="cancel")graphics::cancel(testDefaults);
  if(action=="stage80"||action=="stage60"||action=="cancel"){
    check(graphics::pending(testDefaults)==expectedPending,"selection saved for next launch");[testDefaults synchronize];return 0;
  }
  process.game=Config();
  if(action=="stale")graphics::select(testDefaults,60); // older acknowledgement must not erase newer intent
  check(process.mem.Reserve()&&process.mem.Commit(0x10000,0x10000,Prot::RW),"registry guest memory");
  uint32_t key=openVideo();
  if(action=="game-set"){setDword(key,"reswidth",expectedWidth);setDword(key,"resheight",expectedHeight);}
  expectDword(key,"reswidth",expectedWidth,"native one-shot width / later guest choice");
  expectDword(key,"resheight",expectedHeight,"native one-shot height / later guest choice");
  if(action!="first-run")expectDword(key,"gamma",43,"native graphics keeps unrelated settings");
  else check(!process.game.registry.empty(),"first-run transaction retains full installer seed");
  check(graphics::pending(testDefaults)==expectedPending,"ack only persisted matching request");
  check(graphics::failed(testDefaults)==(action=="save-failure"),"failed application is visible and clears on retry");
  [testDefaults synchronize];
  check(munmap(process.mem.base(),GuestMemory::kSize)==0,"release guest arena");
  std::printf("PASS %s %dx%d pending=%d\n",action.c_str(),expectedWidth,expectedHeight,expectedPending);
}}
