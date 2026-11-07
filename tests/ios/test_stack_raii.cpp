// Synchronous exception prerequisite, independent of signal redirection.
#include <cassert>
#include <cstdio>
#include <cstdint>
#include <pthread.h>
#include <sys/mman.h>
#include <unistd.h>
#include <mach/mach.h>
#include <mach/mach_vm.h>
extern "C" void rf_ios_run_on_stack(void*, size_t, void (*)());
namespace {
int destroyed;
uintptr_t lower, upper;
pthread_t caller;
struct Exit {};
struct Guard { ~Guard() { ++destroyed; } };
__attribute__((noinline)) void inner() {
  Guard guard;
  volatile int marker = 0;
  assert(uintptr_t(&marker) >= lower && uintptr_t(&marker) < upper);
  assert(pthread_equal(caller, pthread_self()));
  throw Exit{};
}
void callback() { Guard guard; inner(); }
struct Mapping {
  void* address;
  size_t size;
  ~Mapping() { assert(munmap(address, size) == 0); ++destroyed; }
};
}
int main() {
  constexpr size_t size = 256u << 20;
  for (int i = 0; i < 3; ++i) {
    destroyed = 0;
    void* address = mmap(nullptr, size, PROT_READ | PROT_WRITE,
                         MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0);
    assert(address != MAP_FAILED);
    lower = uintptr_t(address); upper = lower + size; caller = pthread_self();
    bool caught = false;
    try {
      Mapping mapping{address, size};
      Guard guard;
      rf_ios_run_on_stack(address, size, callback);
    } catch (const Exit&) { caught = true; }
    assert(caught && destroyed == 4);
    // Query the VM map: mincore on Darwin can succeed for an unmapped hole.
    mach_vm_address_t next = uintptr_t(address);
    mach_vm_size_t mappedSize = 0;
    vm_region_basic_info_data_64_t info{};
    mach_msg_type_number_t count = VM_REGION_BASIC_INFO_COUNT_64;
    mach_port_t object = MACH_PORT_NULL;
    kern_return_t status = mach_vm_region(mach_task_self(), &next, &mappedSize,
        VM_REGION_BASIC_INFO_64, reinterpret_cast<vm_region_info_t>(&info),
        &count, &object);
    if (object != MACH_PORT_NULL) mach_port_deallocate(mach_task_self(), object);
    assert(status == KERN_INVALID_ADDRESS || (status == KERN_SUCCESS && next >= upper));
  }
  std::puts("PASS optimized synchronous alternate-stack RAII and release");
}
