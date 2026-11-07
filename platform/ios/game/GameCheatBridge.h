#pragma once
#include "GameCheats.h"
#include <atomic>
namespace recomp {struct Ctx;}
namespace refrozen::ios {
inline std::atomic<void(*)(recomp::Ctx&)> gameCheatPump{nullptr};
inline std::atomic<uint32_t> gameCheatOwner{0};
inline void ResetGameCheats(){gameCheats.reset();gameCheatOwner.store(0);}
void PumpGameCheats(recomp::Ctx&);
}
