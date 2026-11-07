#pragma once
#include <cstddef>
#include <cstdint>

namespace rfios {
// Raw host VM probe, deliberately separate from the runtime's 4 KiB guest
// protection bookkeeping. Never requests executable or JIT memory.
class GuestReservation {
 public:
  GuestReservation() = default;
  ~GuestReservation();
  GuestReservation(const GuestReservation&) = delete;
  GuestReservation& operator=(const GuestReservation&) = delete;
  bool reserve();
  bool commit(uint64_t offset, uint64_t length);
  bool protect_readonly(uint64_t offset, uint64_t length);
  bool decommit(uint64_t offset, uint64_t length);
  bool release();
  uint8_t* at(uint32_t address) const { return base_ ? base_ + address : nullptr; }
  uint64_t size() const { return base_ ? kSize : 0; }
  size_t page_size() const { return page_; }
 private:
  bool valid(uint64_t offset, uint64_t length) const;
  static constexpr uint64_t kSize = uint64_t{1} << 32;
  uint8_t* base_ = nullptr;
  size_t page_ = 0;
};
}
