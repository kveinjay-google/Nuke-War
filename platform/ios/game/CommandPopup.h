#pragma once
#include "CommandPopupRoof.h"
#include "InventoryTouchModel.h"
#include "HeroSkillModel.h"
#include <atomic>
#include <memory>
#include <vector>
namespace refrozen::ios::popup {
// Called after the original object handler returns, on the guest owner.
using PickObserver=void(*)(uint32_t target,uint32_t xBits,uint32_t yBits,uint32_t viewport);
inline std::atomic<PickObserver> selectedPickObserver{nullptr};
struct Snapshot {
 uint32_t id=0;uint64_t born=0,activation=0;State state;Point anchor;
 int width=0,height=0,sourceWidth=0,sourceHeight=0,left=0,top=0;
 std::shared_ptr<const std::vector<uint8_t>> bgra; // shared across position-only updates
 bool hero=false;Rect world;std::optional<Point> heroOrigin;
};
void cameraUpdated(uint32_t rectangle);
void install();
void setEnabled(bool);
void dismiss();
std::shared_ptr<const Snapshot> latest();
std::shared_ptr<const Snapshot> latestHero();
void suspendHeroMovement();
bool queueHeroMove(std::shared_ptr<const Snapshot>,uint32_t window,Point stick);
bool queueSkill(std::shared_ptr<const Snapshot>,unsigned slot,uint32_t window,std::optional<Point> target=std::nullopt,int button=1);
bool surfaceMinimap(Point normalized);
std::optional<State> surfaceCommand(Point normalized);
std::optional<InventoryHit> surfaceInventory(Point normalized);
// Button0 hovers the original item tooltip; button3 arms its original target.
bool queueInventory(const InventoryHit&,uint32_t window,std::optional<Point> target=std::nullopt,int button=3);
bool queue(std::shared_ptr<const Snapshot> snapshot,unsigned slot,uint32_t window,int button=1);
}
