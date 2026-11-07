#pragma once

#include <array>
#include <cstdint>

namespace refrozen::touch {

// Candidate dispatch context, owned by one queue/thread. Each native dispatch
// (including unknown input) needs its own scope. Never copy the context or store
// a scope beyond its lexical callback. This is synchronous C++ RAII only. The
// full GuestResume/Resume path still needs integration verification; any native
// nonlocal jump that bypasses destructors needs a separate lifetime adapter.
class TouchDispatchProvenance {
 public:
  TouchDispatchProvenance() = default;
  TouchDispatchProvenance(const TouchDispatchProvenance&) = delete;
  TouchDispatchProvenance& operator=(const TouchDispatchProvenance&) = delete;
  uint64_t token() const { return token_; }

  class Scope {
   public:
    Scope(TouchDispatchProvenance& context, uint64_t token)
        : context_(context), previous_(context.token_) {
      context_.token_ = token;
    }
    ~Scope() { context_.token_ = previous_; }
    Scope(const Scope&) = delete;
    Scope& operator=(const Scope&) = delete;
    Scope(Scope&&) = delete;
    Scope& operator=(Scope&&) = delete;
   private:
    TouchDispatchProvenance& context_;
    uint64_t previous_;
  };
 private:
  uint64_t token_ = 0;
};

// Candidate native sidecar for the pinned game's 16-slot input ring. This
// does not write guest memory, mint tokens, or identify a touch by position.
// Not yet wired into the App: callers must observe EVERY enqueue/dequeue,
// own one instance per guest queue, and reset it with that queue's lifetime.
// Tokens must come from the specific native input being dispatched; zero
// means unknown/physical. Guest callbacks must run on the queue-owning thread.
class TouchQueueProvenance {
 public:
  using Payload = std::array<uint32_t, 5>;

  void reset() { slots_ = {}; }

  void enqueue(uint32_t head, uint32_t tail, const Payload& payload,
               uint64_t token) {
    if (!valid(head, tail)) {
      reset();
      return;
    }
    // Original 6F6C6040 discards the oldest record on collision, then
    // overwrites tail. Unknown and nonbutton events must clear metadata too.
    if (((tail + 1) & 15) == head) slots_[head] = {};
    slots_[tail] = {payload, token};
  }

  uint64_t dequeue(uint32_t head, uint32_t tail, const Payload& payload) {
    if (!valid(head, tail)) {
      reset();
      return 0;
    }
    if (head == tail) return 0;
    const Slot slot = slots_[head];
    slots_[head] = {};
    // 6F6C6130 stamps word4 between insertion and removal. The remaining
    // words must still agree; disagreement consumes metadata and fails closed.
    for (unsigned i = 0; i < 4; ++i)
      if (slot.payload[i] != payload[i]) return 0;
    return slot.token;
  }

 private:
  struct Slot {
    Payload payload{};
    uint64_t token = 0;
  };
  static bool valid(uint32_t head, uint32_t tail) {
    return head < 16 && tail < 16;
  }
  std::array<Slot, 16> slots_{};
};

}  // namespace refrozen::touch
