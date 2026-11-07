# Selection camera follow — 2026-11-03

## Current semantics — 2026-11-04 view controls

Saved follow intent can arm before selection and survives restarts/maps. Manual
pan/joystick and the original minimap now suspend execution until another unit
pick (including the same unit) or the floating Follow action. Release does not
snap back. Settings can turn the saved switch off during exploration; the
floating Follow action resumes it. Empty/invalid selection waits; new maps reset
execution state only. Settings/background/edit/targeting gate execution, and a
guest failure latches off calls without deleting saved intent.

A 16ms polling cutoff skipped valid 15ms frames at60Hz; it is now8ms to admit
60Hz and120Hz frame intervals. Absolute requests remain exact. Buffered uses
elapsed-time exponential damping (120ms default half-life,60–300ms range).
No global optimization or system thermal policy was weakened.

The interactive overhead anchor projects immutable bind vertices through the
instance world transform, freezes initially visible geoset membership per model
identity and ignores animated skin palettes. Whole-model visibility still hides
it. Position follows CADisplayLink; pixel readback remains4Hz and position-only
snapshots share immutable pixels. These changes address animation/refresh causes
of jitter; physical Air smoothness and the real Altar of Storms are unverified.
Historical readback8–22ms spikes remain a possible separate performance limit.

Overhead commands default to3s idle hiding, with a saved bilingual setting.
Refresh captures do not extend the deadline, holding does, and repicking the
same unit starts a new activation. Detailed instructions stay on Controls Help;
gear/collapse retain12pt clearance below the upkeep bar.

Fresh evidence: build/view-follow-core-final.log (O2/LTO),
view-follow-generated.log (four actual generated bodies, controlled lower
callees), view-minimap-green.log (O2 ASan/UBSan model/bridge),
view-follow-mutations-final.log (26 exact kills),
view-popup-mutations-final2.log (36 exact kills), view-ui-mutations-final.log
(six exact UIKit kills, superseded by seven in view-ui-mutations-delivery.log), view-ui-en-final.log and view-persistence-final32.log.
The final settings exploration-off boundary has a separate RED/GREEN test and
will be included in the final delivery receipt. Earlier unchanged checks are
reused only within their original scope.

Full App: actual O2/noLTO, platform2,94560 guest functions and static HLE retained;
build/view-full-build-final.log and view-full-link-final.json. Development build10
installed in place to Air M4 <DEVICE_UDID>; the settings exploration-off fix is included.
Final artifact/evidence identity: build/view-controls-delivery10/receipt.json. Same bundle/sandbox
retained. Last launch request failed Locked; installation does not prove current
menu, gameplay or touch acceptance. No TestFlight upload in this follow-up.

Reproduce from repository root (serialize simulator runs):

```sh
python3 -I tests/test_ios_camera_follow.py
python3 -I tests/test_ios_camera_follow_generated.py
python3 -I tests/test_ios_command_popup.py
python3 -I tests/test_ios_touch_persistence.py
python3 -I tests/ios/camera_follow_mutation_gate.py
python3 -I tests/ios/command_popup_mutation_gate.py
python3 -I tests/test_ios_touch_layout_ui.py \
  --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
  --fixtures build/popup-local-ui-fixtures --language zh --production-bridge
# Repeat --language en. Bound native tests with scripts/ios/run_bounded.py.
python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 \
  bash scripts/ios/build_game.sh --certificate build/ios-host-startup-observation.json
python3 -I scripts/ios/verify_game_app.py build/ios-game/ReFrozenIOS.app \
  --map build/ios-game/ReFrozenIOS.linkmap --report build/view-full-link-final.json
```

HUD hiding/detached minimap remains unimplemented; see VIEW_CONTROLS_PLAN.md.
Existing optimized SEH/save-load/full-match gates remain open.

## Historical implementation and observations

VERIFIED host implementation: optional Follow control, editable race-themed action, bilingual settings, Absolute and Buffered modes. Group center is the arithmetic mean; empty/invalid selection disables; targeting/settings/background suspend; manual pan/joystick unlock; pinch retains lock. Default off. Buffered half-life 120 ms (60–300 ms), exponential frame-independent response, bounded elapsed and teleport snap. Suspending without a guest poll invalidates elapsed time too.

Research: Riot’s [official development article](https://www.leagueoflegends.com/en-us/news/dev/dev-wasd-controls-are-on-the-way/) and [input FAQ](https://support.riotgames.com/en-us/league-of-legends/gameplay/league-of-legends-keyboard-wasd-input-faq) describe Dynamic Locked Camera and adjustable speed. They do not publish interpolation code or establish the requested Absolute/Buffered labels. Our two options implement the requested behavior; no exact Riot-algorithm claim.

Pinned game.dll SHA256 `6d21bd9a0f9fbc8446f455c9e89ac994fed68174426fe608fcb9baefd4dec53c`.
Original JASS registration maps SetCameraPosition to 6F3B45D0 (registration 6F3D8C92/97), GetCameraTargetPositionX to 6F3B4D00 (6F3D8F62/67), Y to 6F3B4D30 (6F3D8F76/7B). Setter takes two float pointers, cdecl plain ret. Getters return float bits in EAX. Unit vtable 6F931934 +B8 gives component +164; coordinate function 6F4743A0 takes output-vector pointer and ret4. Owner-pump CallGuest restores ESP for both calling conventions. Complete Ctx and three scratch words are restored; no guest calls on UIKit.

Commands (repository root):
```sh
python3 -I tests/test_ios_camera_follow.py
python3 -I tests/test_ios_camera_follow_generated.py
python3 -I tests/ios/camera_follow_mutation_gate.py
python3 -I tests/test_ios_touch_preferences_validation.py
python3 -I tests/test_ios_touch_game_queue.py
python3 -I tests/test_ios_touch_layout_ui.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/popup-local-ui-fixtures --language zh
# Repeat with --language en.
python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 bash scripts/ios/build_game.sh
python3 -I scripts/ios/verify_game_app.py build/ios-game/ReFrozenIOS.app --map build/ios-game/ReFrozenIOS.linkmap --report build/camera-follow-link.json
```

VERIFIED: bridge/model O2+LTO; four actual generated coordinate/camera bodies O2+LTO (controlled lower callees, not live runtime); 17/17 intended scratch mutant kills and restored identities; Chinese/English actual UIKit PASS. Logs `build/camera-follow-{generated,mutation,preferences,queue,ui-zh,ui-en,full-build,link}.log`; mutation TSV/identity in build/camera-follow-mutation. UI screenshot follow-settings.png in dedicated simulator output. Existing camera mutation 8/8 preserved in camera-follow-camera-regression.log.

VERIFIED: full App compiled and linked, iPhoneOS platform2, 94,560 generated functions and HLE retained. CameraFollow/TouchControls and generated game compile commands are O2, no LTO. Follow pump symbols present in final Mach-O.
UNVERIFIED: this feature is not signed/installed/launched on Air. Latest observe-only XCTest was blocked by device lock, timed out at 85 seconds (peak24 threads), `build/camera-follow-observe.log`; no input test ran. Prior game/gesture device evidence does not prove new follow behavior. Knowledge-base INDEX/checklist unavailable at the expected sibling path; no invented evidence.


## Complete Mac game observation (same source, no physical device)

OBSERVED: `build/camera-follow-complete` loaded the unchanged normal BootyBay
save SHA256 `8df35a7a7eea807677e1cff62337f3fad08f55a64bab3ae36b996fded6f20e8e`.
Normal taps moved the living hero. The production follow owner pump called the
original camera setter; a test-only observer then called the original X/Y getters.
`camera.jsonl` contains 159 samples (92 Absolute, 67 Buffered), SHA256
`a540d5472287b3c80457b75df91e0aa9cf0b521516101d811a1be8eeb870ea3c`.
`assessment.json` calculates the following without changing guest state:

- Absolute: selection moved 461.43 X and 63.04 Y world units. Requested position
  equals selection center; original actual camera/request distance peaked at
  8.003 world units and reached zero when stationary.
- Buffered: selection moved 459.49 X and 66.48 Y world units. Actual/selection
  lag peaked at 60.261; actual/request distance peaked at 6.496. Final actual,
  requested and selection positions all equal (-7918.06, 1938.74).

This observes the original engine's own remaining camera dynamics. It does not
claim instantaneous actual-camera equality during movement, nor a physical iOS
acceptance result. Screenshots before/absolute-moving/buffered-moving/unlocked,
input and command scripts, compile samples and a cleaned process receipt are
retained there. Bounded run: 72 seconds, intentional diagnostic termination,
not match completion. Full generated functions use actual `-O2`, no LTO.
Diagnostic binary SHA256
`e957656a39184c774bbd1f78fe693e51663195791c863321270fc701d57fc78d`.

Rebuild the separate observer (does not launch or discover a device):

```sh
python3 -I scripts/ios/run_bounded.py --seconds 300 --threads 32 \
  python3 -I tests/build_inventory_live.py --background-command-adapter \
  --ios-touch-coordinates --camera-follow-observer
python3 -I scripts/ios/run_bounded.py --seconds 90 --threads 48 \
  python3 -I build/camera-follow-complete/run.py
```

The opt-in producer accepts `follow absolute TAG`, `follow buffered TAG` and
`follow off TAG`; these change public host settings only. All original game
calls stay on the production owner pump. Read-only getter receipts are enabled
only in the separate copied diagnostic translation unit, never the App.


## Complete Mac two-unit group observation, 2026-11-03

OBSERVED: original Shift+native tap added one peasant to a living selected
Archmage. Inspected `group-selected.png`, `group-absolute.png` and
`group-buffered.png` show the original two portrait cells and selection circles;
normal ground orders moved the group. Production follow plus original getters
recorded113 Absolute and92 Buffered samples in `build/camera-follow-group/`.
Selection center traveled433.49/443.55 world units respectively; all Absolute
requests equal the computed selection center. Both modes reached equality of
actual/requested/selection positions when stationary.

The maximum actual-selection lag was225.29 Absolute (including initial
recenter) and34.53 Buffered. This is an observed engine response, not a claim
that the actual camera always snaps instantly. Arithmetic-mean correctness is
independently covered by the existing model tests; this observer records the
production computed center and original camera, not separate per-unit getters.
`assessment.json` binds the scripts,205 getter records, screenshots, cleanup
and metrics by hash. Same diagnostic binary/three production-source hashes
still match the earlier observer receipt.75s internal/90s external48-thread
bounds, peak38, cleaned=true; intentional SIGTERM after the diagnostic deadline,
not normal application exit or match acceptance. No production or App change, no physical-device access.
