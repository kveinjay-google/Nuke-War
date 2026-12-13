#include <array>
#include <cassert>
#include <cstddef>
#include <cstdio>
#include <sys/mman.h>
#include <unistd.h>
extern "C" void rf_faultable_copy(void*, const void*, size_t);
int main() {
  std::array<unsigned char, 256> source{}, output{};
  for (size_t i = 0; i < source.size(); ++i) source[i] = (i * 37 + 11) & 255;
  for (size_t size = 0; size <= 128; ++size) {
    for (size_t offset = 0; offset < 16; ++offset) {
      for (size_t source_offset = 0; source_offset < 16; ++source_offset) {
        output.fill(0xcd);
        rf_faultable_copy(output.data() + offset, source.data() + source_offset, size);
        for (size_t i = 0; i < output.size(); ++i)
          assert(output[i] == ((i >= offset && i < offset + size) ? source[source_offset + i - offset] : 0xcd));
      }
    }
  }
  rf_faultable_copy(nullptr, nullptr, 0);
  const size_t page = size_t(sysconf(_SC_PAGESIZE));
  auto mapping = [page] {
    void* p = mmap(nullptr, 2 * page, PROT_READ | PROT_WRITE,
                   MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    assert(p != MAP_FAILED);
    assert(mprotect(static_cast<char*>(p) + page, page, PROT_NONE) == 0);
    return static_cast<unsigned char*>(p);
  };
  auto src = mapping(), dst = mapping();
  for (size_t i = 0; i < page; ++i) src[i] = (i * 19 + 7) & 255;
  for (size_t size = 1; size <= 64; ++size) {
    rf_faultable_copy(dst + page - size, src + page - size, size);
    for (size_t i = page - size; i < page; ++i) assert(dst[i] == src[i]);
  }
  assert(munmap(src, 2 * page) == 0 && munmap(dst, 2 * page) == 0);
  std::puts("PASS faultable copy: zero, widths, unaligned, guard boundaries");
}
