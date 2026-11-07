#!/usr/bin/env python3
"""Execute the production cancellation callback with bounded guest-call doubles."""
from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parents[1]
out=root/'build/touch-cancel-test';(out/'runtime').mkdir(parents=True,exist_ok=True)
(out/'runtime/runtime.h').write_text('''#pragma once
#include "runtime/ctx.h"
#include <initializer_list>
namespace recomp {uint32_t Rd32(uint32_t);uint32_t CallGuest(Ctx&,uint32_t,std::initializer_list<uint32_t>);}
''')
(out/'test.cpp').write_text('''#include "runtime/runtime.h"
#include "runtime/hle/native_cancel_event.h"
#include "TouchGameQueue.h"
#include <map>
#include <vector>
#include <stdexcept>
#include <cstdio>
#include <cstdlib>
namespace recomp {
std::map<uint32_t,uint32_t> mem;
std::vector<uint32_t> calls;
bool fail=false;
uint32_t Rd32(uint32_t va){return mem[va];}
uint32_t CallGuest(Ctx& c,uint32_t va,std::initializer_list<uint32_t> args){
 calls.push_back(va==0x1234?*(args.begin()+1):va);c.eax=999;c.esp-=16;
 if(fail)throw std::runtime_error("guest");return 0;
}
}
void check(bool b,const char* why){if(!b){fprintf(stderr,"FAIL %s\\n",why);exit(1);}}
int main(){using namespace recomp;
refrozen::touch::RegisterTouchCancel();auto handler=hle::nativeCancelHandler.load();check(handler,"registered");
mem={{0x6FAB65F4,0x1000},{0x1028,0},{0x1058,0x2000},{0x2034,0x3000},{0x3010,1},{0x6FAB4F80,0x4000},{0x41b4,0x5000},{0x4214,0x5000}};
Ctx c{};c.eax=42;c.esp=0x100000;handler(c,1,0x1234,false);
check(calls==std::vector<uint32_t>{0x100,0x101,0x6F3BBAA0},"native Esc down/up precedes real deselection");
check(c.eax==42&&c.esp==0x100000,"register and stack restoration");
calls.clear();handler(c,1,0x1234,true);check(calls==std::vector<uint32_t>{0x6F3BBAA0},"two-finger deselection cannot cancel construction");
calls.clear();mem[0x3010]=0;handler(c,1,0x1234,false);check(calls.empty(),"empty normal selection is a no-op");
mem[0x41b4]=0x6000;handler(c,1,0x1234,false);check(calls==std::vector<uint32_t>{0x100,0x101},"targeting cancels without clearing selection");
fail=true;try{handler(c,1,0x1234,false);check(false,"exception propagated");}catch(const std::runtime_error&){}
check(c.eax==42&&c.esp==0x100000,"exception restores context");puts("PASS production touch cancellation callback");}
''')
cmd=['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Werror','-I'+str(out),'-I'+str(root/'tools/x86recomp/src'),'-I'+str(root/'tools/ios-media/include'),'-I'+str(root/'platform/ios/game'),str(out/'test.cpp'),str(root/'platform/ios/game/TouchCancel.cpp'),'-o',str(out/'test')]
subprocess.run(cmd,check=True,timeout=45)
subprocess.run([sys.executable,'-I',str(root/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'test')],check=True,timeout=15)
