#include "runtime/faultable_atomic.h"
#include <cassert>
#include <cstdint>
#include <thread>
#include <barrier>
using namespace recomp::lift;
template<class T> void Check() {
  alignas(8) T value = 7;
  assert(AtomicLoad(&value) == 7);
  assert(AtomicExchange(&value, T(9)) == 7 && value == 9);
  T expected = 8;
  assert(!AtomicCompareExchange(&value, expected, T(10)) && expected == 9 && value == 9);
  assert(AtomicCompareExchange(&value, expected, T(10)) && expected == 9 && value == 10);
  value = T(-1);
  assert(AtomicExchange(&value, T(0)) == T(-1));
  // Two bounded workers, each performing a strong-CAS increment.
  auto work = [&] {
    for (int i = 0; i < 1000; ++i) {
      T old = AtomicLoad(&value);
      while (!AtomicCompareExchange(&value, old, T(old + 1))) {}
    }
  };
  std::thread first(work), second(work);
  first.join(); second.join();
  assert(value == 2000);
}
void CheckSequentialConsistency() {
  alignas(8) uint32_t x = 0, y = 0, r0 = 0, r1 = 0;
  std::barrier sync(3);
  auto first = [&] {
    for (int i = 0; i < 1000; ++i) {
      sync.arrive_and_wait();
      AtomicExchange(&x, 1u); r0 = AtomicLoad(&y);
      sync.arrive_and_wait();
    }
  };
  auto second = [&] {
    for (int i = 0; i < 1000; ++i) {
      sync.arrive_and_wait();
      AtomicExchange(&y, 1u); r1 = AtomicLoad(&x);
      sync.arrive_and_wait();
    }
  };
  std::thread a(first), b(second);
  for (int i = 0; i < 1000; ++i) {
    x = y = 0;
    sync.arrive_and_wait(); sync.arrive_and_wait();
    assert(r0 || r1);  // seq_cst forbids both loads observing zero.
  }
  a.join(); b.join();
}
int main() { Check<uint32_t>(); Check<uint64_t>(); CheckSequentialConsistency(); }
