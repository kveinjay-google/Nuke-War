#include "FaultProbe.h"
#include "runtime/platform.h"
#include <csignal>

#include <cstdint>
#include <sys/mman.h>
#include <unistd.h>

namespace {
// Probe runs synchronously on one thread before SDL starts. Never report or
// allocate from the signal handler. A second unexpected fault exits the probe.
volatile sig_atomic_t seen, known, writing, pc, matched, alternate;
uintptr_t expected, altBegin, altEnd;
struct ProbeFault {};
[[noreturn]] void ThrowFault() { throw ProbeFault{}; }
void Handler(int, siginfo_t* info, void* context) {
  if (seen) _exit(91);
  seen = 1;
  volatile int marker = 0;
  alternate = uintptr_t(&marker) >= altBegin && uintptr_t(&marker) < altEnd;
  auto f = recomp::platform::ReadFaultContext(context);
  known = f.write_known; writing = f.write; pc = f.pc != 0;
  matched = uintptr_t(info->si_addr) == expected;
  if (!recomp::platform::RedirectToCall(context, ThrowFault)) _exit(92);
}
__attribute__((noinline)) void FaultingWrite(volatile uint32_t* address) {
  *address = 0x12345678;
}
}
RFFaultProbeResult rf_probe_fault_redirect() {
  RFFaultProbeResult result;
  const size_t page = static_cast<size_t>(sysconf(_SC_PAGESIZE));
  constexpr size_t altSize = 64u << 10;
  void* guard = mmap(nullptr, page, PROT_NONE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
  void* alt = mmap(nullptr, altSize, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
  if (guard == MAP_FAILED || alt == MAP_FAILED) {
    if (guard != MAP_FAILED) munmap(guard, page);
    if (alt != MAP_FAILED) munmap(alt, altSize);
    return result;
  }
  stack_t oldStack{}, newStack{};
  newStack.ss_sp = alt; newStack.ss_size = altSize;
  if (sigaltstack(&newStack, &oldStack)) {
    munmap(guard, page); munmap(alt, altSize); return result;
  }
  struct sigaction action{}, oldBus{}, oldSegv{};
  action.sa_sigaction = Handler; action.sa_flags = SA_SIGINFO | SA_ONSTACK;
  sigemptyset(&action.sa_mask);
  const bool bus = sigaction(SIGBUS, &action, &oldBus) == 0;
  const bool segv = bus && sigaction(SIGSEGV, &action, &oldSegv) == 0;
  if (segv) {
    expected = uintptr_t(guard); altBegin = uintptr_t(alt); altEnd = altBegin + altSize;
    seen = 0; known = 0; writing = 0; pc = 0; matched = 0; alternate = 0;
    result.installed = true;
    try { FaultingWrite(static_cast<volatile uint32_t*>(guard)); }
    catch (const ProbeFault&) { result.caught = true; }
    result.writeKnown = known; result.wasWrite = writing;
    result.pcPresent = pc; result.addressMatched = matched; result.handlerOnAltStack = alternate;
  }
  bool restored = true;
  if (segv) restored = sigaction(SIGSEGV, &oldSegv, nullptr) == 0;
  if (bus) restored = (sigaction(SIGBUS, &oldBus, nullptr) == 0) && restored;
  // Darwin validates ss_size even when disabling an unused alternate stack.
  if ((oldStack.ss_flags & SS_DISABLE) && oldStack.ss_size < MINSIGSTKSZ)
    oldStack.ss_size = MINSIGSTKSZ;
  int sr = sigaltstack(&oldStack, nullptr);
  restored = (sr == 0) && restored;
  // Retain the alternate mapping if the kernel still refers to it.
  if (restored) munmap(alt, altSize);
  result.restored = restored;
  munmap(guard, page);
  return result;
}
