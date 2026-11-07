#pragma once
#include "TouchTextSession.h"
#include <atomic>
namespace recomp {struct Ctx;}
namespace refrozen::ios {
// Callback must copy text before returning; invoked on the guest owner thread.
using TextPrompt=void(*)(uint64_t,const std::string&,size_t);
inline std::atomic<TextPrompt> gameTextPrompt{nullptr};
inline TextSession gameTextSession;
inline std::atomic<void(*)(recomp::Ctx&)> gameTextPump{nullptr};
void PumpGameText(recomp::Ctx&);
}
