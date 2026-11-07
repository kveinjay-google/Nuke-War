#include "GuestReservation.h"
#include <cassert>
#include <cstdint>
int main() {
  rfios::GuestReservation memory;
  assert(!memory.commit(0, 4096));
  assert(memory.reserve());
  assert(memory.size() == uint64_t{1} << 32);
  assert(memory.page_size() >= 4096);
  assert(!memory.commit(1, 4096));
  assert(!memory.commit((uint64_t{1} << 32) - 4096, 8192));
  assert(!memory.commit(UINT64_MAX, 4096));
  assert(memory.commit(0x10000, memory.page_size()));
  auto* p = memory.at(0x10000);
  p[0] = 0x5a;
  assert(p[0] == 0x5a);
  assert(memory.protect_readonly(0x10000, memory.page_size()));
  assert(memory.decommit(0x10000, memory.page_size()));
  assert(memory.commit(0x10000, memory.page_size()));
  assert(p[0] == 0);
  assert(memory.release());
  assert(memory.at(0) == nullptr);
}
