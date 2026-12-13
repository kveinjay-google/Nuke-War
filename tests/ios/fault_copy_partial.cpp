// Compare the existing byte-copy contract at actual protection faults.
// Children exit from the signal handler: no signal-to-C++ throw or longjmp.
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <csignal>
#include <sys/mman.h>
#include <sys/wait.h>
#include <unistd.h>
extern "C" void rf_faultable_copy(void*, const void*, size_t);
extern "C" void rf_faultable_copy_reference(void*, const void*, size_t);
struct Observation { volatile sig_atomic_t signal; uintptr_t address; };
static Observation* observation;
static void fault(int signal, siginfo_t* info, void*) {
  observation->signal = signal;
  observation->address = reinterpret_cast<uintptr_t>(info->si_addr);
  _exit(0);
}
using Copy = void (*)(void*, const void*, size_t);
struct Result { std::array<unsigned char, 16> bytes; uintptr_t faultOffset; int signal; };
static Result run(Copy copy, size_t width, size_t prefix, bool sourceFault) {
  const size_t page = size_t(sysconf(_SC_PAGESIZE));
  auto map = [page] {
    auto p = static_cast<unsigned char*>(mmap(nullptr, page * 2, PROT_READ | PROT_WRITE,
                                            MAP_SHARED | MAP_ANONYMOUS, -1, 0));
    assert(p != MAP_FAILED); return p;
  };
  auto src = map(), dst = map();
  auto meta = map(); observation = reinterpret_cast<Observation*>(meta);
  for (size_t i = 0; i < page * 2; ++i) { src[i] = (i * 37 + 11) & 255; dst[i] = 0xcd; }
  auto protectedBase = sourceFault ? src : dst;
  assert(mprotect(protectedBase + page, page, PROT_NONE) == 0);
  auto input = sourceFault ? src + page - prefix : src;
  auto output = sourceFault ? dst : dst + page - prefix;
  pid_t child = fork(); assert(child >= 0);
  if (child == 0) {
    alarm(2);
    struct sigaction action{}; action.sa_sigaction = fault; action.sa_flags = SA_SIGINFO;
    sigemptyset(&action.sa_mask);
    if (sigaction(SIGSEGV, &action, nullptr) || sigaction(SIGBUS, &action, nullptr)) _exit(2);
    copy(output, input, width);
    _exit(3); // This invocation must encounter the protected page.
  }
  int status = 0; assert(waitpid(child, &status, 0) == child);
  assert(WIFEXITED(status) && WEXITSTATUS(status) == 0 && observation->signal);
  Result result{}; result.signal = observation->signal;
  result.faultOffset = observation->address - reinterpret_cast<uintptr_t>(protectedBase);
  for (size_t i = 0; i < (sourceFault ? width : prefix); ++i) result.bytes[i] = output[i];
  assert(munmap(src, page * 2) == 0 && munmap(dst, page * 2) == 0 && munmap(meta, page * 2) == 0);
  return result;
}
int main() {
  for (size_t width : {2, 4, 8, 16}) for (size_t prefix = 1; prefix < width; ++prefix)
    for (bool sourceFault : {true, false}) {
      auto expected = run(rf_faultable_copy_reference, width, prefix, sourceFault);
      auto actual = run(rf_faultable_copy, width, prefix, sourceFault);
      if (expected.bytes != actual.bytes || expected.faultOffset != actual.faultOffset || expected.signal != actual.signal) {
        std::fprintf(stderr, "FAIL partial fault width=%zu prefix=%zu source=%d expected-first=%u actual-first=%u expected-fault=%zu actual-fault=%zu\n", width, prefix, sourceFault, expected.bytes[0], actual.bytes[0], expected.faultOffset, actual.faultOffset);
        return 1;
      }
    }
  std::puts("PASS partial faults: widths 2/4/8/16, source/destination, all split positions");
}
