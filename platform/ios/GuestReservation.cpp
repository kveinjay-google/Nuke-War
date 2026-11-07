#include "GuestReservation.h"
#include <sys/mman.h>
#include <unistd.h>
#include <cerrno>
#include <cstdio>

namespace rfios {
namespace {
int flags() { return MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE; }
void log(const char* op, void* address, uint64_t size, int protection, int result, int error) {
  std::fprintf(stderr, "VM %s address=%p size=%llu prot=%d flags=%#x result=%d errno=%d\n",
               op, address, static_cast<unsigned long long>(size), protection, flags(), result, error);
}
}
GuestReservation::~GuestReservation() { release(); }
bool GuestReservation::reserve() {
  if (base_) { errno = EALREADY; return false; }
  const long page = sysconf(_SC_PAGESIZE);
  if (page < 4096 || page % 4096) { errno = EINVAL; return false; }
  page_ = static_cast<size_t>(page);
  errno = 0;
  void* p = mmap(nullptr, kSize, PROT_NONE, flags(), -1, 0);
  const int error = errno;
  log("reserve", p, kSize, PROT_NONE, p == MAP_FAILED ? -1 : 0, error);
  if (p == MAP_FAILED) return false;
  base_ = static_cast<uint8_t*>(p);
  return true;
}
bool GuestReservation::valid(uint64_t offset, uint64_t length) const {
  if (!base_ || !length || offset >= kSize || length > kSize - offset ||
      offset % page_ || length % page_) { errno = EINVAL; return false; }
  return true;
}
bool GuestReservation::commit(uint64_t offset, uint64_t length) {
  if (!valid(offset, length)) return false;
  errno = 0;
  int result = mprotect(base_ + offset, length, PROT_READ | PROT_WRITE);
  log("commit", base_ + offset, length, PROT_READ | PROT_WRITE, result, errno);
  return result == 0;
}
bool GuestReservation::protect_readonly(uint64_t offset, uint64_t length) {
  if (!valid(offset, length)) return false;
  errno = 0;
  int result = mprotect(base_ + offset, length, PROT_READ);
  log("protect", base_ + offset, length, PROT_READ, result, errno);
  return result == 0;
}
bool GuestReservation::decommit(uint64_t offset, uint64_t length) {
  if (!valid(offset, length)) return false;
  errno = 0;
  void* p = mmap(base_ + offset, length, PROT_NONE, flags() | MAP_FIXED, -1, 0);
  log("decommit(MAP_FIXED)", p, length, PROT_NONE, p == MAP_FAILED ? -1 : 0, errno);
  return p != MAP_FAILED;
}
bool GuestReservation::release() {
  if (!base_) return true;
  errno = 0;
  int result = munmap(base_, kSize);
  log("release", base_, kSize, PROT_NONE, result, errno);
  if (!result) base_ = nullptr;
  return result == 0;
}
}
