#include "runtime/host_thread_stack.h"
#include <pthread.h>
#include <mach/mach.h>
#include <mach/mach_vm.h>
#include <sys/mman.h>
#include <unistd.h>
#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <stdexcept>
#include <limits>
extern "C" void rf_ios_run_on_stack(void*, size_t, void (*)());
namespace recomp::platform {
// Same adapter as platform.cpp's iOS branch; exercise production assembly on Mac.
void RunOnStack(void* p, size_t n, void (*fn)()) { rf_ios_run_on_stack(p,n,fn); }
}
using recomp::RunWithGuestHostStack;
struct State { void* page=nullptr; bool ran=false; bool cleaned=false; bool thrown=false; size_t bootstrap=0; };
void Require(bool ok, const char* label) { if(!ok) { std::fprintf(stderr,"FAIL %s\n",label); std::abort(); } }
bool Mapped(void* pointer) {
  mach_vm_address_t address=mach_vm_address_t(pointer);
  mach_vm_size_t size=0;
  vm_region_basic_info_data_64_t info{};
  mach_msg_type_number_t count=VM_REGION_BASIC_INFO_COUNT_64;
  mach_port_t object=MACH_PORT_NULL;
  auto rc=mach_vm_region(mach_task_self(),&address,&size,VM_REGION_BASIC_INFO_64,
                        reinterpret_cast<vm_region_info_t>(&info),&count,&object);
  if (MACH_PORT_VALID(object)) mach_port_deallocate(mach_task_self(),object);
  return rc==KERN_SUCCESS && address<=mach_vm_address_t(pointer) &&
         mach_vm_address_t(pointer)-address<size;
}
void* Deep(void* arg) {
  auto* s=static_cast<State*>(arg);
  volatile unsigned char pages[2u<<20];
  for(size_t i=0;i<sizeof pages;i+=16384) pages[i]=0x5a;
  s->page=(void*)((uintptr_t)&pages[0] & ~(uintptr_t(sysconf(_SC_PAGESIZE))-1));
  s->ran=true;
  for(size_t i=0;i<sizeof pages;i+=16384) Require(pages[i]==0x5a,"large alternate stack writable");
  return arg;
}
struct Cleanup { State* s; ~Cleanup(){s->cleaned=true;} };
void* Throw(void* arg) { auto* s=static_cast<State*>(arg); Cleanup cleanup{s}; Deep(arg); throw std::runtime_error("expected"); }
void* Worker(void* arg) {
  auto* s=static_cast<State*>(arg);
  s->bootstrap=pthread_get_stacksize_np(pthread_self());
  Require(s->bootstrap < (256u<<20),"ordinary pthread bootstrap stack");
  auto invalid=RunWithGuestHostStack(-1,Deep,arg);
  Require(invalid.error==EINVAL && !s->ran,"negative rejected before callback/allocation");
  Require(RunWithGuestHostStack(0,Deep,arg).error==EINVAL,"zero rejected");
  Require(RunWithGuestHostStack(std::numeric_limits<ptrdiff_t>::max(),Deep,arg).error==EINVAL,"extreme rejected");
  auto result=RunWithGuestHostStack(256u<<20,Deep,arg);
  Require(result.error==0 && result.value==arg && s->ran,"normal return value");
  Require(!Mapped(s->page),"normal stack unmapped after returning");
  try { RunWithGuestHostStack(256u<<20,Throw,arg); Require(false,"throw propagated"); }
  catch(const std::runtime_error&) { s->thrown=true; }
  Require(s->cleaned && s->thrown,"C++ frame unwound across production assembly");
  Require(!Mapped(s->page),"exception stack unmapped after unwinding");
  // A subsequent call also proves the thread-local trampoline frame was restored.
  Require(RunWithGuestHostStack(256u<<20,Deep,arg).error==0,"TLS frame restored after exception");
  return nullptr;
}
int main() {
  State state;
  pthread_t worker;
  int rc=pthread_create(&worker,nullptr,Worker,&state);
  Require(rc==0,"default-stack pthread creates");
  Require(pthread_join(worker,nullptr)==0,"worker joined");
  Require(state.ran && state.cleaned && state.thrown,"all cases completed");
  std::printf("PASS pthread bootstrap=%zu guest stack=268435456; 2MiB frames, return/unwind/unmap/TLS, invalid counts\n",state.bootstrap);
}
