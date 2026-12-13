#!/usr/bin/env python3
"""O2/LTO production follow bridge with deterministic guest-call boundary fixture."""
from pathlib import Path
import os,subprocess,sys
root=Path(os.environ.get('REFROZEN_ROOT',Path(__file__).resolve().parents[1]))
source=Path(os.environ.get('REFROZEN_FOLLOW_SOURCE',root/'platform/ios/game'))
assert (source/'CameraFollow.cpp').is_file(), 'camera follow bridge not implemented'
out=root/'build/camera-follow-tests';out.mkdir(parents=True,exist_ok=True)
shim=out/'shim/runtime';shim.mkdir(parents=True,exist_ok=True)
(shim/'runtime.h').write_text('''#pragma once
#include "runtime/ctx.h"
#include <vector>
#include <cstdint>
namespace recomp {struct Thread{uint32_t tid;};Thread* CurrentThread();uint32_t Rd32(uint32_t);void Wr32(uint32_t,uint32_t);uint32_t CallGuest(Ctx&,uint32_t,std::initializer_list<uint32_t>);}
''')
(out/'test.cpp').write_text(r'''
#include "CameraFollow.h"
#include "CameraFollowModel.h"
#include "runtime/runtime.h"
#include <map>
#include <bit>
#include <cstring>
#include <limits>
#include <stdexcept>
#include <cstdio>
#include <cstdlib>
using namespace refrozen::ios;
static std::map<uint32_t,uint32_t> mem;
static unsigned calls=0,cameras=0;static bool nested=false,fail=false,cancel=false;
static float lastX=0,lastY=0;
static float cameraX=0,cameraY=0;
static recomp::Thread thread{7};
static void check(bool v,const char* label){if(!v){fprintf(stderr,"FAIL %s\n",label);exit(1);}}
namespace recomp {
Thread* CurrentThread(){return &thread;}
uint32_t Rd32(uint32_t a){return mem.at(a);}
void Wr32(uint32_t a,uint32_t v){mem[a]=v;}
uint32_t CallGuest(Ctx& c,uint32_t va,std::initializer_list<uint32_t> args){
 ++calls;std::vector<uint32_t>a(args);
 if(nested){nested=false;PumpCameraFollowAt(c,2000);}
 if(fail)throw std::runtime_error("guest failure");
 if(cancel){cancel=false;cameraFollowEpoch.fetch_add(1);}
 if(va==0x6F3B4D00||va==0x6F3B4D30){check(a.empty(),"camera getter has no arguments");c.eax=std::bit_cast<uint32_t>(va==0x6F3B4D00?cameraX:cameraY);return c.eax;}
 if(va==0x6F4743A0){check(a.size()==1,"position output argument");
  // Independent fixed vector, keyed by the selected original unit's coordinate component.
  check(c.ecx==0x10000+0x164||c.ecx==0x11000+0x164,"unit original coordinate component");
  float x=c.ecx==0x10164?100.f:300.f,y=c.ecx==0x10164?-200.f:400.f;
  Wr32(a[0],std::bit_cast<uint32_t>(x));Wr32(a[0]+4,std::bit_cast<uint32_t>(y));Wr32(a[0]+8,0);
 }else {check(va==0x6F3B45D0&&a.size()==2,"original camera function and pointer arguments");
  lastX=std::bit_cast<float>(Rd32(a[0]));lastY=std::bit_cast<float>(Rd32(a[1]));++cameras;cameraX=lastX;cameraY=lastY;
 }
 c.eax=42;c.ecx=43;c.esp-=12;return c.eax;
}
}
static void seed(unsigned count=1){
 mem={{0x6FAB4F80,0x1000},{0x6FAB65F4,0x2000},{0x1000+0x1b4,0x555},{0x1000+0x214,0x555},
 {0x1000+0x3c8,1},{0x1000+0x3fc,2},{0x2028,0},{0x2058,0x3000},{0x3034,0x4000},{0x4010,count},{0x400c,0x5000},
 {0x5008,0x10000},{0x5004,count>1?0x5100u:0x80000000u},{0x5108,0x11000},{0x5104,0x80000000},
 {0x10000,0x6F931934},{0x1000c,1},{0x10010,3},{0x11000,0x6F931934},{0x1100c,2},{0x11010,4}};
 // Reference vectors from original 03FA30: primary live tag, generation at +18.
 mem[0x6FAB7788]=0x6000;mem[0x601c]=2;mem[0x600c]=0x7000;
 for(unsigned i=0;i<2;++i){auto u=0x10000+i*0x1000;
 mem[u+0x16c]=i;mem[u+0x170]=20+i;mem[0x7000+i*8]=0xfffffffe;
 mem[0x7004+i*8]=0x9000+i*0x100;mem[0x9018+i*0x100]=20+i;}
 for(uint32_t a=0x7fc0;a<0x8000;a+=4)mem[a]=a^0xdeadbeef;
 ResetCameraFollow();cameraFollowAvailable.store(true);thread.tid=7;calls=cameras=0;fail=nested=cancel=false;cameraX=cameraY=0;cameraFollowMode.store(FollowMode::Absolute);cameraFollowHalfLifeMs.store(120);
}
int main(){
 recomp::Ctx c{};c.esp=0x8000;c.eax=11;c.ecx=12;c.edx=13;
 const auto saved=c;
 seed();cameraFollowEnabled.store(true);mem[0x9018]=99;PumpCameraFollowAt(c,100);
 check(calls==0&&!cameraFollowFaulted.load(),"stale coordinate reference waits without guest call");
 mem[0x9018]=20;PumpCameraFollowAt(c,120);check(cameras==1,"replacement coordinate reacquires automatically");
 seed();cameraFollowEnabled.store(true);mem[0x7000]=0;PumpCameraFollowAt(c,100);
 check(calls==0,"freed coordinate reference waits without guest call");
 seed();PumpCameraFollowAt(c,100);check(calls==0,"follow defaults off");
 cameraFollowEnabled.store(true);auto scratch=mem;PumpCameraFollowAt(c,100);
 check(cameras==1&&lastX==100&&lastY==-200,"single unit centered");
 check(mem==scratch,"guest scratch restored");check(memcmp(&c,&saved,sizeof(c))==0,"all guest registers restored");
 PumpCameraFollowAt(c,105);check(cameras==1,"bounded follow cadence");
 PumpCameraFollowAt(c,115);check(cameras==2,"fifteen millisecond frame is not skipped");
 seed();cameraFollowEnabled.store(true);PumpCameraFollowAt(c,100);
 thread.tid=8;PumpCameraFollowAt(c,200);check(cameras==1,"reject unrelated thread");thread.tid=7;
 const auto beforeSuspend=calls;
 cameraFollowAvailable.store(false);PumpCameraFollowAt(c,220);check(cameras==1&&calls==beforeSuspend,"background/settings suspension");cameraFollowAvailable.store(true);
 mem[0x11b4]=0x999;PumpCameraFollowAt(c,240);check(cameras==1&&cameraFollowEnabled.load(),"targeting suspends without losing lock");mem[0x11b4]=0x555;
 mem[0x4010]=2;mem[0x5004]=0x5100;nested=true;PumpCameraFollowAt(c,260);
 check(cameras==2&&lastX==200&&lastY==100,"group arithmetic center and no nested dispatch");
 mem[0x4010]=0;const auto emptyCalls=calls;PumpCameraFollowAt(c,300);
 check(cameraFollowEnabled.load()&&calls==emptyCalls,"empty selection waits without guest camera calls");
 mem[0x4010]=2;PumpCameraFollowAt(c,90000);
 check(cameras==3&&lastX==200&&lastY==100,"new selection resumes armed follow");
 SetCameraFollowAvailable(false);SetCameraFollowEnabled(false);SetCameraFollowEnabled(true);
 check(cameraFollowEnabled.load()&&!cameraFollowAvailable.load(),"follow can arm during settings suspension");
 const auto suspended=calls;PumpCameraFollowAt(c,90020);check(calls==suspended,"armed suspended follow cannot call guest");
 SetCameraFollowAvailable(true);PumpCameraFollowAt(c,90040);check(cameras==4,"armed follow starts when settings close");
 seed(2);cameraFollowEnabled.store(true);mem[0x5108]=0x10000;PumpCameraFollowAt(c,100);check(cameras==0&&cameraFollowEnabled.load(),"cyclic duplicate selection rejected");
 seed();cameraFollowEnabled.store(true);mem[0x10000]=0;PumpCameraFollowAt(c,100);check(cameras==0&&cameraFollowEnabled.load(),"invalid unit rejected");
 seed();cameraFollowEnabled.store(true);PumpCameraFollowAt(c,100);mem[0x6FAB65F4]=0x6000;mem[0x6028]=0;mem[0x6058]=0x3000;
 PumpCameraFollowAt(c,200);check(cameras==1&&cameraFollowEnabled.load(),"new game never inherits lock");
 PumpCameraFollowAt(c,220);check(cameras==2,"new game automatically reacquires valid selection");
 ResetCameraFollowSession();check(cameraFollowEnabled.load()&&!cameraFollowAvailable.load(),"map reset preserves follow intent");
 SetCameraFollowAvailable(true);PumpCameraFollowAt(c,300);check(cameras==3,"new session reacquires without toggling");
 seed();cameraFollowEnabled.store(true);fail=true;scratch=mem;
 try{PumpCameraFollowAt(c,100);check(false,"guest failure propagated");}catch(const std::runtime_error&){}
 check(mem==scratch&&memcmp(&c,&saved,sizeof(c))==0,"exception restores scratch and Ctx");
 check(cameraFollowEnabled.load()&&cameraFollowFaulted.load(),"exception suspends execution without losing saved intent");
 const auto failedCalls=calls;bool retried=false;
 try{PumpCameraFollowAt(c,200);}catch(const std::runtime_error&){retried=true;}
 check(!retried&&calls==failedCalls,"failed guest path cannot retry every poll");
 fail=false;SetCameraFollowEnabled(true);PumpCameraFollowAt(c,220);check(cameras==1,"explicit toggle clears fault suspension");
 seed();cameraFollowEnabled.store(true);cancel=true;PumpCameraFollowAt(c,100);
 check(cameras==0&&memcmp(&c,&saved,sizeof(c))==0,"cancelled epoch never applies camera");
 seed();cameraFollowEnabled.store(true);mem[0x4010]=257;PumpCameraFollowAt(c,100);
 check(cameras==0&&cameraFollowEnabled.load(),"selection count bounded");
 seed();cameraFollowEnabled.store(true);mem[0x5004]=0x5100;PumpCameraFollowAt(c,100);
 check(cameras==0&&cameraFollowEnabled.load(),"inconsistent selection tail rejected");
 seed();SetCameraFollowEnabled(true);SetCameraFollowManual(FollowManual::Pan,true);
 PumpCameraFollowAt(c,100);check(calls==0&&cameraFollowEnabled.load(),"manual pan pauses execution without clearing intent");
 ResumeCameraFollow();PumpCameraFollowAt(c,150);check(calls==0,"manual pan pauses execution without clearing intent");
 BeginCameraExploration();SetCameraFollowManual(FollowManual::Joystick,true);SetCameraFollowManual(FollowManual::Pan,false);
 PumpCameraFollowAt(c,200);check(calls==0,"joystick retains manual suspension after pan ends");
 SetCameraFollowManual(FollowManual::Joystick,false);PumpCameraFollowAt(c,300);
 check(cameras==0&&cameraFollowEnabled.load(),"manual release retains exploration position");
 ResumeCameraFollow();PumpCameraFollowAt(c,320);check(cameras==1,"explicit follow resumes exploration");
 BeginCameraExploration();PumpCameraFollowAt(c,340);check(cameras==1,"minimap exploration holds view");
 mem[0x5008]=0x11000;PumpCameraFollowAt(c,360);check(cameras==2&&lastX==300&&!cameraFollowExploring.load(),"changed selection resumes exploration");
 BeginCameraExploration();PumpCameraFollowAt(c,380);check(cameras==2,"second exploration latch");
 mem[0x11010]++;PumpCameraFollowAt(c,390);check(cameras==3,"recycled address new generation resumes exploration");
 BeginCameraExploration();PumpCameraFollowAt(c,395);
 ResumeCameraFollow();PumpCameraFollowAt(c,400);check(cameras==4,"same-unit repick resumes exploration");

 const std::array<FollowPoint,2> points{{{100,-200},{300,400}}};auto center=selectionCenter(points);
 check(center&&center->x==200&&center->y==100,"centroid vector");
 std::array<FollowPoint,1> bad{{{std::numeric_limits<float>::infinity(),0}}};check(!selectionCenter(bad),"nonfinite coordinate rejected");
 check(!selectionCenter(std::span<const FollowPoint>{}),"empty center rejected");
 // Independent half-life vectors: after one/two half-lives residual is 1/2, 1/4.
 auto p=followStep({0,0},{100,-200},FollowMode::Buffered,120,120);
 check(std::abs(p.x-50)<.001&&std::abs(p.y+100)<.001,"buffer half-life vector");
 auto q=followStep(p,{100,-200},FollowMode::Buffered,120,120);
 check(std::abs(q.x-75)<.001,"buffer two half-lives");
 auto whole=followStep({0,0},{100,-200},FollowMode::Buffered,120,120);
 FollowPoint split{};for(int i=0;i<6;++i)split=followStep(split,{100,-200},FollowMode::Buffered,20,120);
 check(std::abs(split.x-whole.x)<.001&&std::abs(split.y-whole.y)<.001,"buffer frame-rate independent");
 p=followStep({0,0},{100,-200},FollowMode::Absolute,16,120);
 check(p.x==100&&p.y==-200,"absolute mode has no lag");
 p=followStep({0,0},{4096,0},FollowMode::Buffered,16,120);check(p.x==4096,"teleport never leaves target far offscreen");
 p=followStep({0,0},{100,0},FollowMode::Buffered,50000,120);check(p.x>0&&p.x<100,"long gap bounded and no overshoot");
 check(followStep({0,0},{100,0},FollowMode::Buffered,16,300).x<followStep({0,0},{100,0},FollowMode::Buffered,16,60).x,"stronger buffer follows slower");
 seed();cameraFollowMode.store(FollowMode::Buffered);SetCameraFollowEnabled(true);PumpCameraFollowAt(c,100);
 check(cameras==1&&lastX>0&&lastX<100&&lastY<0&&lastY>-200,"buffer bridge starts from original camera getters");
 float previous=lastX;PumpCameraFollowAt(c,220);
 check(std::abs(lastX-(previous+100)/2)<.001,"buffer bridge uses elapsed time");
 cameraFollowAvailable.store(false);PumpCameraFollowAt(c,3000);cameraFollowAvailable.store(true);previous=lastX;PumpCameraFollowAt(c,3100);
 check(lastX>previous&&lastX-previous<10,"resume never consumes background duration");
 SetCameraFollowEnabled(false);cameraX=0;SetCameraFollowEnabled(true);PumpCameraFollowAt(c,3110);
 check(lastX>0&&lastX<10,"new lock resets timing");
 previous=lastX;SetCameraFollowAvailable(false);SetCameraFollowAvailable(true);
 PumpCameraFollowAt(c,100000);
 check(lastX>previous&&lastX-previous<10,"suspension without input polls resets elapsed time");
 check(memcmp(&c,&saved,sizeof(c))==0,"buffer getters restore complete context");

 seed();SetCameraStick(1,0);scratch=mem;
 PumpCameraFollowAt(c,100);check(cameras==1&&lastX>0&&lastX<25&&lastY==0,"analog stick works without follow and accelerates smoothly");
 check(mem==scratch&&memcmp(&c,&saved,sizeof(c))==0,"analog scratch and context restored");
 auto startX=lastX;PumpCameraFollowAt(c,115);check(cameras==2&&lastX>startX,"analog fifteen millisecond tick retained");
 thread.tid=8;auto startCalls=calls;PumpCameraFollowAt(c,120);check(calls==startCalls,"analog rejects unrelated owner");thread.tid=7;
 SetCameraStick(0,0);startX=lastX;PumpCameraFollowAt(c,130);PumpCameraFollowAt(c,150);check(lastX==startX&&cameraFollowManual.load()==0,"analog release stops without inertia");
 seed();SetCameraStick(1,1);PumpCameraFollowAt(c,100);check(lastX>0&&lastY<0&&std::abs(lastX+lastY)<.001,"analog screen down is negative world Y");
 const auto diagonal=std::hypot(lastX,lastY);
 seed();SetCameraStick(1,0);PumpCameraFollowAt(c,100);check(std::abs(lastX-diagonal)<.001,"analog diagonal speed normalized");
 const auto full=lastX;
 seed();SetCameraStick(.61,0);PumpCameraFollowAt(c,100);check(std::abs(lastX-full*.5)<.001,"analog half deflection gives half velocity");
 seed();SetCameraStick(.1,0);PumpCameraFollowAt(c,100);check(calls==0,"analog dead zone makes no guest calls");
 seed();SetCameraStick(-.22f,0);PumpCameraFollowAt(c,100);check(calls==0&&cameraStickSample.load()==0,"analog deadzone boundary canonical neutral");
 seed();SetCameraStick(NAN,1);PumpCameraFollowAt(c,100);check(calls==0,"analog nonfinite input neutralized");
 seed();SetCameraStick(1,0);PumpCameraFollowAt(c,100);PumpCameraFollowAt(c,140);auto wholeStick=lastX;
 seed();SetCameraStick(1,0);PumpCameraFollowAt(c,100);for(unsigned t=110;t<=140;t+=10)PumpCameraFollowAt(c,t);
 check(std::abs(lastX-wholeStick)<.001,"analog elapsed-time integration independent of poll rate");
 startX=lastX;SetCameraFollowAvailable(false);SetCameraFollowAvailable(true);PumpCameraFollowAt(c,90000);
 check(lastX-startX<25,"analog suspension cannot consume long pause");
 seed();SetCameraStick(1,0);mem[0x11b4]=0x999;PumpCameraFollowAt(c,100);check(calls==0,"analog targeting preserves original camera owner");
 seed();SetCameraStick(1,0);cancel=true;PumpCameraFollowAt(c,100);check(cameras==0,"analog epoch cancelled callback cannot apply");
 seed();SetCameraStick(1,0);fail=true;scratch=mem;
 try{PumpCameraFollowAt(c,100);check(false,"analog failure propagated");}catch(const std::runtime_error&){}
 check(mem==scratch&&memcmp(&c,&saved,sizeof(c))==0,"analog exception restores context and scratch");
 fail=false;auto failures=calls;PumpCameraFollowAt(c,200);check(calls==failures,"analog failed path latches until release");
 SetCameraStick(0,0);SetCameraStick(1,0);PumpCameraFollowAt(c,220);check(cameras==1,"analog release and repush retries fault");
 puts("PASS camera follow O2/LTO owner, selection, centroid, manual gate, lifecycle, scratch, context, nested and exceptional paths");
}
''')
cmd=['xcrun','clang++','-std=c++20','-O2','-flto','-Wall','-Wextra','-Werror','-I'+str(out/'shim'),'-I'+str(root/'tools/x86recomp/src'),'-I'+str(source),str(out/'test.cpp'),str(source/'CameraFollow.cpp'),'-o',str(out/'test')]
print(repr(cmd),flush=True);subprocess.run(cmd,check=True,timeout=40)
sys.exit(subprocess.run([sys.executable,'-I',str(root/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'test')],timeout=15).returncode)
