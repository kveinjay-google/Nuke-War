# Skill swipe / safe inspection — 2026-11-04

## Current interaction (supersedes historical hold-right below)

- Tap an original HUD skill or copied overhead cell: original left click.
- Swipe down at least24pt, with vertical movement at least1.5 times horizontal:
  one original right click. Eligible skills toggle autocast/auto-repair; the
  original game owns eligibility and state. Release never adds a click.
- Hold still550ms (8pt tolerance): hover the original HUD for its tooltip,
  without left/right button edges. A later drag/release does not cast.
- Unrecognized drags, a second finger, changed complete command state,
  resize/suspension/lifecycle or expired snapshots cancel. Fixed floating
  shortcuts retain long-press layout editing. Settings include Chinese/English
  gesture help.

## Current evidence

VERIFIED host O2/LTO gesture model and O2 ASan/UBSan production owner bridge;
existing inventory and generic touch regressions exit0:
`build/command-gesture-20261104/recheck/results.json` and per-test logs.
Production UIKit/queue, dedicated simulator
A1D7923D-1C84-4CA6-8556-8CEECB5BF034, zh/en PASS:
`recheck/ui-zh.log`, `recheck/ui-en.log` under the same evidence directory.
Synthetic UITouch/recognizer lifecycle and guest/SDL boundaries are doubled;
this is not full simulator gameplay or physical touch acceptance.
Six exact mutations (FRESH/RIGHT/TAP/TIMER/SWIPE/HOVER) KILLED, baselines0,
mutants1, scratch restored and production unchanged: `mutations.log`.

OBSERVED complete Mac original TFT, fresh solo Human Booty Bay:
`build/command-gesture-original-v5/`. Original repair tooltip appears from the
production hover queue before any right click; subsequent original right clicks
show activation/cancellation text. The diagnostic permits only its synthetic
native events in background and enables production iOS absolute coordinates on
Mac; no shipped runtime source is changed, no cheats or game-state writes.
The short solo run is a feature check, not a normal match. Earlier v2 clicked
Patrol, v3 lacked a world-picked anchor, v4 filtered first hover; retained as
invalid/incomplete diagnostics, not auto-repair acceptance. Existing genuine
Moon Well OFF→ON→OFF evidence below remains valid for the right-click consumer.

VERIFIED full iPhoneOS App compiled/linked/ad-hoc signed locally:
`build/command-gesture-candidate/ReFrozenIOS.app`; source/hash/compile command
receipt beside it (54 platform source files). Binary SHA256
`3e4a300adff94c29ab7e4ac1c7401d77e1236f7fca4e6bd519a0f1a6bff65be0`.
Actual O2/noLTO, iPhoneOS26.5/arm64/min16; platform2,94,560 generated function
symbols, static HLE/table objects and system dylibs checked by
`build/command-gesture-20261104/recheck/ios-link.json`. Host-preflight/optimized
SEH gate remains pending; not installed, not launched on a physical device.

```sh
python3 -I tests/test_ios_command_gesture.py
python3 -I tests/test_ios_command_popup.py
python3 -I scripts/ios/run_bounded.py --seconds 150 --threads 48 \
 python3 -I tests/test_ios_touch_layout_ui.py \
 --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
 --fixtures build/popup-local-ui-fixtures --production-bridge --language en
python3 -I scripts/ios/run_bounded.py --seconds 240 --threads 48 \
 python3 -I tests/ios/command_popup_visibility_mutation.py \
 --only SKILL-UI-FRESH,SKILL-UI-RIGHT,SKILL-UI-TAP,SKILL-UI-TIMER,SKILL-UI-SWIPE,SKILL-UI-HOVER \
 --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/popup-local-ui-fixtures
python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 bash scripts/ios/build_game.sh
python3 -I scripts/ios/verify_game_app.py build/ios-game/ReFrozenIOS.app \
 --map build/ios-game/ReFrozenIOS.linkmap --report build/command-gesture-20261104/recheck/ios-link.json
```

## Historical interaction and evidence (hold-right replaced above)

# Skill hold / original autocast — 2026-11-03

## Behavior

Short-tap original HUD abilities or copied overhead command cells for the original
left-button cast/target action. Hold for550ms for one original right-button pair;
release does not cast a second time. Autocast eligibility/state belongs to the
original game, so hold toggles eligible abilities both on and off. Non-autocast
commands retain their original right-button semantics. Fixed floating shortcut
holds still enter layout editing, as previously requested.

## Root causes / bounded changes

OBSERVED: overhead press snapshots can already be201ms old, followed by two300ms
captures during recognition. The old801ms snapshot exceeds the750ms queue lease.
Renew only from the current displayed frame with identical complete command and
selection state and dimensions. Queue/guest-owner freshness and state checks
remain intact. No lease widening or synthetic autocast flag.

OBSERVED: world command mode set every short-tap surface to right. Skill hit-test
now selects left independently of world mode; the existing timer alone invokes
the right-button hold. Original game commands still execute on the guest owner.

## Evidence

VERIFIED O2 production UIKit/bridge on dedicated simulator
A1D7923D-1C84-4CA6-8556-8CEECB5BF034, both English and Chinese:
`build/skill-hold-reviewed-{en,zh}.log`. Covers refreshed hold, changed skill identity
rejection, release suppression, world-mode short tap,550ms delayed right down/up,
raw SDL right event, cancellation. Test doubles cover UITouch delivery, recognizer
state lifecycle for synthetic contacts, SDL sink and guest memory/handler. This
is not full simulator gameplay or physical-device acceptance. Automatic UIKit
reset of manually injected synthetic touches caused the retained
`build/skill-timer-diagnostic.log` failure; no App reset workaround was added.

Retained red reproductions: `build/skill-hold-red.log` (stale overhead press),
`build/skill-hold-hud-red.log` (short tap right in command mode).
Four focused mutations SKILL-UI-FRESH/RIGHT/TAP/TIMER are exact KILLED, every
baseline passes and scratch is restored: `build/skill-hold-mutations-reviewed.log`
and `build/popup-visibility-mutation/result-SKILL-UI-FRESH-SKILL-UI-RIGHT-SKILL-UI-TAP-SKILL-UI-TIMER.json`.
Host gesture, command popup and inventory regressions pass:
`build/skill-focused/results.json`.

```sh
python3 -I scripts/ios/run_bounded.py --seconds 240 --threads 48 \
 python3 -I tests/ios/command_popup_visibility_mutation.py \
 --only SKILL-UI-FRESH,SKILL-UI-RIGHT,SKILL-UI-TAP,SKILL-UI-TIMER \
 --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
 --fixtures build/popup-local-ui-fixtures
```

## Complete App

VERIFIED compiled/linked/ad-hoc locally signed, not installed:
`build/skill-complete-candidate/ReFrozenIOS.app`.
Binary SHA25664cd6d81214dfd72b3ebbcb349830b2d764d27244dfc7cfb7faf8c40337be4de.
59-source receipt changes only TouchControls.mm and CommandPopupPanel.inc since
chat candidate; compiled game inputs unchanged. Actual O2/noLTO compile commands,
Apple Clang21.0.0, SDK26.5; arm64 iOS platform2,94,560 generated functions and HLE
registrars retained, system dylibs only, strict local signature. Receipt beside
App; `build/skill-complete-ios-link.json`, `build/skill-complete-build.log`.

```sh
python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 \
 bash scripts/ios/build_game.sh
python3 -I scripts/ios/verify_game_app.py build/ios-game/ReFrozenIOS.app \
 --map build/ios-game/ReFrozenIOS.linkmap --report build/skill-complete-ios-link.json
```

Physical devices remain untouched. Whole-game optimized SEH/host-preflight,
current Air features, physical Bluetooth,30–60min normal and specified DotA match
and device cold save/load remain unverified. App build does not remove these gates.


## Original game consumer

OBSERVED in the complete Mac original game diagnostic (not iPad): Booty Bay,
Night Elf, normally select a wisp and build a Moon Well. Inspected original
screenshots under `build/skill-autocast-original-v3/shots/`:

- before-tip: original tooltip “点击右键以启动自动施放功能”, no active gold corners.
- after-one: original tooltip “点击右键以取消自动施放功能”, active gold corners.
- after-two: original tooltip returns to “启动”, active corners removed.
- short-target: original “选择目标” and targeting reticle/Cancel command.
- cancelled-target: Escape restores original command grid, autocast remains off.

Three production queue operations accepted; guest-owner dispatch logs slot0 at
637,488 with buttons3,3,1, tickets169,366,474 respectively. No private autocast
flag write or bypass. The diagnostic has complete generated code/runtime with a
test-only background input admission and native-hover script source; actual
command helper and guest UI perform the change. Physical touch/long recognition
is established only within the separately stated UIKit fixture boundary.

The first retained original run built the Moon Well and toggled once, but then
relative scripted move displaced the camera; its second queue was rejected for
no snapshot. The second retained run spawned at the other map start position,
so its fixed construction spot was refused. Neither is functional acceptance.
V3 inspects actual starting location and construction, then uses absolute native
hover to read before/on/off tips. Original game data and generated outputs stay
local and ignored. Script, transactions, screenshots, logs, binary hash and
external-watchdog cleanup receipt stay in the v3 directory.

V3 stopped at the planned300s diagnostic deadline (SIGTERM, not game exit or
match completion), external wrapper exit0, peak38threads, cleaned=true. All
workers/processes have ended. `evidence.json` records the three accepted
operations/dispatch buttons and hashes of five visually reviewed screenshots.
