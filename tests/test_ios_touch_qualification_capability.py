#!/usr/bin/env python3
"""Run locally generated 6F279630 with controlled ability callbacks.
No proprietary body is checked in; this tests capability control flow, not real unit eligibility.
"""
from pathlib import Path
import subprocess,sys
r=Path(__file__).resolve().parents[1];out=r/'build/touch-qualification-capability';out.mkdir(parents=True,exist_ok=True)
s=(r/'game/generated/ios-126a-atomic/gen_game_055.cpp').read_text();a=s.index('void f_6F279630(::recomp::Ctx& c) {');b=s.index('\n// ',a);body=s[a:b]
for file,va in (('gen_game_094.cpp','6F420DC0'),('gen_game_073.cpp','6F3332B0'),('gen_game_073.cpp','6F3332D0')):
 source=(r/'game/generated/ios-126a-atomic'/file).read_text();a=source.index('void f_'+va+'(::recomp::Ctx& c) {');b=source.index('\n// ',a);body+='\n'+source[a:b]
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
void f_6F3332B0(Ctx&);void f_6F3332D0(Ctx&);
unsigned calls; uint32_t owner,status; int secondStatus;
void f_6F300710(Ctx& c){c.eax=0xa000;c.esp+=4;}
void f_6F4786B0(Ctx& c){c.eax=c.ecx==0x61dc?0x7200:c.ecx==0x51dc?0x7000:(c.ecx==0x7024&&secondStatus>=0?0x7100:0);c.esp+=4;}

@BODY@
}
void Dispatch(Ctx& c,uint32_t target,uint32_t){
 check(c.ecx==0x7000||c.ecx==0x7100||c.ecx==0x7200,"ability receiver preserved");
 if(target==0x1100){c.eax=gen::owner;c.esp+=4;return;}
 check(target==0x1200,"ability command callback resolved");
 check(rd(c.esp+4)==0xD0003&&rd(c.esp+8)==0&&rd(c.esp+12)==0x8000&&rd(c.esp+16)==3,"callback receives original command flags target mode");
 ++gen::calls;c.eax=c.ecx==0x7200?0:c.ecx==0x7100?uint32_t(gen::secondStatus):gen::status;c.esp+=20;
}
void run(uint32_t status,uint32_t owner,uint32_t f40,uint32_t f3c,uint32_t f44,uint32_t initial,uint32_t expected,uint32_t global,unsigned count,const char* name,int second=-1){
 gen::secondStatus=second;gen::calls=0;gen::status=status;gen::owner=owner;
 wr(0x51dc,0);wr(0x51e0,0);wr(0x7000,0x9000);wr(0x90a0,0x1100);wr(0x9260,0x1200);
 wr(0x7100,0x9000);wr(0x7124,0xffffffff);wr(0x7128,0xffffffff);wr(0x7140,0);wr(0x713c,0);wr(0x7144,0);
 wr(0x7024,second>=0?0:0xffffffff);wr(0x7028,0xffffffff);wr(0x7040,f40);wr(0x703c,f3c);wr(0x7044,f44);wr(0x6fab4258,initial);
 Ctx c{};c.esp=0x10000;c.ecx=0x5000;c.ebx=11;c.esi=12;c.edi=13;c.ebp=14;
 wr(c.esp,0x100);wr(c.esp+4,0xD0003);wr(c.esp+8,0);wr(c.esp+12,2);wr(c.esp+16,0x8000);
 gen::f_6F279630(c);
 check(c.eax==expected&&gen::calls==count,name);
 check(rd(0x6fab4258)==global,"original global side effect retained");
 check(c.esp==0x10014&&c.ebx==11&&c.esi==12&&c.edi==13&&c.ebp==14,"original callee cleanup and nonvolatile registers");
}
}
int main(){using namespace recomp;
 g_guest_base=static_cast<uint8_t*>(mmap(nullptr,1ull<<32,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANON|MAP_NORESERVE,-1,0));check(g_guest_base!=MAP_FAILED,"virtual guest arena");
 run(0xDC,2,0,0,0,0,0xDC,1,1,"DC sets global flag");
 run(0xDD,2,0,0,0,0,0xDD,0,1,"DD leaves global flag");
 run(0,2,0,0,0,0,0,0,1,"acceptance leaves global flag");
 run(0,2,0,0,0,7,0,7,1,"acceptance does not clear existing flag");
 run(0,1,0,0,0,0,0xDD,0,0,"owner mismatch skips command callback");
 run(0,2,1,0,0,0,0xDD,0,1,"positive field40 rejects");
 run(0,2,0,1,0,0,0xB9,0,1,"positive field3c rejects");
 run(0,2,0,0,1,0,0xB9,0,1,"positive field44 rejects");
 run(0,2,0xffffffff,0xffffffff,0xffffffff,0,0,0,1,"signed negative fields allow acceptance");
 run(0xDC,2,0,0,0,0,0,1,2,"later accepting ability retains earlier DC side effect",0);
 run(0xDC,2,0,0,0,0,0xDC,1,2,"ability rejection minimum retained",0xDD);
 gen::secondStatus=-1;gen::status=0xDC;gen::owner=2;gen::calls=0;
 wr(0x51dc,0);wr(0x51e0,0);wr(0x61dc,0);wr(0x61e0,0);
 wr(0x7024,0xffffffff);wr(0x7028,0xffffffff);
 wr(0x7200,0x9000);wr(0x7240,0);wr(0x723c,0);wr(0x7244,0);
 wr(0x41f4,0x4300);wr(0x4304,0x4310);wr(0x4308,0x5000);wr(0x4314,0);wr(0x4318,0x6000);
 wr(0x6fab4258,0);wr(0xa288,7);wr(0xb000,0x12345678);
 Ctx mixed{};mixed.ecx=0x4000;mixed.esp=0x10000;mixed.fs_base=0xb000;
 wr(mixed.esp,0x100);wr(mixed.esp+4,0xD0003);wr(mixed.esp+8,0);wr(mixed.esp+12,2);wr(mixed.esp+16,0x8000);
 gen::f_6F420DC0(mixed);
 check(mixed.eax==0&&gen::calls==2,"original aggregate and capability bodies accept later selected unit");
 check(rd(0x6fab4258)==1,"aggregate acceptance retains earlier selected unit side effect");
 check(mixed.esp==0x10014&&rd(0xb000)==0x12345678&&rd(0xa288)==7,"combined original stack SEH head and UI counter restored");
 check(munmap(g_guest_base,1ull<<32)==0,"guest arena released");return 0;
}
'''.replace('@BODY@',body)
(out/'test.cpp').write_text(fixture)
cmd=['xcrun','clang++','-std=c++20','-O2','-flto','-Wl,-ld_classic','-Wall','-Wextra','-Werror','-Wno-parentheses-equality','-Wno-unused-label','-Wno-unused-variable','-Wno-unused-but-set-variable','-fsanitize=address,undefined','-I'+str(r/'tools/x86recomp/src'),str(out/'test.cpp'),'-o',str(out/'test')]
subprocess.run(cmd,check=True,timeout=60)
raise SystemExit(subprocess.run([sys.executable,'-I',str(r/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'test')],timeout=15).returncode)
