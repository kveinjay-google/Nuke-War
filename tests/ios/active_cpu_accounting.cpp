#include "runtime/active_cpu_accounting.h"
#include <cassert>
#include <cstdint>
#include <limits>

int main() {
  recomp::stall::ActiveCpuAccounting<3> a;
  a.Begin(100, true);
  a.Charge(0, 150, true);
  a.Charge(1, 160, true);
  a.Charge(0, 180, true);
  assert(a.valid && a.ns[0] == 70 && a.ns[1] == 10);
  a.ResetFrame();
  a.Charge(2, 200, true);
  assert(a.valid && a.ns[0] == 0 && a.ns[2] == 20);
  a.Charge(0, 0, false);
  assert(!a.valid);
  a.Charge(0, 220, true);
  a.ResetFrame();
  a.Charge(0, 230, true);
  assert(a.valid && a.ns[0] == 10);
  a.ResetFrame(); // no earlier total to mask a backwards clock via overflow detection
  a.Charge(0, 229, true);
  assert(!a.valid);
  a.ResetFrame();
  a.Charge(3, 240, true);
  assert(!a.valid);
  a.Begin(0, false);
  a.ResetFrame();
  assert(!a.valid);
  a.Charge(1, 1000, true);
  assert(!a.valid && a.ns[1] == 0); // no fabricated interval across failure
  a.ResetFrame();
  a.Charge(1, 1010, true);
  assert(a.valid && a.ns[1] == 10);
  a.ns[1] = std::numeric_limits<uint64_t>::max();
  a.Charge(1, 1020, true);
  assert(!a.valid); // no wraparound
}
