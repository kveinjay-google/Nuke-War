#include "runtime/runtime.h"
#include "runtime/hle/hle.h"
#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <thread>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <unistd.h>

static int mode, operation, layout, seen;
static bool intact = true;
static uint32_t cs, bad_page;
static std::array<uint8_t, 32> before;
static uint32_t Mode(recomp::Ctx&) { return mode; }
static uint32_t Operation(recomp::Ctx&) { return operation; }
static uint32_t Address(recomp::Ctx&) { return cs; }
static uint32_t BadPage(recomp::Ctx&) { return bad_page; }
static bool readable(uint32_t p) {
  auto& mem = recomp::g_proc->mem;
  return mem.IsCommitted(p) && (uint8_t(mem.QueryProt(p)) & uint8_t(recomp::Prot::R));
}
static bool unchanged_visible() {
  for (unsigned i = 0; i < before.size(); ++i) {
    uint32_t p = cs - 4 + i;
    if (readable(p) && *recomp::GPtr(p) != before[i]) return false;
  }
  return true;
}
static uint32_t Snapshot(recomp::Ctx&) {
  // Init accepts an uninitialized structure; meaningful nonzero input detects
  // incomplete zeroing. Other operations start with a valid initialized CS.
  if (operation < 2) std::memset(recomp::GPtr(cs), 0xA5, 24);
  recomp::Wr32(cs - 4, 0xA1B2C3D4);
  recomp::Wr32(cs + 24, 0x5A6B7C8D);
  std::memcpy(before.data(), recomp::GPtr(cs - 4), before.size());
  return 0;
}
static uint32_t Inspect(recomp::Ctx&) {
  ++seen;
  intact = intact && unchanged_visible();
  std::fprintf(stderr, "CS_HANDLER_ENTERED seen=%d intact=%d depth=%d\n",
               seen, intact, recomp::hle::t_hle_depth);
  return 0;
}
static uint32_t RestoreFixturePage(recomp::Ctx&) {
  // Test-only repair restores the fixture's pre-decommit bytes; it does not
  // implement any imported CS API. Accessible bytes were checked by Inspect.
  for (unsigned i = 0; i < before.size(); ++i) {
    uint32_t p = cs - 4 + i;
    if ((p & ~0xFFFu) == bad_page) *recomp::GPtr(p) = before[i];
  }
  if (mode & 2048) {
    // Adversarial guest-handler VM change: repaired later page, revoke earlier.
    recomp::g_proc->mem.Protect(cs & ~0xFFFu, 0x1000, recomp::Prot::R);
    std::fprintf(stderr, "CS_REVOKED_EARLIER_PAGE\n");
  }
  return 0;
}
static uint32_t Finish(recomp::Ctx& c) {
  const bool unwind = mode & 1;
  unsigned expected_faults = (mode & 256) ? 0 : 1 + bool(mode & 32);
  bool ok = intact && recomp::Rd32(0x402F0C) == 0 &&
    recomp::Rd32(0x402F08) == expected_faults && seen == int(expected_faults) &&
    recomp::hle::Arg(c, 0) == unsigned(unwind) && recomp::hle::t_hle_depth == 1;
  if (unwind) {
    ok = ok && unchanged_visible() && recomp::Rd32(0x402F20) == 0xDEADBEEF;
  } else {
    uint32_t expected_lock = 0xFFFFFFFF, expected_recursion = 0, expected_owner = 0;
    if (operation == 2 || operation == 3 || operation == 7) {
      expected_lock = 0; expected_recursion = 1; expected_owner = recomp::CurrentThread()->tid;
    } else if (operation == 5 || operation == 6) {
      expected_lock = 1; expected_recursion = 2; expected_owner = recomp::CurrentThread()->tid;
    }
    const uint32_t result = (operation == 1 || operation == 3 || operation == 6) ? 1 : 0;
    ok = ok && recomp::Rd32(cs) == 0 && recomp::Rd32(cs + 4) == expected_lock &&
      recomp::Rd32(cs + 8) == expected_recursion && recomp::Rd32(cs + 12) == expected_owner &&
      recomp::Rd32(cs + 16) == 0 && recomp::Rd32(cs + 20) == (operation == 1 ? 0x1234u : 0u) &&
      recomp::Rd32(0x402F20) == result && recomp::Rd32(cs - 4) == 0xA1B2C3D4 &&
      recomp::Rd32(cs + 24) == 0x5A6B7C8D;
    if (mode & 32) ok = ok && recomp::Rd32(0x21000000) == 1;
  }
  std::fprintf(stderr, "HLE_CS %s mode=%d op=%d layout=%d faults=%u seen=%d intact=%d depth=%d\n",
               ok ? "PASS" : "FAIL", mode, operation, layout,
               recomp::Rd32(0x402F08), seen, intact, recomp::hle::t_hle_depth);
  if (!ok) std::abort();
  return 0;
}
static std::atomic<unsigned> ready{0};
static unsigned stages = 0;
static uint32_t WorkerReady(recomp::Ctx&) { ready.fetch_add(1); return 0; }
static uint32_t AwaitWorkers(recomp::Ctx&) {
  const auto end = std::chrono::steady_clock::now() + std::chrono::seconds(5);
  while (ready.load() != 3 && std::chrono::steady_clock::now() < end)
    std::this_thread::yield();
  if (ready.load() != 3) std::abort();
  return 0;
}
static uint32_t ThreadCheck(recomp::Ctx& c) {
  const unsigned stage = recomp::hle::Arg(c, 0);
  bool ok = stage == ++stages && recomp::Rd32(cs - 4) == 0xA1B2C3D4 &&
    recomp::Rd32(cs + 24) == 0x5A6B7C8D && recomp::Rd32(cs) == 0 &&
    recomp::Rd32(cs + 16) == 0;
  if (stage <= 2) {
    ok = ok && recomp::Rd32(cs + 4) == 1 && recomp::Rd32(cs + 8) == 2 &&
      recomp::Rd32(cs + 12) == recomp::CurrentThread()->tid;
    if (stage == 2) ok = ok && recomp::Rd32(0x402F60) == 0 && recomp::Rd32(0x402F64) == 0;
  } else {
    ok = ok && recomp::Rd32(cs + 4) == 0xFFFFFFFF && recomp::Rd32(cs + 8) == 0 &&
      recomp::Rd32(cs + 12) == 0 && recomp::Rd32(0x402F70) == 3000 &&
      recomp::Rd32(0x402F6C) == 0 && ready.load() == 3;
    for (unsigned i = 0; i < 3; ++i) ok = ok && recomp::Rd32(0x402F90 + i * 4) == 0;
    if (stage == 4) ok = ok && recomp::Rd32(0x402F68) == 1;
  }
  ok = ok && recomp::Rd32(cs + 20) == (stage == 4 ? 0u : 0x1234u);
  std::fprintf(stderr, "PACKED_CS_THREAD_%s stage=%u counter=%u lock=%08X rc=%u\n",
    ok ? "PASS" : "FAIL", stage, recomp::Rd32(0x402F70), recomp::Rd32(cs + 4), recomp::Rd32(cs + 8));
  if (!ok) std::abort();
  if (stage == 4) std::fprintf(stderr, "HLE_CS PASS contention, recursion, TryEnter, nonowner, delete/reinit\n");
  return 0;
}
static recomp::hle::Registrar a("cstest.dll", "Mode", 0, Mode),
 b("cstest.dll", "Operation", 0, Operation), c("cstest.dll", "Address", 0, Address),
 d("cstest.dll", "BadPage", 0, BadPage), e("cstest.dll", "Snapshot", 0, Snapshot),
 f("cstest.dll", "Inspect", 0, Inspect), g("cstest.dll", "RestoreFixturePage", 0, RestoreFixturePage),
 h("cstest.dll", "Finish", 1, Finish),
 i("cstest.dll", "WorkerReady", 0, WorkerReady), j("cstest.dll", "AwaitWorkers", 0, AwaitWorkers),
 k("cstest.dll", "ThreadCheck", 1, ThreadCheck);
int main(int argc, char** argv) {
  if (argc != 5) return 2;
  mode = std::atoi(argv[2]); operation = std::atoi(argv[3]); layout = std::atoi(argv[4]);
  if (mode < 0 || operation < 0 || operation > 8 || layout < 0 || layout > 9) return 2;
  uint32_t boundary = (layout == 2 || layout == 4) ? uint32_t(sysconf(_SC_PAGESIZE)) : 0x1000;
  cs = 0x20000000 + (layout ? boundary - 8 : 0x100);
  // Packed game object: field +0x2C2, observed CS address ends in 0x352.
  if (layout >= 5 && layout <= 7) cs = 0x20000350 + (layout - 4);
  if (layout == 8) cs = 0x20000FFA;
  if (layout == 9) cs = 0x20000000 + uint32_t(sysconf(_SC_PAGESIZE)) - 6;
  // Layouts 3/4 protect the first page of the same crossing used by 1/2.
  bad_page = (layout == 1 || layout == 2) ? 0x20000000 + boundary :
             (layout >= 8 ? (cs & ~0xFFFu) + 0x1000 : (cs & ~0xFFFu));
  std::fprintf(stderr, "HLE_CS_START mode=%d op=%d layout=%d cs=%08X bad_page=%08X\n",
               mode, operation, layout, cs, bad_page);
  recomp::GameConfig cfg; cfg.id = "hlecsfixture"; cfg.guest_dir = "C:\\T"; cfg.exe_name = "t.exe";
  std::string path = argv[1];
  return recomp::RunProcess(cfg, path, path.substr(0, path.find_last_of('/')), " ");
}
