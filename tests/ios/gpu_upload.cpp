#include <SDL3/SDL_gpu.h>
#include "runtime/gfx/device.h"
#include "runtime/gfx/bc_decode.h"

#include <array>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <mutex>
#include <unordered_map>
#include <vector>

namespace recomp::gfx {
namespace {

void Check(bool ok, const char* message) {
  if (!ok) {
    std::fprintf(stderr, "FAIL %s\n", message);
    std::exit(1);
  }
}

size_t copies = 0, copy_bytes = 0;
void CountedCopy(void* destination, const void* source, size_t bytes) {
  ++copies;
  copy_bytes += bytes;
  std::memcpy(destination, source, bytes);
}

[[noreturn]] void WarnF(const char*, ...) { std::abort(); }

class UploadQueue {
 public:
#include "upload_under_test.inc"
  std::recursive_mutex mu_;
  std::unordered_map<TextureId, Tex> textures_;
  std::vector<uint8_t> upload_bytes_;
  std::vector<Upload> uploads_;
  SDL_GPUTexture* pending_draw_ = nullptr;
  unsigned flushes_ = 0;

  bool Pending(SDL_GPUTexture* texture) const { return pending_draw_ == texture; }
  void Flush() {
    Check(uploads_.empty() && upload_bytes_.empty(), "flush old draw before staging new contents");
    pending_draw_ = nullptr;
    ++flushes_;
  }
  void Reset() {
    uploads_.clear();
    upload_bytes_.clear();
    copies = copy_bytes = 0;
  }
};

int Run(bool observe) {
  UploadQueue queue;
  auto* texture = reinterpret_cast<SDL_GPUTexture*>(1);
  queue.textures_[1] = {texture, 16, 16, 2, Format::A8R8G8B8, false, true};
  queue.pending_draw_ = texture;
  // Little-endian BGRA, with opaque, zero and partial alpha.
  const std::vector<uint8_t> bgra{1, 2, 3, 255, 4, 5, 6, 0, 7, 8, 9, 127,
                                  10, 11, 12, 0, 13, 14, 15, 32, 16, 17, 18, 255};
  queue.Update(1, 5, 1, {2, 3, 5, 5}, bgra.data(), 12);
  Check(queue.flushes_ == 1, "pending draw flushed");
  Check(queue.upload_bytes_ == bgra, "tight BGRA preserves alpha and channels");
  Check(queue.uploads_.size() == 1, "one upload for subrect");
  const auto& region = queue.uploads_.front();
  Check(region.tex == texture && region.layer == 5 && region.level == 1 &&
        region.x == 2 && region.y == 3 && region.w == 3 && region.h == 2 &&
        region.offset == 0 && region.pixels_per_row == 3 && region.rows == 2 && !region.cycle,
        "cube face, mip and destination subrect preserved");
  std::printf("OBSERVED tight BGRA: %zu copy calls, %zu bytes\n", copies, copy_bytes);
  if (!observe) Check(copies == 1 && copy_bytes == 24, "tight BGRA stages in one copy");

  queue.Reset();
  auto padded = bgra;
  padded.insert(padded.begin() + 12, {0xd1, 0xd2, 0xd3, 0xd4});
  queue.Update(1, 0, 0, {0, 0, 3, 2}, padded.data(), 16);
  Check(queue.upload_bytes_ == bgra, "BGRA source padding excluded");
  std::printf("OBSERVED padded BGRA: %zu copy calls, %zu bytes\n", copies, copy_bytes);
  if (!observe) Check(copies == 2 && copy_bytes == 24, "padded BGRA copies each row once");

  queue.Reset();
  queue.textures_[1].fmt = Format::X8R8G8B8;
  queue.Update(1, 0, 0, {0, 0, 3, 2}, padded.data(), 16);
  auto opaque = bgra;
  for (size_t alpha = 3; alpha < opaque.size(); alpha += 4) opaque[alpha] = 255;
  Check(queue.upload_bytes_ == opaque, "XRGB remains opaque");

  queue.Reset();
  queue.textures_[1].fmt = Format::R16F;
  queue.Update(1, 0, 0, {0, 0, 3, 2}, bgra.data(), 6);
  Check(queue.upload_bytes_ == std::vector<uint8_t>(bgra.begin(), bgra.begin() + 12),
        "float pitch and bytes preserved");
  if (!observe) Check(copies == 1 && copy_bytes == 12, "tight float uses a single copy");

  queue.Reset();
  queue.textures_[1].fmt = Format::DXT1;
  const std::array<uint8_t, 16> blocks{0, 0xf8, 0, 0, 0, 0, 0, 0,
                                       0xe0, 7, 0, 0, 0, 0, 0, 0};
  queue.Update(1, 3, 0, {4, 0, 8, 5}, blocks.data(), 8);
  Check(queue.upload_bytes_ == std::vector<uint8_t>(blocks.begin(), blocks.end()),
        "compressed block bytes preserved");
  Check(queue.uploads_.size() == 1 && queue.uploads_[0].h == 5 &&
        queue.uploads_[0].rows == 8 && queue.uploads_[0].pixels_per_row == 4 &&
        queue.uploads_[0].layer == 3 && queue.uploads_[0].x == 4,
        "compressed rows rounded up independently of destination");

  queue.Reset();
  queue.textures_[1].decode_bc = true;
  queue.Update(1, 3, 0, {4, 0, 8, 5}, blocks.data(), 8);
  std::vector<uint8_t> decoded;
  for (int pixel = 0; pixel < 20; ++pixel) {
    if (pixel < 16) decoded.insert(decoded.end(), {0, 0, 255, 255});
    else decoded.insert(decoded.end(), {0, 255, 0, 255});
  }
  Check(queue.upload_bytes_ == decoded && queue.uploads_.size() == 1 &&
        queue.uploads_[0].rows == 5 && queue.uploads_[0].layer == 3,
        "unsupported BC fallback still decodes to BGRA");
  std::puts("PASS production texture staging");
  return 0;
}

}  // namespace
}  // namespace recomp::gfx

int main(int argc, char** argv) {
  return recomp::gfx::Run(argc == 2 && std::strcmp(argv[1], "--observe-only") == 0);
}
