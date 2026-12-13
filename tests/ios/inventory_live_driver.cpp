// Opt-in Mac-only producer for the production inventory queue. Linked into a
// separate local diagnostic executable; never included in the shipped App.
// The worker only reads copied snapshots and enqueues normal player commands.
#include "CommandPopup.h"
#include "CameraFollow.h"
#include <atomic>
#include <chrono>
#include <cstdlib>
#include <fstream>
#include <sstream>
#include <thread>

#ifdef REFROZEN_INVENTORY_BACKGROUND_ADAPTER
extern "C" uint32_t RefrozenInventoryTestWindow();
extern "C" bool RefrozenInventoryTestSnapshot(refrozen::ios::popup::InventoryHit*);
#endif
namespace {
uint32_t commandWindow() {
#ifdef REFROZEN_INVENTORY_BACKGROUND_ADAPTER
  return RefrozenInventoryTestWindow();
#else
  // Explicit test window required when using an unadapted runtime.
  const char* value = std::getenv("REFROZEN_INVENTORY_TEST_WINDOW");
  if (!value) return 0;
  char* end = nullptr;
  const auto id = std::strtoul(value, &end, 10);
  return end != value && !*end && id <= UINT32_MAX ? uint32_t(id) : 0;
#endif
}
using namespace refrozen::ios::popup;
std::optional<InventoryHit> inventory() {
#ifdef REFROZEN_INVENTORY_BACKGROUND_ADAPTER
  InventoryHit snapshot;
  return RefrozenInventoryTestSnapshot(&snapshot)?std::optional<InventoryHit>(snapshot):std::nullopt;
#else
  // Find any occupied slot without assuming a HUD resolution or aspect ratio.
  for (unsigned y = 0; y < 100; ++y)
    for (unsigned x = 0; x < 100; ++x)
      if (auto hit = surfaceInventory({(x + .5) / 100, (y + .5) / 100})) return hit;
  return {};
#endif
}
struct Driver {
  std::atomic<bool> stop{false};
  std::thread worker;
  Driver() {
    const char* input = std::getenv("REFROZEN_INVENTORY_TEST_COMMANDS");
    const char* output = std::getenv("REFROZEN_INVENTORY_TEST_RESULTS");
    if (!input || !output) return;
    worker = std::thread([this, input = std::string(input), output = std::string(output)] {
      size_t consumed = 0;
      unsigned commands = 0;
      while (!stop.load()) {
        std::ifstream stream(input, std::ios::binary | std::ios::ate);
        const auto size = stream.tellg();
        if (size >= 0 && size <= 65536 && size_t(size) >= consumed) {
          stream.seekg(consumed);
          std::string line;
          while (std::getline(stream, line) && commands < 128) {
            // A final newline commits an append; do not consume partial writes.
            if (stream.eof()) break;
            ++commands;
            consumed += line.size() + 1;
            std::istringstream request(line);
            std::string op, tag, followMode;
            unsigned slot = 0,button = 1;
            Point point;
            bool parsed = false;
            if (request >> op) {
#ifdef REFROZEN_CAMERA_FOLLOW_DIAGNOSTIC
              if (op == "follow") parsed = bool(request >> followMode >> tag) &&
                  (followMode == "absolute" || followMode == "buffered" || followMode == "off");
#endif
              if (op == "sample") parsed = bool(request >> tag);
              if (op == "skill") parsed = bool(request >> slot >> button >> tag) && slot<12 && (button==0||button==1||button==3);
              if (op == "use") parsed = bool(request >> slot >> tag);
              if (op == "drop") parsed = bool(request >> slot >> tag);
              if (op == "inspect") parsed = bool(request >> slot >> tag);
              if (op == "drag") parsed = bool(request >> slot >> point.x >> point.y >> tag);
            }
            if (!parsed || tag.empty() || tag.find_first_not_of("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_") != std::string::npos) continue;
#ifdef REFROZEN_CAMERA_FOLLOW_DIAGNOSTIC
            if (op == "follow") {
              // Test-only equivalent of the UIKit setting; all camera reads and
              // guest calls remain in the production owner-thread pump.
              using namespace refrozen::ios;
              cameraFollowPump.store(PumpCameraFollow);
              cameraFollowMode.store(followMode == "buffered" ? FollowMode::Buffered : FollowMode::Absolute);
              SetCameraFollowAvailable(true);
              SetCameraFollowEnabled(followMode != "off");
            }
#endif
            auto frame = latest();
            auto hit = inventory();
            bool queued = false;
            if (hit && (op == "use" || op == "drop" || op == "drag" || op == "inspect")) {
              hit->slot = slot;
              queued = queueInventory(*hit, commandWindow(), op == "drag" ? std::optional<Point>(point) : std::nullopt,op == "inspect" ? 0 : op == "use" ? 1 : 3);
            }
            if (op == "skill" && frame) queued = queue(frame,slot,commandWindow(),int(button));
            std::ofstream result(output, std::ios::app);
            result << "{\"tag\":\"" << tag << "\",\"operation\":\"" << op
                   << "\",\"snapshot_valid\":" << (hit ? "true" : "false")
                   << ",\"queued\":" << (queued ? "true" : "false")
                   << ",\"follow_enabled\":" << (refrozen::ios::cameraFollowEnabled.load() ? "true" : "false") << ",\"slots\":[";
            if (hit) for (unsigned i = 0; i < 6; ++i) {
              const auto& cell = hit->state.cells[i];
              result << (i ? "," : "") << "{\"type\":" << cell.type
                     << ",\"reference\":[" << cell.reference[0] << ',' << cell.reference[1]
                     << "],\"center\":[" << (cell.rect.left + cell.rect.right) / 2
                     << ',' << (cell.rect.top + cell.rect.bottom) / 2 << "]}";
            }
            result << "],\"item_target_action\":" << inventoryTargetAction();
            if(op=="skill"||op=="sample") {
              result << ",\"command_frame\":" << (frame?"true":"false") << ",\"cells\":[";
              if(frame)for(unsigned i=0;i<12;++i){
                result<<(i?",":"")<<"[";
                for(unsigned j=0;j<frame->state.cells[i].words.size();++j)result<<(j?",":"")<<frame->state.cells[i].words[j];
                result<<"]";
              }
              result << "]";
            }
            result << "}\n";
          }
        }
        std::this_thread::sleep_for(std::chrono::milliseconds(100));
      }
    });
  }
  ~Driver() { stop.store(true); if (worker.joinable()) worker.join(); }
} driver;
}
