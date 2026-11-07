#!/usr/bin/env python3
"""Actual observer wrappers with controlled raw-handler/picker callees; no game UI."""
from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parents[1];out=root/'build/touch-target-bridge';out.mkdir(parents=True,exist_ok=True)
shim=out/'shim/runtime';shim.mkdir(parents=True,exist_ok=True)
(shim/'runtime.h').write_text('#pragma once\n#include "runtime/ctx.h"\nnamespace recomp {uint32_t Rd32(uint32_t); void Wr32(uint32_t,uint32_t);bool EvalGuestExpr(const char*,uint32_t*);}\n')
(out/'test.cpp').write_text(r'''
#include "runtime/runtime.h"
#include "runtime/hle/native_touch_dispatch.h"
#include <map>
#include <stdexcept>
#include <cstdio>
#include <cstdlib>
namespace recomp {
std::map<uint32_t,uint32_t> mem;
unsigned reads=0;uint32_t Rd32(uint32_t a){++reads;return mem.at(a);}
void Wr32(uint32_t a,uint32_t v){mem[a]=v;}
bool EvalGuestExpr(const char* e,uint32_t* v){unsigned a=0;if(std::sscanf(e,"[0x%x]",&a)!=1||!mem.count(a))return false;*v=Rd32(a);return true;}
namespace hle {thread_local uint64_t token;uint64_t CurrentNativeTouchToken(){return token;}uint64_t ExchangeNativeTouchToken(uint64_t n){auto p=token;token=n;return p;}}
namespace gen {
void f_6F3983E0(Ctx&);void f_6F397900(Ctx&);
void f_6F381F30_lifted(Ctx&){}
void f_6F37C150_lifted(Ctx&){}
int rawCalls=0,pickerCalls=0;bool throwing=false;
void f_6F397900_lifted(Ctx& c){++pickerCalls;mem[0x400c]=0x5000;c.eax=1;c.esp+=24;if(throwing)throw std::runtime_error("picker");}
void f_6F3983E0_lifted(Ctx& c){++rawCalls;auto s=c.esp; c.esp=0x3000;mem[c.esp]=0x6F39864B;mem[c.esp+12]=0x4000;f_6F397900(c);c.esp=s+8;c.eax=77;}
}
}
void check(bool b,const char* n){if(!b){std::fprintf(stderr,"FAIL %s\n",n);std::exit(1);}std::printf("ok %s\n",n);}
int main(int argc,char**){using namespace recomp;const bool enabled=argc==1;setenv("REFROZEN_TRACE_TOUCH_TARGET",enabled?"1":"0",1);
// Original request kind/filter words are read by current picker diagnostics.
mem[0x4000]=3;mem[0x4004]=0x236;
mem[0x5000]=0x6F931934;mem[0x5030]=0x68706561;mem[0x2004]=0x6000;mem[0x6014]=1;mem[0x6024]=0x3f000000;mem[0x6028]=0x3f000000;
Ctx c{};c.esp=0x2000;c.ecx=0x7000;
{hle::NativeTouchCallbackScope s(41);gen::f_6F3983E0(c);check(hle::CurrentNativeTouchToken()==41,"source unchanged after observer");}
check(c.esp==0x2008&&c.eax==77&&gen::rawCalls==1&&gen::pickerCalls==1,"original return and stack preserved");
c.esp=0x2000;gen::f_6F3983E0(c);check(gen::rawCalls==2&&gen::pickerCalls==2,"physical input original body always executes");
gen::throwing=true;c.esp=0x2000;try{hle::NativeTouchCallbackScope s(42);gen::f_6F3983E0(c);}catch(const std::runtime_error&){}gen::throwing=false;
check(!hle::CurrentNativeTouchToken(),"original exception propagates and caller source restores");
// A picker outside the raw-handler activation must not retain its token/frame.
c.esp=0x3000;gen::f_6F397900(c);check(c.eax==1&&c.esp==0x3018,"standalone picker unaffected after unwind");
check(reads>0,"native provenance records fresh picker even with diagnostics disabled");
return 0;}
''')
cmd=['xcrun','clang++','-std=c++20','-O2','-flto','-Wl,-ld_classic','-Wall','-Wextra','-Werror','-fsanitize=address,undefined','-I'+str(out/'shim'),'-I'+str(root/'tools/x86recomp/src'),str(out/'test.cpp'),str(root/'platform/ios/game/TouchGameTarget.cpp'),'-o',str(out/'test')]
subprocess.run(cmd,check=True,timeout=60)
result=subprocess.run([sys.executable,'-I',str(root/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'test')],capture_output=True,text=True,timeout=15)
print(result.stdout+result.stderr,end='');assert result.returncode==0
rows=[line for line in result.stderr.splitlines() if line.startswith('TOUCH_TARGET ')]
assert len(rows)==2 and 'token=41' in rows[0] and 'token=0' in rows[1],rows
assert all('button=1' in line and 'result=1 target=00005000 vtable=6f931934 field30=68706561' in line for line in rows),rows
print('ok exact scoped target diagnostic rows; no stale frame after unwind')
result=subprocess.run([sys.executable,'-I',str(root/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'test'),'--disabled'],capture_output=True,text=True,timeout=15)
print(result.stdout+result.stderr,end='');assert result.returncode==0 and 'TOUCH_TARGET ' not in result.stderr
