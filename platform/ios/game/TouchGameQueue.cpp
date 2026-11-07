#include "TouchTextBridge.h"
#include "GameCheatBridge.h"
#include "CameraFollow.h"
#include "TouchGameQueue.h"
#include "TouchQueueProvenance.h"
#include "runtime/runtime.h"
#include "runtime/lifted.h"
#include "runtime/hle/native_touch_dispatch.h"
#include <mutex>
#include <cstdio>
#include <cstdlib>
#include <atomic>

// Pinned TFT 1.26a ring observers. The fixed lifter retains each original body.
// Tokens identify a native input's lifetime only; they do not authorize orders.
// Every guest access/callback is outside the native bookkeeping mutex.
namespace {
using Payload = refrozen::touch::TouchQueueProvenance::Payload;
constexpr uint32_t Head = 0x6FAD1488, Tail = 0x6FAD148C, Slots = 0x6FAD1490;
struct State {
  std::mutex mutex;
  refrozen::touch::TouchQueueProvenance queue;
  uint64_t epoch = 1, serial = 0, active = 0;
  uint32_t owner = 0, head = 0, tail = 0;
  const void* base = nullptr;
} state;
struct Pending {
  uint64_t token = 0, epoch = 0;
  uint32_t stack = 0, tid = 0;
  std::array<uint32_t, 5> pointers{};
  Payload payload{};
};
thread_local Pending pending;
struct PumpFrame {
  PumpFrame* previous;
  Pending candidate;
};
thread_local PumpFrame* frame = nullptr;
uint32_t read(uint32_t address) { return recomp::Rd32(address); }
Payload readPayload(const std::array<uint32_t, 5>& pointers) {
  Payload result{};
  for (unsigned i = 0; i < 5; ++i) result[i] = read(pointers[i]);
  return result;
}
void invalidate() {
  state.queue.reset();
  ++state.epoch;
  state.active = 0;
}
struct Operation {
  uint64_t ticket;
  uint32_t head, tail;
};
Operation begin() {
  const auto h = read(Head), t = read(Tail);
  const auto tid = recomp::CurrentThread()->tid;
  std::lock_guard lock(state.mutex);
  if (state.active || state.base != recomp::g_guest_base || state.owner != tid ||
      h != state.head || t != state.tail || h >= 16 || t >= 16) invalidate();
  state.base = recomp::g_guest_base;
  state.owner = tid;
  state.head = h;
  state.tail = t;
  state.active = ++state.serial;
  return {state.active, h, t};
}
void abortOperation() { std::lock_guard lock(state.mutex); invalidate(); }
bool valid(const Operation& op, uint32_t h, uint32_t t,
           uint32_t expectedHead, uint32_t expectedTail) {
  if (state.active != op.ticket || h != expectedHead || t != expectedTail ||
      op.head >= 16 || op.tail >= 16) {
    invalidate();
    state.head = h;
    state.tail = t;
    return false;
  }
  state.active = 0;
  state.head = h;
  state.tail = t;
  return true;
}
}

namespace refrozen::touch {
void ResetTouchGameQueue() {
  refrozen::ios::gameTextSession.reset();
  refrozen::ios::ResetGameCheats();
  refrozen::ios::ResetCameraFollow();
  std::lock_guard lock(state.mutex);
  invalidate();
  state.base = nullptr;
  state.owner = 0;
  pending = {};
}
}

namespace recomp::gen {
void f_6F6C6040_lifted(Ctx&);
void f_6F6C60B0_lifted(Ctx&);
void f_6F6C6720_lifted(Ctx&);
void f_6F631490_lifted(Ctx&);

void f_6F6C6040(Ctx& c) {
  const auto token = hle::CurrentNativeTouchToken();
  const auto op = begin();
  try {
    f_6F6C6040_lifted(c);
    const auto h = read(Head), t = read(Tail);
    Payload payload{};
    if (op.tail < 16)
      for (unsigned i = 0; i < 5; ++i) payload[i] = read(Slots + op.tail * 20 + i * 4);
    const auto next = (op.tail + 1) & 15;
    std::lock_guard lock(state.mutex);
    if (valid(op, h, t, next == op.head ? (op.head + 1) & 15 : op.head, next))
      state.queue.enqueue(op.head, op.tail, payload, payload[0] == 9 ? token : 0);
  } catch (...) { abortOperation(); throw; }
}

void f_6F6C60B0(Ctx& c) {
  const auto op = begin();
  try {
    const auto stack = c.esp;
    f_6F6C60B0_lifted(c);
    const auto h = read(Head), t = read(Tail);
    const bool removed = op.head != op.tail && c.eax != 0;
    Payload payload{};
    std::array<uint32_t, 5> pointers{};
    if (removed && op.head < 16) {
      for (unsigned i = 0; i < 5; ++i) payload[i] = read(Slots + op.head * 20 + i * 4);
      if (frame) {
        for (unsigned i = 0; i < 5; ++i) pointers[i] = read(stack + 4 + i * 4);
        if (frame->candidate.pointers == pointers) payload = readPayload(pointers);
      }
    }
    std::lock_guard lock(state.mutex);
    if (valid(op, h, t, removed ? (op.head + 1) & 15 : op.head, op.tail) && removed) {
      const auto token = state.queue.dequeue(op.head, op.tail, payload);
      if (frame && frame->candidate.pointers == pointers) {
        frame->candidate.token = token;
        frame->candidate.payload = payload;
        frame->candidate.epoch = state.epoch;
      }
    }
  } catch (...) { abortOperation(); throw; }
}

void f_6F6C6720(Ctx& c) {
  if(auto pump=refrozen::ios::gameTextPump.load())pump(c);
  pending = {};
  PumpFrame current{frame, {}};
  current.candidate.stack = c.esp + 12;
  current.candidate.tid = CurrentThread()->tid;
  current.candidate.pointers = {c.ecx, c.edx, read(c.esp + 4), read(c.esp + 8), read(c.esp + 12)};
  const auto returnVA = read(c.esp);
  // Cheats are dispatched only from the two original main UI input polls,
  // never from nested/unrelated consumers of this shared input-ring function.
  if(returnVA==0x6F63163B||returnVA==0x6F63166F){
    if(auto pump=refrozen::ios::gameCheatPump.load())pump(c);
    if(auto pump=refrozen::ios::cameraFollowPump.load())pump(c);
  }
  frame = &current;
  struct Restore { PumpFrame* previous; ~Restore() { frame = previous; } } restore{current.previous};
  try {
    f_6F6C6720_lifted(c);
    pending = {}; // Nested pumps cannot publish outside their caller lifetime.
    if (c.eax && (returnVA == 0x6F63163B || returnVA == 0x6F63166F) &&
        current.candidate.token && readPayload(current.candidate.pointers) == current.candidate.payload)
      pending = current.candidate;
  } catch (...) { pending = {}; throw; }
}

void f_6F631490(Ctx& c) {
  const auto candidate = pending;
  pending = {}; // Consume before any reads or callbacks, including exceptional paths.
  uint64_t token = 0;
  if (candidate.token && candidate.tid == CurrentThread()->tid && candidate.stack == c.esp && c.edx == 9 &&
      candidate.payload[0] == c.edx && read(c.esp) == 0x6F631653) {
    bool contiguous = true;
    for (unsigned i = 1; i < 5; ++i)
      contiguous = contiguous && candidate.pointers[i] == c.eax + (i - 1) * 4;
    if (contiguous && readPayload(candidate.pointers) == candidate.payload) {
      std::lock_guard lock(state.mutex);
      if (candidate.epoch == state.epoch && state.base == recomp::g_guest_base)
        token = candidate.token;
    }
  }
  // Opt-in bounded host diagnostic. Never dereference additional guest memory.
  static const bool trace = [] {
    const char* value = std::getenv("REFROZEN_TRACE_TOUCH_QUEUE");
    return value && value[0] == '1' && value[1] == '\0';
  }();
  static std::atomic<unsigned> traces{0};
  if (trace && c.edx == 9 && traces.fetch_add(1, std::memory_order_relaxed) < 64)
    std::fprintf(stderr, "TOUCH_QUEUE candidate=%llu accepted=%llu kind=%u tid=%u stack=%08x\n",
                 static_cast<unsigned long long>(candidate.token),
                 static_cast<unsigned long long>(token), c.edx, candidate.tid, c.esp);
  hle::NativeTouchCallbackScope scope(token);
  f_6F631490_lifted(c);
}
}
