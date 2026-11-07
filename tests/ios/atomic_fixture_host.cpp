#include <cstdio>
#include "Fixture.h"
using namespace atomic_fixture;
static uint32_t Finish(recomp::Ctx& c) {
  auto r = Check(c);
  std::fprintf(stderr, "ATOMIC %s op=%s mode=%d faults=%u invalid=%u resumed=%u touched=%d depth=%d checked=%d memory=%llx eax=%x edx=%x flags=%x\n",
    r.passed ? "PASS" : "FAIL", operations[operation], mode, r.faults, r.invalid, r.resumed,
    touched, recomp::hle::t_hle_depth, r.checked, (unsigned long long)r.memory, r.eax, r.edx, r.flags);
  if (!r.passed) std::abort();
  return 0;
}
static recomp::hle::Registrar finishRegistrar("faulttest.dll", "Finish", 1, Finish);
int main(int argc, char** argv) {
  if (argc != 4 || !SelectOperation(argv[2])) return 2;
  mode = std::atoi(argv[3]); if (!ValidMode(mode)) return 2;
  recomp::GameConfig g; g.id="atomicfixture"; g.guest_dir="C:\\T"; g.exe_name="t.exe";
  int r = recomp::RunProcess(g, argv[1], std::string(argv[1]).substr(0,std::string(argv[1]).find_last_of('/')), " ");
  return r ? r : 4;
}
