#include "runtime/runtime.h"
#include <cstdlib>
#include <cstring>

namespace {
// Mirror TFT 1.26a's network and replay checks (6F53E670 / 6F53F160).
// TLS slot 13 in the game's per-thread table points at the session owner.
bool readField(uint32_t base, uint32_t offset, uint32_t& value) {
    if (!base || base > UINT32_MAX - offset || ((base + offset) & 3)) return false;
    auto& memory = recomp::g_proc->mem;
    const auto address = base + offset;
    if (!(static_cast<unsigned>(memory.QueryProt(address)) & 1)) return false;
    value = memory.read<uint32_t>(address);
    return true;
}
}

unsigned NukeWarSelectionLimit() {
    static const bool enabled = [] {
        const char* value = std::getenv("NUKEWAR_ENHANCED_GROUPS");
        return value && std::strcmp(value, "1") == 0;
    }();
    if (!enabled || !recomp::g_proc) return 12;
    auto* thread = recomp::CurrentThread();
    uint32_t slot, table, owner, state, session, provider, replay;
    if (!thread || !readField(0x6FAB7BF4, 0, slot) || slot >= 64 ||
        !readField(thread->teb, 0xE10 + 4 * slot, table) ||
        !readField(table, 13 * 4, owner) || !readField(owner, 0x10, state) ||
        !readField(state, 8, session) || !readField(session, 0x2288, provider) ||
        !readField(session, 0x610, replay)) return 12;
    return (provider == 0x4C4F4F50 || provider == 0x4E4F4E45) && replay != 1 ? 24 : 12;
}
