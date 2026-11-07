#!/usr/bin/env python3
"""Actual CallGuest/Resume bodies; instrument dispatch, memory and timing only."""
from pathlib import Path
import os,subprocess,sys
ROOT=Path(os.environ.get('REFROZEN_ROOT',Path(__file__).resolve().parents[1]))
X86=Path(os.environ.get('REFROZEN_X86RECOMP',ROOT/'tools/x86recomp'))
source=(X86/'src/runtime/process.cpp').read_text()
start=source.index('namespace hle {\nnamespace {')
body=source[start:source.index('\nThread* CreateGuestThread(',start)]
s=(X86/'src/runtime/dispatch.cpp').read_text();resume=s[s.index('void Resume(Ctx& c, GuestResume r) {'):s.index('\nvoid Unimplemented(',s.index('void Resume(Ctx& c, GuestResume r) {'))]
fixture=r'''#include "runtime/lifted.h"
#include "runtime/hle/native_touch_dispatch.h"
#include <initializer_list>
#include <iterator>
#include <cstdio>
#include <cstdlib>
#include <stdexcept>
#include <thread>
namespace recomp {
namespace hle {thread_local int t_hle_depth=7;}
namespace stall {constexpr int kGuest=1;struct Scope{explicit Scope(int){}};}
constexpr uint32_t kReturnToHost=0xfffffffe;
void Wr32(uint32_t,uint32_t){}
uint32_t CallGuest(Ctx&,uint32_t,std::initializer_list<uint32_t>);
uint32_t CallGuestWithNativeTouch(Ctx&,uint32_t,std::initializer_list<uint32_t>,uint64_t);
void check(bool ok,const char* name){if(!ok){std::fprintf(stderr,"FAIL %s\n",name);std::exit(1);}std::printf("ok %s\n",name);}
void Dispatch(Ctx& c,uint32_t target,uint32_t){
 switch(target){
 case 1:{
  check(hle::CurrentNativeTouchToken()==41,"explicit callback activates source");
  CallGuest(c,2,{});
  check(hle::CurrentNativeTouchToken()==41,"unknown callback restores outer source");
  std::thread worker([]{
    check(!hle::CurrentNativeTouchToken(),"other thread starts without source");
    Ctx other{};other.esp=0x20000;CallGuestWithNativeTouch(other,3,{},42);
    check(!hle::CurrentNativeTouchToken(),"other thread retires its source");
  });worker.join();
  check(hle::CurrentNativeTouchToken()==41,"other thread preserves caller source");
  CallGuestWithNativeTouch(c,3,{},42);
  check(hle::CurrentNativeTouchToken()==41,"tagged callback restores outer source");
  Resume(c,{6,123,0});
  check(hle::CurrentNativeTouchToken()==41,"same-frame Resume retains callback source");
  c.eax=99;return;}
 case 2:check(!hle::CurrentNativeTouchToken(),"all default callbacks mask source");return;
 case 3:check(hle::CurrentNativeTouchToken()==42,"nested explicit source");return;
 case 4:throw std::runtime_error("test");
 case 5:throw GuestResume{6,456,0};
 case 6:check(hle::CurrentNativeTouchToken()==41,"Resume dispatch has current source");throw GuestResume{7,123,0};
 case 7:check(hle::CurrentNativeTouchToken()==41,"repeated Resume preserves source");return;
 }
}
''' + body + '\n' + resume + r'''
}
int main(){using namespace recomp;Ctx c{};c.esp=0x10000;
 check(CallGuestWithNativeTouch(c,1,{1,2},41)==99,"callback returns original result");
 check(c.esp==0x10000&&hle::t_hle_depth==7&&!hle::CurrentNativeTouchToken(),"normal callback clears source and restores stack depth");
 try{CallGuestWithNativeTouch(c,4,{},43);}catch(const std::runtime_error&){}
 check(!hle::CurrentNativeTouchToken()&&hle::t_hle_depth==7,"C++ unwind clears source");
 try{CallGuestWithNativeTouch(c,5,{},44);}catch(const GuestResume& r){check(r.ebp==456,"GuestResume payload unchanged");}
 check(!hle::CurrentNativeTouchToken()&&hle::t_hle_depth==7,"escaping GuestResume clears source");
 return 0;}
'''
out=ROOT/'build/native-touch-callback';out.mkdir(exist_ok=True);p=out/'callback.cpp';p.write_text(fixture)
cmd=['xcrun','clang++','-std=c++20','-O2','-flto','-Wl,-ld_classic','-Wall','-Wextra','-Werror','-fsanitize=address,undefined','-fno-sanitize-recover=all','-I'+str(X86/'src'),str(p),'-o',str(out/'test')]
print('compile:',repr(cmd),flush=True);subprocess.run(cmd,check=True,timeout=60)
raise SystemExit(subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'test')],timeout=15).returncode)
