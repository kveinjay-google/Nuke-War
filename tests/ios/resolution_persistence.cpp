// Real game Config + registry HLE + guest memory; no proprietary code or SDL.
// Only unrelated process/UI boundaries are supplied by this small host.
#define main unused_game_main
#include "main.cpp"
#undef main
#include "runtime/hle/advapi32.cpp"
#include <sys/mman.h>

namespace {
recomp::Process process;
std::string dataDirectory;
int desktopWidth, desktopHeight;
void check(bool ok, const char* message) {
  if (!ok) { std::fprintf(stderr, "FAIL %s\n", message); std::exit(1); }
}
}

namespace recomp {
Process* g_proc = &process;
const GameConfig& Game() { return process.game; }
std::string DataDir() { return dataDirectory; }
void MakeDirs(const std::string& path) { std::filesystem::create_directories(path); }
void DesktopSize(int* w, int* h) { *w = desktopWidth; *h = desktopHeight; }
std::string GStr(uint32_t va) { return reinterpret_cast<const char*>(GPtr(va)); }
std::u16string GWStr(uint32_t va) { return reinterpret_cast<const char16_t*>(GPtr(va)); }
void PutStr(uint32_t va, const std::string& s) { std::memcpy(GPtr(va), s.c_str(), s.size() + 1); }
void PutWStr(uint32_t va, const std::string& s) {
  for (size_t i = 0; i <= s.size(); ++i) Wr16(va + 2 * i, uint16_t(s.c_str()[i]));
}
int RunProcess(const GameConfig&, const std::string&, const std::string&, const std::string&) {
  std::abort(); // The game entry is not run by this focused test.
}
namespace hle {
Registrar::Registrar(const char*, const char*, int, Fn) {}
void SetLastError(uint32_t) { std::abort(); }
}
}
namespace refrozen::touch { void ResetTouchGameQueue() {} void RegisterTouchCancel() {} }
namespace refrozen::ios::popup { void install() {} void setEnabled(bool) {} }
namespace refrozen::ios::hud { void install() {} }

namespace {
using namespace recomp;
uint32_t call(hle::Fn function, std::initializer_list<uint32_t> args) {
  Ctx context{}; context.esp = 0x10000;
  unsigned i = 0;
  for (uint32_t arg : args) Wr32(context.esp + 4 + 4 * i++, arg);
  return function(context);
}
uint32_t openVideo() {
  PutStr(0x11000, "Software\\Blizzard Entertainment\\Warcraft III\\Video");
  check(call(hle::hle_RegCreateKeyExA, {0x80000001, 0x11000, 0, 0, 0, 0, 0, 0x12000, 0}) == 0,
        "open video registry");
  return Rd32(0x12000);
}
void expectDword(uint32_t key, const char* name, uint32_t value, const char* message) {
  PutStr(0x11000, name); Wr32(0x12000, 4);
  uint32_t result = call(hle::hle_RegQueryValueExA, {key, 0x11000, 0, 0x12010, 0x12020, 0x12000});
  if (result || Rd32(0x12010) != 4 || Rd32(0x12000) != 4 || Rd32(0x12020) != value) {
    std::fprintf(stderr, "value %s: error=%u actual=%u expected=%u\n", name, result, Rd32(0x12020), value);
    check(false, message);
  }
}
void setDword(uint32_t key, const char* name, uint32_t value) {
  PutStr(0x11000, name); Wr32(0x12020, value);
  check(call(hle::hle_RegSetValueExA, {key, 0x11000, 0, 4, 0x12020, 4}) == 0,
        "save video preference through RegSetValueExA");
}
}

#ifndef RF_RESOLUTION_HOST_LIBRARY
int main(int argc, char** argv) {
  check(argc == 8, "host arguments");
  dataDirectory = argv[1]; desktopWidth = std::stoi(argv[2]); desktopHeight = std::stoi(argv[3]);
  const std::string action = argv[4];
  const uint32_t width = uint32_t(std::stoul(argv[5])), height = uint32_t(std::stoul(argv[6]));
  const bool defaults = std::string(argv[7]) == "defaults";
  process.game = Config();
  check(process.game.fullscreen == GameConfig::Fullscreen::Desktop, "fullscreen remains device-sized");
  check(process.mem.Reserve() && process.mem.Commit(0x10000, 0x10000, Prot::RW), "guest memory for registry arguments");
  uint32_t key = openVideo();
  if (action == "set") {
    setDword(key, "reswidth", width); setDword(key, "resheight", height);
    setDword(key, "resbits", 32); setDword(key, "gamma", 43);
  }
  if (action == "absent") {
    for (const char* name : {"reswidth", "resheight"}) {
      recomp::PutStr(0x11000, name); recomp::Wr32(0x12000, 4);
      check(call(recomp::hle::hle_RegQueryValueExA, {key, 0x11000, 0, 0, 0x12020, 0x12000}) == 2,
            "existing registry without resolution remains game-owned");
    }
  } else {
    expectDword(key, "reswidth", width, defaults ? "first-run native landscape width" : "saved resolution width survives restart");
    expectDword(key, "resheight", height, defaults ? "first-run native landscape height" : "saved resolution height survives restart");
  }
  if (!defaults) {
    expectDword(key, "resbits", 32, "saved color depth preserved");
    expectDword(key, "gamma", 43, "unrelated video preference preserved");
  }
  check(call(hle::hle_RegCloseKey, {key}) == 0, "close video registry");
  check(munmap(process.mem.base(), GuestMemory::kSize) == 0, "guest memory released");
  std::printf("PASS %s %ux%u desktop=%dx%d\n", action.c_str(), width, height, desktopWidth, desktopHeight);
}
#endif
