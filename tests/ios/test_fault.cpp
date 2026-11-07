#include "FaultProbe.h"
#include <cassert>
#include <cstdio>
#include <csignal>
int main() {
  stack_t before{}, after{};
  assert(sigaltstack(nullptr, &before) == 0);
  for (int i = 0; i < 2; ++i) {
  auto r = rf_probe_fault_redirect();
  std::fprintf(stderr, "installed=%d caught=%d restored=%d known=%d write=%d pc=%d address=%d alternate=%d\n", r.installed,r.caught,r.restored,r.writeKnown,r.wasWrite,r.pcPresent,r.addressMatched,r.handlerOnAltStack);
  assert(r.installed && r.caught && r.restored);
  assert(r.writeKnown && r.wasWrite && r.pcPresent && r.addressMatched && r.handlerOnAltStack);
  }
  assert(sigaltstack(nullptr, &after) == 0);
  assert((before.ss_flags & SS_DISABLE) == (after.ss_flags & SS_DISABLE));
  if (!(before.ss_flags & SS_DISABLE)) assert(before.ss_sp == after.ss_sp && before.ss_size == after.ss_size);
}
