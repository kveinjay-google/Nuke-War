#pragma once
#include <cstdlib>
#include <cstring>
#include "runtime/runtime.h"
#include "runtime/hle/hle.h"
#include "runtime/lifted.h"
namespace hle_fixture {
inline int mode=-1, operation=-1, seen=0, finished=0;
inline const char* operations[]={"inc32","dec32","exchange32","compare32","compare32fail"};
inline bool SelectOperation(const char* s) { for(int i=0;i<5;++i) if(!strcmp(s,operations[i])) {operation=i;return true;} return false; }
inline bool ValidMode(int v) { for(int m:{256,0,1,128,129,512,513,32,33,160,161,64,65}) if(v==m)return true; return operation==0&&(v==2||v==3); }
inline uint32_t Mode(recomp::Ctx&){return mode;}
inline uint32_t Operation(recomp::Ctx&){return operation;}
inline uint32_t HandlerSeen(recomp::Ctx&){++seen;return 0;}
inline uint32_t Touch(recomp::Ctx&){std::abort();}
inline uint32_t Callback(recomp::Ctx&){std::abort();}
struct Result {unsigned resumed,faults,invalid; uint32_t memory=0,eax=0,nested=0; bool checked=false,passed=false;};
inline uint32_t ExpectedMemory(){return (mode&2)?1:operation==0?1:operation==1?0xffffffffu:operation==4?0:9;}
inline uint32_t ExpectedResult(){return (mode&2)?1:operation==0?1:operation==1?0xffffffffu:0;}
inline Result Check(recomp::Ctx& c){
 ++finished; Result r{recomp::hle::Arg(c,0),recomp::Rd32(0x402F08),recomp::Rd32(0x402F0C)};
 unsigned faults=mode==256?0:1+bool(mode&96);
 r.passed=finished==1&&recomp::kLiftedFunctionCount==5&&!r.invalid&&r.faults==faults&&seen==int(faults)&&r.resumed==unsigned(mode&1)&&recomp::hle::t_hle_depth==1;
 r.eax=recomp::Rd32(0x402F20);
 if(!(mode&1)){r.checked=true;r.memory=recomp::Rd32(0x20000000);r.passed &= r.memory==ExpectedMemory()&&r.eax==ExpectedResult();}
 else r.passed &=r.eax==0;
 if(mode&96){r.nested=recomp::Rd32(0x21000000);r.passed &= r.nested==1;}
 return r;
}
inline recomp::hle::Registrar a("faulttest.dll","Mode",0,Mode),b("faulttest.dll","Operation",0,Operation),c("faulttest.dll","HandlerSeen",0,HandlerSeen),d("faulttest.dll","Touch",0,Touch),e("faulttest.dll","Callback",1,Callback);
}
