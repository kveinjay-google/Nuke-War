# Optional hero movement controls — 2026-11-05/06

## Design and implementation plan

User authorizes direct implementation. Extend the existing circular skill dock rather than replacing original game orders. Alternatives considered: physical key emulation depends on remapped bindings; direct coordinate writes bypass pathfinding. Use original Move/Stop command descriptors and the existing validated original target-controller bridge.

- Default-off, persisted `heroMovement` option in Controls & Visibility. The original camera mode stays the default. When enabled, a gesture beginning on a single owned, live hero routes the left stick to hero movement; otherwise it remains a camera stick. Route and selected identity stay fixed until release. Selection change blocks movement until the next gesture.
- Every 160 ms at most, held deflection requests an original Move command to an onscreen point in that direction. Original pathfinding, collision and speed apply. This is directional destination control, not analog hero speed. Dead zone .22, finite/clamped vector. Release requests Stop once, with bounded retry while the original target transition completes.
- Right skill painting drag retains original target casting. Beginning a skill gesture suspends held movement until the left stick returns to neutral. Stop/repeated Move must not cancel spell windup/channeling. Explicit action/world commands likewise supersede movement.
- Keep camera gestures, minimap and persisted Follow controls. Movement resumes an already enabled follow preference, never silently changes it. Offscreen origin cannot manufacture a target. Camera-stick mode remains available by disabling hero movement.
- UIKit only uses copied snapshots; owner dispatch revalidates original selection identity, local ownership, descriptor identity, viewport and target controller. Hidden/settings/background/keyboard gates release inputs.

## Tasks

1. Add failing O2 model cases for routing/session ownership, dead zone, paced commands, release Stop and spell preemption. Run, then implement isolated `HeroMovementModel.h`.
2. Extend production command bridge with Move/Stop slot lookup, exact target-controller binding and dispatch-time ownership checks. Add failing production bridge assertions first; execute O2 ASan/UBSan test.
3. Wire joystick begin/hold/release and display-link retry, skill/action preemption, saved setting and Chinese/English Help. Add real UIKit fixture assertions for routing, simultaneous fingers and saved settings.
4. Add exact scratch mutations for changed model/bridge/UIKit behavior. Verify focused tests, simulator fixtures, prior skill regressions and cached full iPhoneOS build/link with bounded workers. Record commands/evidence and local commit.

## Acceptance boundary

Local model/bridge/UIKit fixtures are not real hero gameplay. No physical device installation or TestFlight upload requested in this turn. Original full optimized SEH and long-game acceptance remain open.

## Implementation and evidence

- VERIFIED locally: `HeroMovementModel.h` fixes selection identity for each held gesture, applies .22 dead zone and 160ms pacing, retries release Stop for at most750ms, and latches skill/action suspension until neutral. Current Move/Stop descriptor lookup uses published TFT orders851986/851972; game-owner dispatch validates copied state and local hero ownership.
- Movement-only target transitions retain the skill artwork for its existing750ms validity window after checking the exact original target controller and selection. No stale world target is permitted. UIKit never reads guest memory.
- A new explicit gesture revokes queued Move/Stop and the paced Move target guard. Cancellation sends Escape only on the original owner and only for the matching Move controller. Completed targets need no Escape. The guest context is restored. A quick skill release can wait in one bounded deferred slot; extraction and queue offer share the mutex. Newer gestures, inventory/command inputs, settings and deactivation revoke stale work. An epoch handles suspension inside the original Move call.
- Normal-mode presentation invalidates completed skill guards, so a new left-stick gesture works after aimed casting. Skill begin suppresses both repeated Move and release Stop; it does not silently change camera-follow intent.
- The `heroMovement` setting defaults off, appears as **英雄摇杆移动 / Hero movement stick**, and saves through the actual settings action. Disabling restores the original camera stick. With no single owned hero selected, it also remains a camera stick. Chinese/English Help documents both modes, manual camera/minimap access and optional follow.

Reproduce from repository root (serialize host mutation gates because they share test executables):

```sh
/opt/homebrew/bin/python3 -I tests/test_ios_hero_movement.py
/opt/homebrew/bin/python3 -I tests/test_ios_command_popup.py
/opt/homebrew/bin/python3 -I tests/ios/hero_skill_mutation_gate.py --movement
/opt/homebrew/bin/python3 -I tests/ios/hero_skill_mutation_gate.py --movement --ui-only --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/popup-militia/fixtures
/opt/homebrew/bin/python3 -I tests/ios/hero_skill_mutation_gate.py
/opt/homebrew/bin/python3 -I tests/test_ios_touch_layout_ui.py --simulator 637E50D2-C2F0-42CC-BBE2-878BA99D9E2B --fixtures build/popup-militia/fixtures --hero-skills --language en
bash scripts/ios/build_game.sh
/opt/homebrew/bin/python3 -I scripts/ios/verify_game_app.py build/ios-game/ReFrozenIOS.app --map build/ios-game/ReFrozenIOS.linkmap --report build/hero-movement-tests/link-report.json
```

Evidence is local in `build/hero-movement-tests`, `build/hero-movement-mutations`, `build/hero-skill-mutations` and the simulator output folders. The production bridge fixture uses synthetic guest memory and original event/window boundaries, rather than a live hero. Recorded RED cases include missing policy, optional UIKit route, Move dock preservation and completed-spell movement. Mutation results and the final source/build hashes are indexed by `receipt.json`.

Full iPhoneOS App: `build/ios-game/ReFrozenIOS.app`, runtime plus generated code, actual O2/noLTO, iOS platform2, static HLE and94560 guest functions. Xcode26.6/17F113, AppleClang21.0.0/clang-2100.1.1.101, SDK26.5, fixed SDL3.4.18 and existing prefixes/cache. Build watchdog1800s, parallel2, measured peak23threads. Existing deprecated UIKit and duplicate static-library warnings remain; they did not block linking.

No new signing, device install, gameplay launch or TestFlight upload. Air historical build28 and TestFlight historical build7 do not include this option. Physical hero movement smoothness, pathfinding/obstacles, spell windup/channeling and multi-finger gameplay remain unverified. Original optimized SEH, cold save/load and full ordinary/DotA matches retain their existing open status.

## Air delivery and startup repair — 2026-11-06

The preceding paragraph describes the original feature checkpoint. Build30 now
contains that exact tested game executable and is installed on Air M4
`<DEVICE_UDID>`, local bundle `org.refrozen.local.kevin.game`.
Actual Xcode device screenshot `build/hero-delivery30/air-launcher.png` shows the
Nuke War launcher with Start Game. OS launch PID9965 had no debugger attached.
This is launcher acceptance; menu/map/physical hero movement were not retested.
No TestFlight upload, uninstall or sandbox cleanup occurred.

Failed build29 was signed from an ordinary build with a pending input stamp;
Entry.mm rejected it before the launcher. Its install success and OS launch were
insufficient evidence of working startup. The retained failure receipt has been
corrected. Build30 reuses the verified binary, rechecks the existing certificate's
three evidence hashes and fifteen input hashes, and stamps the matching cached
generation through the canonical tool before signing. The certificate scope is
still `bounded-startup-observation`; full optimized runtime SEH is still pending.

`sign_probe.py` now rejects pending full-game packages before profile access or
App mutation using the same validator as TestFlight packaging. Standalone probes
retain their existing policy. Seven signing tests, two release-gate tests and
the input-stamp test pass; two new and seven existing release mutants are exact
KILLED. Raw receipts and failed screenshot/network transports are retained;
Xcode's native Take Screenshot supplied the successful device image.

Reproduce a future build using the existing certificate (first recheck its
evidence hashes and matching input scope; do not manufacture a passing stamp):

```sh
bash scripts/ios/build_game.sh --certificate build/ios-host-startup-observation.json
# For an already verified binary copied into a separate delivery App:
RF_GENERATED="$(/opt/homebrew/bin/python3 -I scripts/ios/build_settings.py --root "$PWD" --cache build/ios-game/CMakeCache.txt --field generated)"
/opt/homebrew/bin/python3 -I scripts/ios/stamp_game_inputs.py game/ios-input-126a build/hero-delivery30/ReFrozenIOS.app/compiled-inputs.json --generated "$RF_GENERATED" --guest-locale zh-CN --certificate build/ios-host-startup-observation.json
/opt/homebrew/bin/python3 -I scripts/ios/sign_probe.py --profile build/portrait-delivery28/ReFrozenIOS.app/embedded.mobileprovision --identity <SIGN_IDENTITY> --app build/hero-delivery30/ReFrozenIOS.app --device-udid <DEVICE_UDID> --allow-extended-virtual-addressing
/opt/homebrew/bin/python3 -I scripts/ios/verify_game_app.py build/hero-delivery30/ReFrozenIOS.app --map build/ios-game/ReFrozenIOS.linkmap --report build/hero-delivery30/link-verification.json
xcrun devicectl --timeout 180 device install app --device <DEVICE_UDID> build/hero-delivery30/ReFrozenIOS.app
xcrun devicectl --timeout 30 device process launch --device <DEVICE_UDID> org.refrozen.local.kevin.game
```

The stamp/sign commands modify that delivery copy. Keep the signed build30 as
evidence and use a fresh directory/build number for the next delivery. Ordinary
`build_game.sh` deliberately remains pending unless a certificate is supplied.
