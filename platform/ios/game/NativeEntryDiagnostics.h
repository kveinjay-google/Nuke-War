#pragma once
#include <atomic>
#include <cstdio>
#include <cstdint>
#include <cstring>
#include <dlfcn.h>
#include <execinfo.h>
#include <mach-o/dyld.h>
#include <mach-o/loader.h>
#include <pthread.h>
#include <unistd.h>

namespace refrozen::ios {
// Called on the normal application entry stack, never from a signal handler.
// Each invocation is observable even when a UIKit scene re-enters SDL_main.
inline unsigned RecordNativeEntryDiagnostics(FILE* output, const char* previousPhase) {
  static std::atomic<unsigned> invocations{0};
  const unsigned invocation = invocations.fetch_add(1) + 1;
  std::fprintf(output, "diagnostics-entry: invocation=%u pid=%d main=%d previous-phase=%s\n",
               invocation, getpid(), pthread_main_np(), previousPhase);
  const mach_header* image = _dyld_get_image_header(0);
  if (image && image->magic == MH_MAGIC_64) {
    const auto* header = reinterpret_cast<const mach_header_64*>(image);
    const auto* command = reinterpret_cast<const load_command*>(header + 1);
    for (uint32_t index = 0; index < header->ncmds; ++index) {
      if (command->cmd == LC_UUID) {
        const auto* uuid = reinterpret_cast<const uuid_command*>(command);
        std::fprintf(output, "diagnostics-image: uuid=");
        for (unsigned char byte : uuid->uuid) std::fprintf(output, "%02x", byte);
        std::fprintf(output, " base=%p slide=0x%llx\n", static_cast<const void*>(image),
                     static_cast<unsigned long long>(_dyld_get_image_vmaddr_slide(0)));
        break;
      }
      command = reinterpret_cast<const load_command*>(
        reinterpret_cast<const unsigned char*>(command) + command->cmdsize);
    }
  }
  void* frames[32];
  const int count = backtrace(frames, 32);
  std::fprintf(output, "diagnostics-stack: frames=%d\n", count);
  for (int index = 0; index < count; ++index) {
    Dl_info info{};
    dladdr(frames[index], &info);
    const char* name = info.dli_fname ? std::strrchr(info.dli_fname, '/') : nullptr;
    name = name ? name + 1 : (info.dli_fname ? info.dli_fname : "unknown");
    const auto offset = reinterpret_cast<uintptr_t>(frames[index]) -
                        reinterpret_cast<uintptr_t>(info.dli_fbase);
    std::fprintf(output, "diagnostics-frame: index=%d pc=%p image=%s base=%p offset=0x%llx\n",
                 index, frames[index], name, info.dli_fbase, static_cast<unsigned long long>(offset));
  }
  std::fflush(output);
  return invocation;
}
}
