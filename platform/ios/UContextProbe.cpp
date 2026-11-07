#define _XOPEN_SOURCE 700
#define _DARWIN_C_SOURCE
#include <ucontext.h>
#include <cerrno>
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wdeprecated-declarations"
extern "C" int rf_probe_getcontext_errno() {
  ucontext_t context{};
  errno = 0;
  int result = getcontext(&context);
  return result == 0 ? 0 : errno;
}
#pragma clang diagnostic pop
