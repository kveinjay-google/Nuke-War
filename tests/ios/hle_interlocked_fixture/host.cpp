#include "runtime/runtime.h"
#include "runtime/hle/hle.h"
#include <cstdio>
#include <cstdlib>
static int mode, seen, operation;
static uint32_t Mode(recomp::Ctx&) { return mode; }
static uint32_t Operation(recomp::Ctx&) { return operation; }
static uint32_t HandlerSeen(recomp::Ctx&) {
  ++seen;
  std::fprintf(stderr,"GUEST_HANDLER_ENTERED count=%d\n",seen);
  return 0;
}
static uint32_t Touch(recomp::Ctx&) { std::abort(); }
static uint32_t Callback(recomp::Ctx&) { std::abort(); }
static uint32_t Finish(recomp::Ctx& c) {
  const auto resumed=recomp::hle::Arg(c,0);
  const auto faults=recomp::Rd32(0x402F08), invalid=recomp::Rd32(0x402F0C);
  const bool control=mode==256;
  const bool unwind=bool(mode&1);
  const unsigned expected_faults=control?0:1+bool(mode&96);
  bool ok=invalid==0 && faults==expected_faults && seen==int(expected_faults)
    && resumed==unsigned(unwind) && recomp::hle::t_hle_depth==1;
  // Never read the intentionally uncommitted target after GuestResume.
  const uint32_t expected_mem=(mode&2)?1:operation==0?1:operation==1?0xffffffffu:operation==4?0:9;
  const uint32_t expected_result=(mode&2)?1:operation==0?1:operation==1?0xffffffffu:0;
  if (!unwind) ok=ok && recomp::Rd32(0x20000000)==expected_mem && recomp::Rd32(0x402F20)==expected_result;
  else ok=ok && recomp::Rd32(0x402F20)==0; // Faulting operation did not return.
  if(mode&96) ok=ok && recomp::Rd32(0x21000000)==1;
  std::fprintf(stderr,"HLE_INTERLOCKED %s mode=%d op=%d faults=%u invalid=%u resumed=%u seen=%d depth=%d\n",
    ok?"PASS":"FAIL",mode,operation,faults,invalid,resumed,seen,recomp::hle::t_hle_depth);
  if(!ok) std::abort();
  return 0;
}
static recomp::hle::Registrar a("faulttest.dll","Mode",0,Mode),
 b("faulttest.dll","Finish",1,Finish),c("faulttest.dll","Touch",0,Touch),
 d("faulttest.dll","Callback",1,Callback),e("faulttest.dll","HandlerSeen",0,HandlerSeen),
 f("faulttest.dll","Operation",0,Operation);
int main(int argc,char**argv) {
  if(argc!=4) return 2;
  mode=std::atoi(argv[2]); operation=std::atoi(argv[3]);
  if(mode<0 || operation<0 || operation>4)return 2;
  std::fprintf(stderr,"HLE_INTERLOCKED_START mode=%d expected=%s\n",mode,
    mode==256?"committed-control":(mode&1)?"guest-resume":"guest-repair-continue");
  recomp::GameConfig g;g.id="hleinterlockedfixture";g.guest_dir="C:\\T";g.exe_name="t.exe";
  return recomp::RunProcess(g,argv[1],std::string(argv[1]).substr(0,std::string(argv[1]).find_last_of('/'))," ");
}
