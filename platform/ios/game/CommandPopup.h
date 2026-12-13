#pragma once
#include "CommandPopupRoof.h"
#include "InventoryTouchModel.h"
#include "HeroSkillModel.h"
#include "CommandPresentation.h"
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
 std::array<CommandInfo,12> commands{};
 bool hero=false,worker=false;Rect world;std::optional<Point> heroOrigin;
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
// Refresh a menu's identity lease without trusting its old timestamp.
std::optional<InventoryHit> refreshInventory(const InventoryHit&);
// Actual original target controller only: 1 = use, 3 = drop/give, 0 = idle.
int inventoryTargetAction();
// Button0 hovers, button1 uses the item, button3 arms its original drop target.
// Only a drop may supply a destination; use leaves targeting to the player.
bool queueInventory(const InventoryHit&,uint32_t window,std::optional<Point> target=std::nullopt,int button=3);
// Find the standard Town Portal scroll (stwp), then click its original slot.
bool queueTownPortal(uint32_t window);
// Optional offline assistance. Preserve one owned hero while browsing the map.
bool armTeleport(uint32_t window);
bool teleportArmed();
void cancelTeleport();
bool queueTeleport(uint32_t window,Point source);
bool queue(std::shared_ptr<const Snapshot> snapshot,unsigned slot,uint32_t window,int button=1);
}
