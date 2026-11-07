# Original portrait repositioning — build28

Long-hold an original hero or idle-worker portrait for 550ms, drag, release to
save. Short taps remain original left selection even in right-command mode.
Seven hero slots and the worker control persist independently as normalized
centers. Recommended layout clears these targets. Both bottom-HUD modes use
the original controls and retain their original art, counters and health bars.

## Implementation

The pinned TFT constructor at 6F2FF624/652 assigns CHeroBar to UI+3dc;
6F369345 initializes seven one-column grid descriptors at +154. CPeonBar is
UI+3e0 (6F2FF68F/6BF). CSimpleFrame owns its layout at +0 and rectangle
+44..50, unlike the embedded CFrame layout used by the lower HUD. Original
bytes/disassembly remain ignored in build/hud-portraits*-disasm.local.txt and
build/portrait-drag/{anchors,extract,more}.log.

PortraitLayout samples bounded visible objects on the guest graphics owner.
UIKit receives a copied snapshot with 750ms expiry and publishes only target
centers. Before the original world-render entry, the owner calls original
ClearAllPoints 6F606160 and SetPoint 6F606770, restoring the entire guest Ctx
on normal return and C++ exceptions. No guest pointers are read/written on
UIKit, no game instructions/function tables are regenerated, and no replacement
portrait is composited. The hidden-HUD native world expansion remains intact.

Hold slop is 12 UIKit points; movement before recognition cancels. A second
finger, lifecycle cancellation, changed/hidden native object or inactive overlay
cannot emit a delayed selection/world command. Cancel restores the previous
target. Placement includes the whole frame, screen safe margins and clearance
below the resource strip; current detached minimap is excluded at both drop
and saved-position restore. If no legal center exists, placement is rejected.

## Verification and limits

VERIFIED: final O2/sanitized sampler/native-anchor boundary, production ObjC++
gesture/mapping/persistence methods, preference validation, HUD composition,
viewport and hidden-HUD input: six focused tests. Final gates kill 23 portrait,
18 HUD and 13 viewport exact mutants; each receipt checks production/scratch
SHA identities. The final bilingual simulator fixture runs production UIKit,
the actual hold timer, saved-overlay recreation, worker access with hidden HUD,
cancellation, reset and detached-map exclusion. Touch objects are synthesized;
this is not OS physical-touch delivery or iPad game acceptance.

OBSERVED: actual Mac game renders moved original worker and hero portraits;
clicking the moved hero after F8 selects Archmage again. Local evidence:
worker-native.png, worker-hit.png, hero-native.png, worker-before-hero-hit.png,
hero-after-switch.png and matching runtime/command files in build/portrait-drag.
Geometry log stabilizes around requested centers (.45,.30) and (.40,.30).
Runs intentionally stop at their external duration limits (34/35 peak threads),
not natural game completion. The final map-avoidance follow-up is verified by
native-owner and UIKit tests; final Mac O2 executable is relinked, not rerun.

VERIFIED: final full iPhoneOS App rebuilt using the existing cache, two jobs,
23 peak build threads, O2/noLTO. Static HLE, generated table and 94560 guest
functions retained; final Mach-O platform2, system-only dependencies and strict
development signature pass. Unrelated deprecation/duplicate-library warnings
remain in the build log. Signed artifact and source hashes live in
build/portrait-delivery28/receipt.json.

UNVERIFIED: physical device drag, new device GPU/input/pacing, complete optimized
signal/SEH, cold save/load, ordinary and specified DotA full matches. No install,
uninstall, resource deletion or TestFlight upload this phase. Air remains26.

Invalid attempts are preserved: mutant-map-restore unused-variable compilation
failure is not counted as a kill; a self-copying simulator-fixture invocation
failed before launch. Corrected final runs passed with separate fixture input.

## Reproduce

```sh
/opt/homebrew/bin/python3 -I tests/test_ios_portrait_layout.py
/opt/homebrew/bin/python3 -I tests/test_ios_portrait_gestures.py
/opt/homebrew/bin/python3 -I tests/test_ios_touch_preferences_validation.py
/opt/homebrew/bin/python3 -I tests/ios/portrait_mutation_gate.py
/opt/homebrew/bin/python3 -I tests/ios/hud_presentation_mutation_gate.py
/opt/homebrew/bin/python3 -I tests/ios/native_viewport_mutation_gate.py
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 180 --threads 32 \
  /opt/homebrew/bin/python3 -I tests/test_ios_touch_layout_ui.py \
  --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
  --fixtures build/portrait-drag/fixtures --production-bridge --portraits --language zh
# Repeat serially with --language en. Fixtures must be distinct from output app.
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 \
  cmake --build build/ios-game --target ReFrozenIOS --parallel 2
/opt/homebrew/bin/python3 -I scripts/ios/verify_game_app.py \
  build/portrait-delivery28/ReFrozenIOS.app --map build/ios-game/ReFrozenIOS.linkmap \
  --report build/portrait-delivery28/link-verification.json
```

Mac diagnostics accept REFROZEN_PORTRAIT_TEST=slot,x,y only in the Mac build;
the iOS build excludes that environment path. Actual launch command/environment
is saved in the worker-hit-command.json and hero-switch-command.json files.
The build28 copy retains the exact existing Air development profile and bundle.
Signing used scripts/ios/sign_probe.py with that profile, explicit Air UDID,
existing Apple Development identity and authorized extended-VA opt-in. No new
entitlement or signing capability was obtained.
