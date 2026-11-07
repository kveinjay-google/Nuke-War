# Current local camera integration — 2026-11-03

Latest user instruction reserves the physical iPad. Only the complete Mac game
and dedicated simulator are used; no physical-device discovery, installation,
input or TestFlight upload in this continuation. Earlier Air recovery commands
below are historical and are not authorization to operate the device.

VERIFIED: real production `RFGameGesture`, `RFControls`, `RFJoystickButton` and
`CommandPopup` integration at `-O2` passes in Chinese and English on simulator
`A1D7923D-1C84-4CA6-8556-8CEECB5BF034`. UITouch delivery, SDL queue and guest
memory are explicit fixtures. The test now covers:

- Empty selection single-finger pan: middle-button ownership, relative SDL
  motion, no left click, follow unlocked.
- Selected-unit two-finger translation: batched updates, no accidental zoom,
  click or deselection as fingers lift, follow unlocked.
- Pinch: native wheel direction and origin, follow retained.
- Lifecycle cancellation: exactly one actual SDL middle release across repeated
  `releaseInputs`; it observes the final sink because releases may bypass
  `outputs:`. The original trace-only assertion failure was a test observation
  error, not evidence of a missing product release.
- Real joystick tracking: Right down/up, neutral on release, follow unlocked.

Commands (serial, repository root):

```sh
python3 -I scripts/ios/run_bounded.py --seconds 150 --threads 32 \
 python3 -I tests/test_ios_touch_layout_ui.py \
 --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
 --fixtures build/popup-local-ui-fixtures --language zh --production-bridge
# Repeat with --language en.
python3 -I scripts/ios/run_bounded.py --seconds 150 --threads 32 \
 python3 -I tests/ios/touch_camera_uikit_mutation_gate.py \
 --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
 --fixtures build/popup-local-ui-fixtures
python3 -I scripts/ios/run_bounded.py --seconds 180 --threads 32 \
 python3 -I tests/ios/touch_camera_mutation_gate.py
```

Logs: `build/inventory-continuation/camera-uikit-{zh,en}-complete.log` and
`camera-uikit-mutation.log`. Four UIKit faults (split batched motion, omit final
middle release, wrong stick direction, invert emitted wheel) are precisely
KILLED; `build/touch-camera-uikit-mutation/{results,identity}.json` confirms
production unchanged and scratch restored. Eight existing model/transport
faults are also KILLED in `camera-model-mutation-current.log`.

Six fresh optimized host regressions exit0 in `camera-final-focused.json`:
controls, Objective-C++ SDL emission, pinned SDL/HLE chain, joystick, selection
mode and follow. The emission fixture previously extended past `mouse:` into
new `sourcePoint:` UIKit geometry; its compile failure is preserved in
`camera-final-focused.log`. Extracting only pointer/mouse methods restores the
original fixture boundary, without changing production semantics or assertions.

No product code or App binary changed in this continuation. These results do
not prove physical touch delivery, full-game iOS terrain motion, smooth frame
timing or Bluetooth operation. Complete Mac follow measurements remain in
`CAMERA_FOLLOW.md`; current physical acceptance remains UNVERIFIED.

---

# Camera control verification — 2026-11-03

Source baseline: `port/ios-native`, `514f6eb` (game code `a0c6aa1`). No
production game/runtime changes, replacement game install or TestFlight upload
were performed in this camera verification. Air M4 is the only target:
`<DEVICE_UDID>`. Installed development bundle:
`org.refrozen.local.kevin.game`, 0.1.0 (1); its exact installed binary identity
has not been established this round. This is not acceptance of TestFlight (4).

| Control | Fresh host evidence | Current Air evidence |
|---|---|---|
| Single-finger pan | VERIFIED optimized gesture model, native middle-button emission, fractional raw motion through pinned SDL/HLE | UNVERIFIED this round: UI runner failed before executing its observation case |
| Two-finger pan | VERIFIED batched centroid, no accidental pinch/command, transition/rebase, final lift/release in production model | UNVERIFIED this round; public XCTest has pinch/two-finger tap but no two-finger translation API |
| Camera joystick | VERIFIED deadzone/directions/release/invalid input; extracted production handler emits correct SDL arrows and cancels on panel/edit/hide/collapse | UNVERIFIED this round; new live camera test compiled/signed, not executed |

These host tests do not prove physical touch delivery, actual terrain movement,
smooth frame timing, device direction, or cessation of camera movement. No
current real-game screenshot was obtained. Do not count the test runner launch
as successful execution of a test case.

## Important mode condition

Entering a map explicitly enables box selection (`forceBoxSelection=inMap`),
so the first one-finger drag can select workers. The Select icon also enables
that mode. Cancel clears selection **and** this override. Single-finger pan
then requires zero selected units, normal selection mode and map surface
between normalized y=.05 and .73. With units selected, use two-finger pan or
the joystick. This documents existing behavior; this round did not change it.

## Commands and logs

The five host suites, focused mutation gate and runner build returned zero:

```sh
python3 -I tests/test_ios_touch_controls.py
python3 -I tests/test_ios_touch_event_origin.py
python3 -I tests/test_ios_touch_chain.py
python3 -I tests/test_ios_touch_joystick.py
python3 -I tests/test_ios_touch_mode.py
python3 -I tests/ios/touch_camera_mutation_gate.py
bash scripts/ios/build_game_acceptance.sh
```

Logs: `build/camera-current-{model,origin-joystick,chain,joystick,mode,mutation}.log`.
The controls/origin/joystick fixtures use `-O2 -flto`; real pinned SDL chain and
selection/mode tests use `-O2`. All test processes peaked at one thread.
Camera mutation gate: 8/8 KILLED by their exact expected assertions;
`build/touch-camera-mutation/{results.tsv,identity.json}` verifies scratch
restoration and unchanged production sources.

The initial origin fixture included an unrelated new UIKit popup method and
failed compilation (`build/camera-current-origin.log`). Its extraction boundary
is now limited to the pointer/mouse methods; popup dismissal is recorded and
asserted. The new joystick assertions execute production `joystickChanged:`
and `joystickEdges:` with Foundation stand-ins, not real UIKit touches.

The initial runner build compiled successfully but the macOS system Bash's
`nounset` handling rejected an empty optional argument array. The signing command
now always has a nonempty array. Actual default build/sign/verification passes:
`build/camera-current-acceptance-build-fixed.log`,
`build/ios-game-acceptance/build-report.json`. This is runner-only, not a game
rebuild or device install.

## Physical blocker and recovery

`build/camera-current-observe.log` / `.xcresult`: XCTest runner initialized,
then timed out enabling automation mode after 60 seconds; zero game actions
executed. External watchdog returned 65, 67.26 seconds, peak 23 threads.
The separate phone-control service was offline and was not reconfigured.
Direct read-only screenshot attempts also produced no image; CLI exit zero
with an error is not screenshot success. Air is available over local network
and CoreDevice reports `passcodeRequired=false`; this does not prove UI
Automation has been authorized. Device authentication request is pending.

Once device-side automation authentication is complete, first run
`CommandPopupAcceptanceTests/test00ObserveScreen` and inspect its screenshot.
Do not relaunch an unsaved match or interfere with another foreground app.
In an unpaused map with the camera joystick enabled in the icon palette, run:

```sh
python3 -I scripts/ios/run_bounded.py --seconds 150 --threads 64 \
 xcodebuild test-without-building \
 -xctestrun build/ios-game-acceptance/DerivedData/Build/Products/ReFrozenGameAcceptance_iphoneos26.5-arm64.xctestrun \
 -destination 'platform=iOS,id=<DEVICE_UDID>' \
 -destination-timeout 20 -parallel-testing-enabled NO \
 -maximum-concurrent-test-device-destinations 1 -maximum-parallel-testing-workers 1 \
 -test-timeouts-enabled YES -default-test-execution-time-allowance 110 \
 -only-testing:ReFrozenGameAcceptance/TouchCameraAcceptanceTests/testLiveSingleFingerAndJoystick \
 -resultBundlePath build/camera-current-live-01.xcresult
```

New case uses only public XCTest normal player operations. Review the terrain
and minimap before/after each axis and two seconds after release; confirm inverse
drag direction, directional stick movement and no residual scroll. Assertions
alone do not pass these visual criteria. The test does not cover a selected-unit
case or real two-finger translation: both still require device validation.
