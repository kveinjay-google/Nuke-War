# HUD and camera-stick correction — 2026-11-05

## User operations

- Settings → Controls & Visibility → Hide lower HUD (设置 → 操作与显示 → 隐藏下方HUD).
  This is independent of hiding virtual shortcuts. Switching back restores the full HUD.
- While hidden, the minimap is rendered separately in the upper-right region,
  below Settings/Collapse. Drag its labelled top bar to reposition it; saves
  automatically. Tap the map area for original game navigation.
- Push the camera stick to move the camera; sustained deflection no longer
  allows the .55-second layout editor to cancel its direct finger recognizer.
  Hold the un-deflected centre to enter layout editing.

## Current implementation — native viewport, 2026-11-05

The lower console no longer covers a scaled crop. `HudViewport.cpp` wraps the
original CWorldFrame update (`6F39C090`) and world renderer (`6F6081C0`), retaining
both complete lifted bodies. The original world viewport extends down to zero;
the shared parent rectangle and temporary camera fields are restored on exit.
The original camera setup (`6F4E6C80`) adjusts the diagonal FOV to preserve
horizontal focal length as viewport height grows, including its global-rectangle
path. This adds real vertical scene coverage without enlarging world pixels or
discarding side edges. World input and overhead command positions are identity
mapped; only the detached minimap requires inverse mapping.

After world rendering, a same-size GPU snapshot retains the newly visible
terrain. Original HUD rendering still supplies the command/inventory atlas and
callbacks. Final presentation restores only the bottom console band at identical
source/destination pixel coordinates, then copies the original minimap. Top
resources and left hero/idle-worker portraits remain visible. Each snapshot is
consumed once and retired before its graphics device is destroyed; there is no
normal CPU full-frame readback. `ShowInterface(false)` remains unsuitable because
the original function clears the active input controller.

Actual Mac map evidence, exact commands, lens comparison and scoped verification
are in [NATIVE_VIEWPORT.md](NATIVE_VIEWPORT.md). Complete iPhoneOS build27 is
linked and locally development-signed, not installed or device-tested. Original
portrait long-press repositioning is still open; keeping portraits visible does
not implement dragging them.

## Historical implementation — superseded crop (build12–26)

`HudPresentation` reads the existing 1.26a world viewport and actual CMinimap
frame on the guest owner. It copies the rendered backbuffer into a temporary
GPU render target, covers the bottom panel with a uniformly scaled world crop,
and copies the original minimap into the saved destination. The top resource
strip is retained. Cover preserves model proportions but crops world side edges;
this does not extend the game camera projection or claim a larger world view.
A GPU scratch target is released each frame, with no CPU full-frame readback.
Air build20 system screenshots confirm world composition and the actual map.
Map letterboxing is still visible; visual sizing/performance refinement continues.

The original HUD remains internally rendered for command pixel sampling, after
which composition executes even on early returns from popup capture. Do not use
ShowInterface(false): the original implementation clears the active input
controller. `ClientPoint` applies the published inverse even when host/client
sizes match. Original-coordinate command callbacks, inventory targets and hover
use a separate provenance path to prevent double transforms. The overhead
command anchor applies the forward transform. No game logic is bypassed.

## Reproduce

Run from the repository root. Retain the existing pinned dependency prefixes,
lifted code and cached input certificate.

```sh
python3 -I tests/test_ios_hud_presentation.py
python3 -I tests/test_ios_touch_joystick.py
python3 -I tests/test_ios_touch_pointer.py
python3 -I tests/test_ios_touch_event_origin.py
python3 -I tests/test_ios_touch_preferences_validation.py
python3 -I tests/test_ios_touch_persistence.py
python3 -I tests/test_ios_command_popup.py
python3 -I tests/ios/hud_presentation_mutation_gate.py
python3 -I tests/ios/runtime_settings_mutation_gate.py
python3 -I tests/ios/inventory_touch_mutation_gate.py --only IOS-INVENTORY11
python3 -I tests/test_ios_touch_layout_ui.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/touch-layout-ui-A1D7923D-en-bridge/LayoutTest.app/PopupFixtures --production-bridge
python3 -I tests/test_ios_touch_layout_ui.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/touch-layout-ui-A1D7923D-zh-bridge/LayoutTest.app/PopupFixtures --production-bridge --language en
python3 -I tests/ios/command_popup_visibility_mutation.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/touch-layout-ui-A1D7923D-en-bridge/LayoutTest.app/PopupFixtures --only HUD-UI-SWITCH,HUD-UI-DRAG,HUD-UI-SOURCE,STICK-UI-HOLD,HUD-UI-LEFT
bash scripts/ios/build_game.sh --certificate build/ios-host-startup-observation.json
python3 -I scripts/ios/verify_game_app.py build/ios-game/ReFrozenIOS.app --map build/ios-game/ReFrozenIOS.linkmap --report build/hud-full-link.json
```

Fixture paths must refer to the other language output, not their own destination.
After mutation testing, rerun a production fixture to restore the unmutated app.
All new host mutants and the five UIKit mutants were killed at their exact
expected assertions. Patch0060 was applied to a scratch tree replaying patches
0001–0059 and compared byte-for-byte with the current runtime. Production
runtime and generated source remain local and ignored.

## Delivery and acceptance

Build `0.1.0(12)`, `org.refrozen.local.kevin.game`, is development-signed using
the existing Air-authorized extended-VA profile, installed on Air M4
`<DEVICE_UDID>`. Same bundle, no uninstall or data cleanup. Source,
actual compile commands, binary and evidence hashes are in
`build/hud-delivery12/receipt.json`. No mini/iPhone interaction or TestFlight upload.

The earlier build11 launch returned `Locked`; build12 post-install lock state
still requires the passcode, so an unchanged launch was not retried. Current
physical-device acceptance is
**pending**, distinct from compiled/linked/signed/installed. Unlock Air; launch
normally; load a regular map; push the stick continuously for >.55 seconds;
hide HUD; verify world/top strip/map pixels, tap the detached map, drag its bar,
then repeat navigation and restart to check saved position. Restore full HUD;
check popup tap/hold and inventory targeting in both modes. Use a system/XCTest
screenshot: the game's own screenshot observer runs before the compositor and
cannot prove the final composed display. Observe frame timing and GPU errors.
No completed match, cold save/load or optimized full-runtime SEH claim is made.

## Air build20 follow-up — direct touch, 2026-11-05

The previous UIControl tracking assumption was falsified: the real-device
`stick-diagnostic19/stick.log` contains only hold/cancel, no displacement.
RFJoystickGesture now owns the first direct finger, delivers centre-to-edge
motion and stationary deflection, and releases on end/cancel/reset. A second
finger cannot replace its owner. The centre remains available for layout hold.

The correct minimap is CGameUI+3c0 / vtable6F94002C (RTTI CMinimap), not
+3f4 /6F9401E4 (CPortraitButton). Its embedded CLayoutFrame bounds are
+f8..104 / valid+108, while+12c..138 are parent clipping bounds. Evidence:
`build/hud-minimap-layout.asm` and live diagnostic/screenshot evidence.

Latest delivery: `build/stick-delivery20/ReFrozenIOS.app`, build20, same
bundle and exact Air UDID as above; signed/installed and launched without
debugger. O2/noLTO complete link, platform2/staticHLE/94560 functions verified.
Normal Booty Bay map screenshots confirm four-direction edge holds. Fresh-map
`stick20-live-center-drag.xcresult` confirms centre→deflection, held2s, all four
directions and diagonal; each released camera rectangle remains in position
after1s. See `live-stick-map-contact.png`, raw attachments and
`stick-events-live.log`. `stick20-center.xcresult` confirms centre hold editing.
The earlier `stick20-center-drag.xcresult` reached a defeat dialog, so it proves
only event delivery and is explicitly excluded from camera acceptance.

Verification: `build/stick-ui-mutations-resumed.log` has STICK-UI-DIRECT,
MOVE,CANCEL and CAM-UI-BATCH,RELEASE,STICK,ZOOM all exactly KILLED. Final
production zh/en logs `stick-ui-final-zh.log`,`stick-ui-final-en.log` pass;
O2/LTO model `stick-host-model-final.log` passes. HUD9 exact mutations pass in
`hud-map-art-mutations.log`; popup36 in`hud18-popup-mutations.log`. Runner
adds bounded0..3s drag-end hold, tested in`stick-player-sequence-green.log`;
acceptance runner build/sign PASS. No full-match, cold-save/load, optimized
full-runtime SEH or TestFlight acceptance is claimed.

## Proportional stick / fitted map / touch layout (2026-11-05)

The stick publishes one atomic analog sample, not arrow-key repeats. The
original UI owner poll integrates radial displacement in world units/second,
with55ms velocity response and50ms elapsed cap. Release clears the sample and
velocity immediately. Direct-touch ownership is unchanged. O2/LTO tests cover
half/full strength, diagonal magnitude, poll intervals, owner/lifecycle/target
mode, nested entry, register/stack restoration and fault propagation. The
production bridge also executes4actual generated camera/coordinate bodies.

Minimap content comes from the pinned original256-texel raster padding:
CMinimap+214/+218, initialized+624. Original stores6F36EEB8/6F36EEE3 and
raster application6F361A2F/6F361A4C establish this cropping boundary. Fog is
never classified from black pixels. Full frame remains fallback before ready.
Compositor and UIKit preserve actual pixel aspect and inverse touch mapping.
Wide/tall/square/content/fog cases have optimized host tests.

Default controls use left navigation, right command arc, adjacent skill/item
clusters and central group row, with restrained race-colored forged rims and
press feedback. Existing custom positions win. Settings → Appearance & Layout
→ Apply recommended layout explicitly resets positions only. No artwork from
Honor of Kings is copied; its thumb-zone hierarchy informed the grouping.

The centered reserve palette adapts up to740×340pt (about56%×46% of safe area).
Hold a palette icon still for 0.35s, then drag it to safe screen space and
release to add it at that physical point;
drag a screen action into the palette to hide it. Left-handed coordinates are
mirrored only for stored positions. Only the chosen icon in an inactive group
is exposed. Swipe anywhere over icons to browse; moving more than 10pt before
the hold is recognized gives the gesture to scrolling, even across the border.
Short palette taps have no add/remove action. Title drags move the palette.
Drop back inside, outside safe screen area,
or cancelled add leaves settings unchanged. Cancelled screen move restores its
prior position. Successful drops save immediately. Settings/Done remain exits.

Evidence: build/touch-polish-follow-gate.log(35exact),
touch-polish-hud-gate.log(15exact), touch-polish-transport-gate.log(8exact),
touch-polish-generated.log; build/palette-drag-red.log→green.log and
palette-drag-final-en.log execute the real O2 UIKit implementation. The expanded
UIKit exact gate is recorded separately after completion.

Build21 installed and launched without debugger on Air. The inspect xcresult
shows a real Booty Bay map and fitted minimap with the user's retained layout.
The subsequent analog sequence failed before test execution with CoreDevice
Mercury1001/connection invalidated; it provides no motion evidence. Build20's
physical movement results are historical, not acceptance of new smoothing.
At that checkpoint, continuous smoothness, frame pacing and new drag semantics
still required physical observation. Build22 drag observations follow below;
still screenshots do not establish 60 FPS or full matches.

Finalbuild22: fullcompile/link/signature/platform checksPASS; samebundle
installedAir and launched independently of debugger. `palette22-player.xcresult`
exit0(24peakthreads) captures stick move/release and opened editor in normal
BootyBay. `palette22-drag.xcresult` fails only finalaccessibility Done lookup;
preceding screenshots explicitly show hero hidden in screen/markedavailable
then restored by palette drag to its prior approximate location. Corrected
coordinate Done flow `palette22-finish.xcresult` exit0, screenshots confirm
editor closed, reopened and closed again. No controls reset or data deletion.
UIKit22exactkills now complete; see TEST_COVERAGE.md for initialKILLED-OTHER
exclusion. Final nonmutant English productionfixture PASS,24peakthreads.

`palette22-map.xcresult` exits 0. Its normal player tap in the fitted minimap
returns the camera to the base, confirmed in
`build/touch-polish-delivery22/map-attachments/D89681E1-ADB4-4DD3-A8FF-94FA5FA6C44C.png`.
The final camera O2/LTO, HUD O2 ASan/UBSan and native SDL emitter checks are
recorded in `build/touch-polish-final-boundary-checks.log`. Source and artifact
SHA-256 identities match the delivery receipt; the complete app's actual
compile commands retain O2 without LTO. Continuous smoothness remains unmeasured.

Reproduce delivery:
```sh
bash scripts/ios/build_game.sh --certificate build/ios-host-startup-observation.json
python3 -I scripts/ios/verify_game_app.py build/touch-polish-delivery22/ReFrozenIOS.app --map build/touch-polish-delivery22/ReFrozenIOS.linkmap --report build/touch-polish-delivery22/verify.json
python3 -I scripts/ios/run_player_sequence.py build/touch-polish-delivery22/player.steps.json --result build/touch-polish-delivery22/<new-name>.xcresult
```
The app/linkmap are copied from build/ios-game after build; deliverychanges only
CFBundleVersion22then signs with the existing Airprofile. Exact commands,
hashes and input/compileidentities remain in ignored deliveryreceipt.json.


## Palette browsing correction — build23

The previous immediate-pan reserve icons intercepted scrolling. Now swipe
anywhere on icons to browse; hold still 0.35s for the preview, then drag outside
and release in safe space to add. Plain taps have no reserve action. Existing
screen-to-palette hide, left-handed drop coordinates, cancel rollback, auto-save,
responsive sizing and custom positions remain. Chinese/English help updated.

Real synthesized UIKit gestures pass (simulator O2, isolated guest/SDL boundary);
27 exact UIKit mutants KILLED. Full O2/noLTO App linked, signed, same-bundle
installed as23 on Air M4 and independently process-launched. No new physical
gameplay or continuous-motion acceptance is inferred. Reproduce tests from
TEST_COVERAGE.md and full build/sign/verify with the existing commands above,
using `build/palette-hold-delivery23` instead of delivery22.
