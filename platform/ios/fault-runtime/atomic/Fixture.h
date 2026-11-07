#pragma once
#include <cstdlib>
#include <cstring>
#include <sys/mman.h>
#include "runtime/runtime.h"
#include "runtime/hle/hle.h"
#include "runtime/lifted.h"
#include "AtomicFixture.h"
#ifndef RECOMP_FAULTABLE_MEMORY
#error Atomic fixture requires the real faultable runtime
#endif
namespace atomic_fixture {
inline int mode = -1, operation = -1, touched = 0, finished = 0;
struct Result {
  unsigned resumed, faults, invalid;
  uint64_t memory = 0;
  uint32_t eax = 0, edx = 0, flags = 0;
  bool checked = false, passed = false;
};
inline bool SelectOperation(const char* name) {
  for (int i = 0; i < 8; ++i) if (!std::strcmp(name, operations[i])) { operation = i; return true; }
  return false;
}
inline bool ValidMode(int value) {
  for (int candidate : modes) if (value == candidate) return true;
  return false;
}
inline uint32_t Mode(recomp::Ctx&) {
  recomp::Wr32(0x402F30, uint32_t(operation));
  if (mode & 128) {
    auto& mem = recomp::g_proc->mem;
    if (!mem.Commit(0x20000000, 0x4000, recomp::Prot::RW) ||
        mprotect(mem.ptr(0x20000000), mem.host_page_size(), PROT_READ)) std::abort();
  }
  return uint32_t(mode);
}
inline uint32_t Repair(recomp::Ctx&) {
  auto& mem = recomp::g_proc->mem;
  if (mprotect(mem.ptr(0x20000000), mem.host_page_size(), PROT_READ | PROT_WRITE)) std::abort();
  return 0;
}
inline uint32_t Touch(recomp::Ctx&) { ++touched; return 0; }
inline uint32_t Callback(recomp::Ctx& c) { return recomp::CallGuest(c, recomp::hle::Arg(c,0), {}); }
inline Result Check(recomp::Ctx& c) {
  ++finished;
  Result r{recomp::hle::Arg(c,0), recomp::Rd32(0x402F08), recomp::Rd32(0x402F0C)};
  r.passed = finished == 1 && recomp::kLiftedFunctionCount == 5 &&
      r.faults == unsigned(1 + bool(mode & 32) + bool(mode & 64)) && !r.invalid &&
      r.resumed == unsigned(mode & 1) && recomp::hle::t_hle_depth == 1 &&
      touched == int((mode & 2) != 0 && !(mode & 16));
  if (!(mode & 1)) {
    r.checked = true;
    r.memory = recomp::Rd64(0x20000000);
    r.eax = recomp::Rd32(0x402F20); r.edx = recomp::Rd32(0x402F28);
    r.flags = recomp::Rd32(0x402F24) & 0x8d5;
    const auto& e = expected[operation];
    r.passed &= r.memory == e.memory && r.eax == e.eax && r.edx == e.edx && r.flags == e.flags;
  }
  return r;
}
inline recomp::hle::Registrar modeRegistrar("faulttest.dll", "Mode", 0, Mode),
    touchRegistrar("faulttest.dll", "Touch", 0, Touch),
    callbackRegistrar("faulttest.dll", "Callback", 1, Callback),
    repairRegistrar("faulttest.dll", "Repair", 0, Repair);
}
