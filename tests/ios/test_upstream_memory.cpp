#include "runtime/guest_memory.h"
#include <cassert>
#include <sys/mman.h>
int main() {
  recomp::GuestMemory m;
  assert(m.Reserve());
  assert(m.host_page_size() % 4096 == 0);
  assert(m.Commit(0x10000, 4096, recomp::Prot::RW));
  assert(m.Commit(0x11000, 4096, recomp::Prot::RW));
  m.write<uint32_t>(0x10000, 0x12345678);
  m.write<uint32_t>(0x11000, 0xabcdef01);
  assert(m.Protect(0x10000, 4096, recomp::Prot::R));
  assert(m.QueryProt(0x10000) == recomp::Prot::R);
  assert(m.QueryProt(0x11000) == recomp::Prot::RW);
  m.Decommit(0x10000, 4096);
  assert(!m.IsCommitted(0x10000));
  assert(m.read<uint32_t>(0x11000) == 0xabcdef01);
  assert(m.Commit(0x10000, 4096, recomp::Prot::RW));
  assert(m.read<uint32_t>(0x10000) == 0);
  assert(munmap(m.base(), recomp::GuestMemory::kSize) == 0);
}
