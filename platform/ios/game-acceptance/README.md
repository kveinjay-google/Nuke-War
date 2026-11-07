# Standalone external-game UI acceptance

This XCTest UI target has no host application dependency. Xcode's generated
`.xctestrun` uses `UseUITargetAppProvidedByTests = true`; the tests explicitly
address the already installed `org.refrozen.local.kevin.game`. The runner is
`org.refrozen.local.kevin.gameacceptance.xctrunner`, and the test bundle is
`org.refrozen.local.kevin.gameacceptance`. No game/runtime code is changed.

Build and sign only (no device installation, launch or test execution):

```sh
bash scripts/ios/build_game_acceptance.sh
```

The script generates its project under ignored `build/ios-game-acceptance`,
builds for generic iPhoneOS arm64 with two jobs and an 1800-second watchdog,
then signs the owned runner and nested XCTest code using the existing ordinary
wildcard development profile `<PROFILE_UUID>` and local
identity `<SIGN_IDENTITY>`. It verifies the Air device
membership, bundle authorization, signing identity, deep signature, iPhoneOS
platform and external-App test configuration. Xcode-managed profiles cannot be
used with Xcode's manual signing mode here, so the generic build disables
Xcode signing and signs only the isolated output afterward.

Build evidence is `build/ios-game-acceptance/build-report.json`, including
source/plugin/runner hashes and the real build `.xcresult` path. The file
`latest-build-xcresult.txt` contains that path. A successful build is not a
successful physical UI test.

## Tests and limits

`TouchCameraAcceptanceTests/testLiveSingleFingerAndJoystick` requires an
existing unpaused foreground match and a visible joystick. It clears selection
and explicit box mode, drags the map in four directions, moves the stick in four
directions and captures after movement and two seconds after release. Inspect
terrain/minimap images for direction and stopping; passing input assertions
alone is not camera acceptance. It never relaunches or replaces the match.
Public XCTest has no two-finger translation API, so this case does not test
physical two-finger panning. See `reference/ios/CAMERA_CONTROL_TESTS.md` for the
current host results, device authentication blocker and focused replay command.

`test01HomeIconColdLaunch` terminates the game, presses Home, captures the system
Home Screen, taps the visible SpringBoard icon named `reFrozen`, verifies game
foreground state and attaches a system screenshot after 15 seconds. It does not
substitute `app.launch()` for the icon tap and does not recognize the menu. Put
the installed icon on the visible Home Screen page before execution; failure to
find/tap it is a bounded failure.

`test02BootyBayWorkerTouch` terminates the game and launches with only the normal
arguments `-loadfile` and `Maps/(2)BootyBay.w3m`. After 30 seconds it captures a
system screenshot, computes a centered 4:3 aspect-fit viewport from the actual
landscape XCTest App frame in points, and taps the starting worker target at
`(392/800, 220/600)` within that viewport. This target comes from the existing
800×600 BootyBay screenshot `build/ios-game-air-eva-booty.png`. It attaches the
actual screen/viewport/tap coordinates, screenshot pixel size and a screenshot
after the tap. It uses normal XCTest UI input, not a game input script, guest
memory, win condition or cheat. The geometry requires the default starting
camera; selection/map state require human screenshot review. Foreground/UI
execution assertions alone do not establish menu, map or selection success.

## Replay on the fixed Air device

No device run has been performed by this build task. The device currently has a
known ENOSPC incident; root must resolve storage and retain exclusive device
control before running these commands. The game must already be installed and
provisioned with its own valid game profile. Test execution installs only this
runner, not a replacement game App.

From the repository root, the following creates a fresh result path per run:

```sh
RESULT="$PWD/build/ios-game-acceptance/air-$(date -u +%Y%m%dT%H%M%SZ).xcresult"
printf '%s\n' "$RESULT" > build/ios-game-acceptance/latest-device-xcresult.txt
python3 -I scripts/ios/run_bounded.py --seconds 600 --threads 128 \
  xcodebuild test-without-building \
  -xctestrun "$PWD/build/ios-game-acceptance/DerivedData/Build/Products/ReFrozenGameAcceptance_iphoneos26.5-arm64.xctestrun" \
  -destination 'platform=iOS,id=<DEVICE_UDID>' \
  -destination-timeout 30 -parallel-testing-enabled NO \
  -maximum-concurrent-test-device-destinations 1 -maximum-parallel-testing-workers 1 \
  -test-timeouts-enabled YES -default-test-execution-time-allowance 180 \
  -resultBundlePath "$RESULT"
xcrun xcresulttool get test-results summary --path "$RESULT"
xcrun xcresulttool export attachments --path "$RESULT" \
  --output-path "${RESULT%.xcresult}-attachments"
```

The command references the actual generated SDK 26.5 `.xctestrun`. On an SDK
change, use the exact new path from `build-report.json`. To run one case only,
add either:

```text
-only-testing:ReFrozenGameAcceptance/GameAcceptanceTests/test01HomeIconColdLaunch
-only-testing:ReFrozenGameAcceptance/GameAcceptanceTests/test02BootyBayWorkerTouch
```

Review the four named system screenshots and `cold-launch-evidence` /
`worker-tap-geometry` JSON attachments in the resulting `.xcresult`. Every user
attachment is retained with `.keepAlways`. Physical UI runtime reliability,
icon visibility, device pairing/Developer Mode, game startup and worker selection
remain unverified until root executes and inspects these tests.


## Public checkout signing

Select an authorized device explicitly. Supply local signing settings when
building the runner from the XcodeGen project, then sign and inspect it.

```sh
python3 -I platform/ios/game-acceptance/sign_and_verify.py   --device-udid "$DEVICE_ID" --profile "$RF_PROFILE" --identity "$RF_SIGN_IDENTITY"
```

Pass `RF_TEAM_ID`, `RF_PROFILE_UUID`, and `RF_SIGN_IDENTITY` as Xcode build settings.
Published historical UDID and signing placeholders must be replaced with your own
configuration. Preserve the profile/device compatibility checks.
