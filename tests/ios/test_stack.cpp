#include <cassert>
#include <cstdint>
#include <pthread.h>
#include <stdexcept>
#include <sys/mman.h>
#include <execinfo.h>
extern "C" void rf_ios_run_on_stack(void*, size_t, void (*)());
namespace {
uintptr_t lower, upper;
bool ran;
pthread_t caller;
void callback() {
  volatile uint64_t marker = 0x12345678;
  assert(uintptr_t(&marker) >= lower && uintptr_t(&marker) < upper);
  assert(pthread_equal(caller, pthread_self()));
  void* trace[32];
  assert(backtrace(trace, 32) > 1);
  try { throw std::runtime_error("inner"); }
  catch (const std::runtime_error&) { ran = true; }
}
void throwing() { throw std::runtime_error("outer"); }
}
int main() {
  constexpr size_t size = 256u << 20;
  void* stack = mmap(nullptr, size, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0);
  assert(stack != MAP_FAILED);
  lower = uintptr_t(stack); upper = lower + size; caller = pthread_self();
  for (int i=0; i<10; ++i) { ran = false; rf_ios_run_on_stack(stack, size, callback); assert(ran); }
  bool caught = false;
  try { rf_ios_run_on_stack(stack, size, throwing); }
  catch (const std::runtime_error&) { caught = true; }
  assert(caught);
  assert(munmap(stack, size) == 0);
}
