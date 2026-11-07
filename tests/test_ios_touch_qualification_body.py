#!/usr/bin/env python3
"""Run locally generated 6F420DC0 with controlled capability callees.
No proprietary body is checked in; this tests aggregation, not real unit eligibility.
"""
from pathlib import Path
import subprocess,sys
r=Path(__file__).resolve().parents[1];out=r/'build/touch-qualification-body';out.mkdir(parents=True,exist_ok=True)
s=(r/'game/generated/ios-126a-atomic/gen_game_094.cpp').read_text();a=s.index('void f_6F420DC0(::recomp::Ctx& c) {');b=s.index('\n// ',a);body=s[a:b]
helpers=(r/'game/generated/ios-126a-atomic/gen_game_073.cpp').read_text()
for va in ('6F3332B0','6F3332D0'):
 start=helpers.index('void f_'+va+'(::recomp::Ctx& c) {');end=helpers.index('\n// ',start);body+='\n'+helpers[start:end]
fixture=r'''
#include "runtime/lifted.h"
#include <sys/mman.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <vector>
namespace recomp {
uint8_t* g_guest_base;
void Resume(Ctx&,GuestResume){std::abort();}
void wr(uint32_t a,uint32_t v){std::memcpy(g_guest_base+a,&v,4);}
uint32_t rd(uint32_t a){uint32_t v;std::memcpy(&v,g_guest_base+a,4);return v;}
void check(bool b,const char* n){if(!b){std::fprintf(stderr,"FAIL %s\n",n);std::exit(1);}std::printf("ok %s\n",n);}
namespace gen {
using namespace recomp::lift;
unsigned entered,left,calls;
std::map<uint32_t,uint32_t> statuses;
void f_6F3332B0(Ctx&);void f_6F3332D0(Ctx&);
void f_6F300710(Ctx& c){if(rd(c.esp)==0x6F3332B9)++entered;else if(rd(c.esp)==0x6F3332D9)++left;else std::abort();c.eax=0xa000;c.esp+=4;}
void f_6F279630(Ctx& c){
 check(rd(c.esp+4)==0xD0003&&rd(c.esp+8)==2&&rd(c.esp+12)==0&&rd(c.esp+16)==0x8000,"capability receives exact original arguments");
 ++calls;c.eax=statuses.at(c.ecx);c.esp+=20;
}
@BODY@
}
void run(const std::vector<int>& values,uint32_t expected,unsigned count,const char* name){
 gen::entered=gen::left=gen::calls=0;gen::statuses.clear();
 wr(0x51f4,values.empty()?0:0x6000);
 for(unsigned i=0;i<values.size();++i){const auto node=0x6000+i*16;wr(node+4,i+1<values.size()?node+16:0);wr(node+8,values[i]<0?0:0x7000+i*16);if(values[i]>=0)gen::statuses[0x7000+i*16]=values[i];}
 Ctx c{};c.esp=0x10000;c.ecx=0x5000;c.fs_base=0x9000;c.ebx=11;c.esi=12;c.edi=13;c.ebp=14;
 wr(0xa288,7);wr(c.fs_base,0x12345678);wr(c.esp,0x100);wr(c.esp+4,0xD0003);wr(c.esp+8,2);wr(c.esp+12,0);wr(c.esp+16,0x8000);
 gen::f_6F420DC0(c);
 check(c.eax==expected&&gen::calls==count,name);
 check(c.esp==0x10014&&c.ebx==11&&c.esi==12&&c.edi==13&&c.ebp==14,"original callee cleanup and nonvolatile registers");
 check(rd(c.fs_base)==0x12345678&&gen::entered==1&&gen::left==1&&rd(0xa288)==7,"original SEH head and enter/leave calls balanced");
}
}
int main(){using namespace recomp;
 g_guest_base=static_cast<uint8_t*>(mmap(nullptr,1ull<<32,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANON|MAP_NORESERVE,-1,0));check(g_guest_base!=MAP_FAILED,"virtual guest arena");
 run({},0xDD,0,"empty selection returns DD");
 run({0xDC},0xDC,1,"single rejection status retained");
 run({0xDD,0xDC},0xDC,2,"minimum nonzero rejection status");
 run({0},0,1,"single accepted unit returns zero");
 run({0xDC,0,0xDD},0,2,"any accepting unit short circuits mixed selection");
 run({0,0xDC},0,1,"first acceptance short circuits");
 run({-1,0xDC},0xDC,1,"null unit nodes skipped");
 run({-1},0xDD,0,"all null nodes return DD");
 check(munmap(g_guest_base,1ull<<32)==0,"guest arena released");return 0;
}
'''.replace('@BODY@',body)
(out/'test.cpp').write_text(fixture)
cmd=['xcrun','clang++','-std=c++20','-O2','-flto','-Wl,-ld_classic','-Wall','-Wextra','-Werror','-Wno-parentheses-equality','-Wno-unused-label','-Wno-unused-variable','-Wno-unused-but-set-variable','-fsanitize=address,undefined','-I'+str(r/'tools/x86recomp/src'),str(out/'test.cpp'),'-o',str(out/'test')]
subprocess.run(cmd,check=True,timeout=60)
raise SystemExit(subprocess.run([sys.executable,'-I',str(r/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'test')],timeout=15).returncode)
