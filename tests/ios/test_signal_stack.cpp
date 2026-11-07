#include "runtime/signal_stack.h"
#include "runtime/host_thread_stack.h"
#include <pthread.h>
#include <mach/mach.h>
#include <mach/mach_vm.h>
#include <cstdlib>
#include <cstdio>
#include <stdexcept>
extern "C" void rf_ios_run_on_stack(void*, size_t, void (*)());
namespace recomp::platform {
void RunOnStack(void* p, size_t n, void (*fn)()) { rf_ios_run_on_stack(p,n,fn); }
}
using recomp::ScopedSignalStack;
void Require(bool ok,const char* what) { if(!ok) {std::fprintf(stderr,"FAIL %s\n",what);std::abort();} }
bool Mapped(void* p) {
 mach_vm_address_t a=reinterpret_cast<uintptr_t>(p); mach_vm_size_t size=0;
 vm_region_basic_info_data_64_t info{}; mach_msg_type_number_t count=VM_REGION_BASIC_INFO_COUNT_64;
 mach_port_t object=MACH_PORT_NULL;
 auto rc=mach_vm_region(mach_task_self(),&a,&size,VM_REGION_BASIC_INFO_64,reinterpret_cast<vm_region_info_t>(&info),&count,&object);
 if(MACH_PORT_VALID(object))mach_port_deallocate(mach_task_self(),object);
 return rc==KERN_SUCCESS && a<=reinterpret_cast<uintptr_t>(p) && reinterpret_cast<uintptr_t>(p)-a<size;
}
volatile sig_atomic_t depth=0;
int allocations=0, releases=0, installs=0;
int fail_query=0,fail_install=0,fail_release=0; bool fail_allocate=false;
auto sys=ScopedSignalStack::SystemOperations();
void* Allocate(size_t n) {++allocations;if(fail_allocate){errno=ENOMEM;return MAP_FAILED;}return sys.allocate(n);}
int Release(void* p,size_t n){++releases;if(fail_release-- >0){errno=EIO;return -1;}return sys.release(p,n);}
int Alternate(const stack_t* p,stack_t* old) {
 if(!p && fail_query-- >0){errno=EIO;return -1;}
 if(p){++installs;if(fail_install-- >0){errno=EPERM;return -1;}}
 return sys.alternate(p,old);
}
int Depth(){return depth;}
ScopedSignalStack::Operations ops{Allocate,Release,Alternate};
stack_t Query(){stack_t s{};Require(!sigaltstack(nullptr,&s),"query");return s;}
bool Same(stack_t a,stack_t b){return (a.ss_flags&SS_DISABLE)==(b.ss_flags&SS_DISABLE) && ((a.ss_flags&SS_DISABLE)||(a.ss_sp==b.ss_sp && a.ss_size==b.ss_size));}
ScopedSignalStack* active=nullptr;
volatile sig_atomic_t entered=0,nested=0;
void Handler(int) {
 entered=entered+1; depth=depth+1;
 volatile char local;
 stack_t s{}; sigaltstack(nullptr,&s);
 if(!(s.ss_flags&SS_ONSTACK) || reinterpret_cast<uintptr_t>(&local)-reinterpret_cast<uintptr_t>(s.ss_sp)>=s.ss_size) _Exit(10);
 const int alloc_before=allocations;
 {ScopedSignalStack forbidden(Depth,ops);if(forbidden.Install()!=EBUSY || allocations!=alloc_before) _Exit(12);}
 const int before=releases;
 if(active->Close()!=EBUSY || releases!=before) _Exit(11);
 if(entered==1)raise(SIGUSR1); else nested=1;
 depth=depth-1;
}
void Cases() {
 auto before=Query(); void* address=nullptr;
 {
  ScopedSignalStack scope(Depth,ops);Require(!scope.Install(),"install");auto first=Query();address=first.ss_sp;
  int n=allocations;Require(!scope.Install()&&allocations==n&&Query().ss_sp==first.ss_sp,"repeat install idempotent");
  depth=1;n=releases;Require(scope.Close()==EBUSY&&releases==n,"fault depth prevents release");depth=0;
  struct sigaction action{},old{};action.sa_handler=Handler;action.sa_flags=SA_ONSTACK|SA_NODEFER;sigemptyset(&action.sa_mask);
  Require(!sigaction(SIGUSR1,&action,&old),"handler install");active=&scope;raise(SIGUSR1);active=nullptr;
  Require(!sigaction(SIGUSR1,&old,nullptr),"handler restore");Require(entered==2&&nested&&depth==0,"nested handlers returned");
  Require(!scope.Close()&&!scope.Close(),"close idempotent");
 }
 Require(Same(Query(),before)&&!Mapped(address),"old state restored and owned map released");
 auto external=sys.allocate(65536);Require(external!=MAP_FAILED,"external map");
 stack_t prior{};prior.ss_sp=external;prior.ss_size=65536;Require(!sigaltstack(&prior,nullptr),"external install");
 {ScopedSignalStack scope;Require(!scope.Install(),"replace external");address=Query().ss_sp;}
 Require(Query().ss_sp==external&&Mapped(external)&&!Mapped(address),"external stack restored never freed");
 before.ss_flags=before.ss_flags&SS_DISABLE?SS_DISABLE:0;if(before.ss_flags&SS_DISABLE)before.ss_size=ScopedSignalStack::kSize;Require(!sigaltstack(&before,nullptr),"restore initial");Require(!sys.release(external,65536),"external release");
 {
  ScopedSignalStack scope(Depth,ops);fail_query=1;int n=allocations;Require(scope.Install()==EIO&&allocations==n,"query failure before allocate");
  fail_allocate=true;Require(scope.Install()==ENOMEM,"allocation failure");fail_allocate=false;
  fail_install=1;n=releases;Require(scope.Install()==EPERM&&releases==n+1&&Same(Query(),before),"install failure releases new map only");
  fail_install=1;fail_release=1;n=releases;Require(scope.Install()==EPERM&&releases==n+1&&Same(Query(),before),"failed install and release retains map");
  Require(!scope.Close(),"failed install mapping release retry");
  Require(!scope.Install(),"retry installation");address=Query().ss_sp;
  fail_query=1;n=releases;Require(scope.Close()==EIO&&releases==n&&Mapped(address),"query failure retains mapping");
  fail_install=1;Require(scope.Close()==EPERM&&releases==n&&Query().ss_sp==address,"restore failure never unmaps");
  fail_release=1;Require(scope.Close()==EIO&&Same(Query(),before)&&Mapped(address),"release failure after restore retained for retry");
  Require(!scope.Close()&&!Mapped(address),"release retry");
 }
}
void* Throw(void*) {throw std::runtime_error("expected");}
void* Worker(void*) {
 auto before=Query();void* address=nullptr;
 try {ScopedSignalStack scope;Require(!scope.Install(),"worker install");address=Query().ss_sp;
  recomp::RunWithGuestHostStack(256u<<20,Throw,nullptr);Require(false,"must throw");
 }catch(const std::runtime_error&){}
 Require(Same(Query(),before)&&!Mapped(address),"bootstrap unwind restored released signal stack");
 {ScopedSignalStack scope;Require(!scope.Install(),"normal worker install");address=Query().ss_sp;}
 Require(Same(Query(),before)&&!Mapped(address),"normal worker cleanup before thread exit");return nullptr;
}
int main(){Cases();for(int i=0;i<3;i++){pthread_t thread;Require(!pthread_create(&thread,nullptr,Worker,nullptr),"worker creates");Require(!pthread_join(thread,nullptr),"worker joined");}std::puts("PASS scoped signal stack: repeated install, old restoration, nested active protection, normal/unwind/thread cleanup, syscall failures");}
