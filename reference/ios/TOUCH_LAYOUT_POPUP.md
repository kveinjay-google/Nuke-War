# Movable controls and restored overhead commands — 2026-11-02

## Current result

VERIFIED locally: the production UIKit overlay moves and retains all 41 action
controls and seven utility controls, including settings, collapse, group tabs,
layout completion and catalogue reopening. Long-press a floating control to enter
the editor, then drag it. Drag the catalogue by its title bar; close it to reach
underlying controls and reopen it through “备选按键 / Control palette”. Changes
save automatically. The initial catalogue is centered and clears the default
visible controls. Custom overlapping positions remain the player's choice.

Positions use stable IDs and normalized safe-area centers. Complete rectangular
controls are clamped after resizing; utilities remain recoverable and are not
accepted as hideable game actions or key bindings. Original racial artwork and
game command semantics are retained.

VERIFIED: Mac runtime on the real Booty Bay map captured a selected human town
hall and worker command grid after the fix. UIKit simulator renders those exact
local captures using production popup code. This is not a complete game running
in the simulator, physical touch delivery, or a new iPad acceptance result.

## Why the command panel disappeared

OBSERVED: TownHall's global model bounds cover every animation, including large
birth/death effects. The global extent projected the highest corner to y=-0.0542;
the off-screen guard correctly rejected it. The previous input-tap anchor did not
represent the building roof.

The corrected reader follows original TFT functions `6F509260`, `6F514840`,
`6F514820`: when animation metadata permits, read the current sequence's CExtent,
with sequence index taken from the low byte at animator+0x58. Sequence stride is
0x28; min/max are +0/+0xC. Index, pointer arithmetic and finite bounds are checked.
Otherwise use the original global extent. The original world-camera function
`6F4E6C80` is observed after its body returns; original callers and function table
retain the wrapper. Eight model-box corners are transformed and projected to
find the conservative highest visible point, including camera zoom/rotation.

The panel stays above that point with approximately 0.5 cm clearance, using
264-PPI iPad / 460-PPI phone calibration and nativeScale. UIKit has no general
physical-PPI API. Insufficient top clearance hides the panel instead of placing
it over the model. Invalid/stale selections fail closed. Original 4×3 HUD pixels
and guest-owner dispatch are retained; no replacement build/production logic.

The cached generated body can be prepared idempotently with:

```sh
python3 -I scripts/ios/prepare_popup_hook.py game/generated/ios-126a-atomic
```

Fresh lifting uses `config/game.manifest`. Runtime support is patch
`patches/x86recomp/0050-native-command-popup.patch`, following the pinned patch
series; no x86recomp upgrade is involved. The patch adds the present observer,
queued owner-thread command delivery and original HUD click helper. Do not reset
the existing patched runtime merely to rerun the cached build.

## Reproduction and evidence

```sh
python3 -I tests/test_ios_command_popup.py
python3 -I tests/ios/command_popup_mutation_gate.py
python3 -I tests/test_ios_touch_controls.py
python3 -I tests/test_ios_touch_preferences_validation.py
python3 -I tests/test_ios_touch_palette.py
python3 -I tests/test_ios_touch_persistence.py
python3 -I tests/test_ios_touch_layout_ui.py \
  --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
  --language zh --fixtures build/popup-local-ui-fixtures
# Repeat the last command with --language en.
```

- `build/popup-final-test.log`: O2 ASan/UBSan production model/bridge and extracted
  runtime helper PASS. `build/popup-final-mutation.log`: 19/19 KILLED, no invalid
  or surviving mutants; scratch/source identity receipts in
  `build/command-popup-mutation/{results.tsv,identity.json}`.
- `build/movable-{controls,preferences,palette,persistence}-final.log`: focused
  native model and Foundation checks PASS. Model/persistence use O2/LTO.
- `build/movable-simulator-final-{zh,en}.log`: real UIKit simulator, 41 actions,
  seven utilities, recognizers, pan handlers, persistence after reconstruction,
  palette close/reopen/default clearance, extreme drag and 844×390 / 1180×820 /
  820×1180 internal-size safety checks PASS. Separate phone simulator was not run.
  This directly invokes gesture handlers, so does not certify physical gesture
  arbitration. `build/touch-layout-ui-A1D7923D-{zh,en}/` contains result.json and
  centered/moved/hall-popup/worker-popup screenshots. The dedicated simulator was
  shut down after testing; other projects' simulators were left untouched.
- `build/popup-final-mac-build.log`: cached Mac full program build/link PASS.
  `build/popup-hall-final.log` and `build/popup-worker-final-capture.log`: real map,
  command ROI 170×125; normalized roof respectively (0.263981,0.400292) and
  (0.469903,0.447871); the worker capture had two selected workers. External 29/28-second watchdogs terminated the runs on
  schedule (exit124 / child SIGTERM), peak35/34 threads. This is not crash-free
  complete-match acceptance. Screens: `build/popup-hall-only-shots/` and
  `build/popup-worker-final-shots/`. Original audit source stays ignored in
  `build/popup-{roof,sequence}-audit.c`; failing extent evidence remains in
  `build/popup-hall-only.log` and red→green sequence logs.
- `build/movable-ios-compile/`: three changed sources compiled using actual cached
  arm64 iPhoneOS26.5 flags, **-O2 -g -DNDEBUG, no LTO**; each command JSON and log
  retained. Mach-O objects report platform2. Only existing UIButton deprecation
  warning. Scoped commit sources additionally passed Foundation/context tests
  and iPhoneOS TouchControls compile in `build/movable-scoped-checks/`.

Mac game reproduction (create the screenshot directory first):

```sh
REFROZEN_BACKGROUND=1 REFROZEN_GUEST_LOCALE=zh-CN SDL_AUDIODRIVER=dummy \
REFROZEN_POPUP_DIAGNOSTIC=1 REFROZEN_TEST_FOCUS=follow \
REFROZEN_TEST_INPUT="$PWD/build/popup-worker-final.input" \
REFROZEN_SHOT_DIR="$PWD/build/popup-worker-final-shots" \
python3 -I scripts/ios/run_bounded.py --seconds 28 --threads 64 \
  build/macos-baseline/refrozen --game "$PWD/game/ios-input-126a" \
  -loadfile 'Maps/(2)BootyBay.w3m'
```

`REFROZEN_POPUP_DIAGNOSTIC=1` emits the first valid capture's geometry as
`ios-command-fixture` JSON. Fixtures/screenshots contain game pixels and remain
ignored/local. The source does not ship those fixtures. Without zh-CN this local
game copy displays a locale error and exits; that earlier result is not a popup
regression.

## Remaining build boundary / recovery

No iPad install, launch or control was performed for this request. The last
complete `build/ios-game/ReFrozenIOS.app` predates the latest fixes: do not hand it
out as the repaired version. Full current iOS relink is deferred because startup
disk available space was about 8.5 GiB at the checkpoint, below the user's 10 GiB
safety threshold. Do not delete user data to unblock it. After resource headroom
returns, inspect workloads and run serially:

```sh
python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 48 \
  cmake --build build/ios-game --parallel 1
python3 -I scripts/ios/verify_game_app.py build/ios-game/ReFrozenIOS.app \
  --map build/ios-game/ReFrozenIOS.linkmap \
  --report build/movable-final-link-report.json
```

No device deployment is authorized by this request. A future device test must
separately verify touch recognition, actual selected-object popup placement,
command execution and gameplay. This change adds no complete-match, cold-start
save/load or DotA acceptance evidence. Existing independent dirty map/cheat/
worker experiments are preserved and excluded from this scoped commit.


## 2026-11-02 follow-up: collapsed shortcuts and Air observation

The user subsequently authorized Air installation and reported the popup still
missing. One confirmed visibility defect is the `!collapsed` guard in
`updateCommandPopup`: collapsing fixed shortcuts also disabled selected-object
commands. The fix removes that guard while retaining the settings/editor,
hidden overlay, keyboard, inactive-app and native-modal conditions. It does
not change guest logic, generated functions or the projection/dispatch model.

Fresh focused checks: `build/popup-air-runtime/popup-final-recheck.log` PASS
(actual O2, ASan/UBSan). Production UIKit zh/en tests
`ui-targets-{zh,en}.log` PASS with real local worker/hall fixtures. Every command
has a >=44pt target, is attached within the visible window, wins window hit
testing, and forwards its correct original slot on press/release. Cancelled
presses dispatch nothing. These assertions also run with fixed controls hidden.
They exercise native UI handlers against a recorded queue boundary, not physical
touch or the full game. The real owner-thread queue/runtime helper is covered
separately by the focused production bridge test. Regression red/green and
scratch-only IOS-POPUP20 evidence is in `build/popup-visibility-mutation/` and
`build/popup-air-runtime/ui-targets-mutation.log`.

The latest successful installed Air run is identified by
`build/popup-air-runtime/install-corrected.json` and `launch-worker.json`.
It picked the actual human peasant and logged `selected=0e08b7d4 count=1`,
then four original command ROI captures. UIKit logs `visible=1` and
`frame=479.66,91.94,200,152`, with model roof at `579.66,269.93`.
The panel's bottom (243.94) clears that roof by about25.98pt. Evidence is
`last-launch.log`, extracted from the fully transferred `complete-startup.log`.
Earlier truncated transfers must not be read as absence of popup activity.
`worker.png` is a GPU screenshot: UIKit is absent by design, so it cannot prove
whether the overlay was visible. The input script's final F10 hides the popup;
do not use that paused state as a negative test. The camera/pick/ROI/UI evidence
is only for the peasant; Air building production remains unverified.

Current latest diagnostic app `build/popup-air-runtime/ReFrozenIOS.app` is
**unsigned** after a failed signing attempt. It adds a separate
`refrozen-popup-diagnostic.log` for env-controlled popup diagnostics so the1.43GiB
historical full trace need not be transferred again. Do not install that local
copy without successful strict verification. Preserve signed rollback/fixed app
`build/popup-air-fixed/ReFrozenIOS.app` (fresh strict verification PASS).

External blockers: Mac locked (CUA cannot enter Xcode Devices); codesign private
key operation denied with CSSMERR_CSP_OPERATION_AUTH_DENIED; XCTest runner timed
out enabling UI automation in `observe-now.xcresult`. One unlock/key-access
request is pending. No security bypass or unchanged test retries. Once unlocked:

1. Sign the latest diagnostic app with `scripts/ios/sign_probe.py`, explicitly
   using `build/popup-air-runtime/signing.mobileprovision`, the existing Apple
   Development identity, Air UDID and authorized EVA opt-in. Strict-verify;
   verify iPhoneOS platform/static registrars with `verify_game_app.py` and the
   matching `build/ios-game/ReFrozenIOS.linkmap`; update the same bundle.
2. Use Xcode Devices Take Screenshot if XCTest authentication remains blocked.
   Launch a fresh normal BootyBay diagnostic run and select worker; omit the
   script's final F10 while capturing the actual screen. Then select hall.
3. Verify overhead worker Build and hall production via real touch/XCTest,
   matching owner log `ios-command-popup: command slot=...` and resulting
   original HUD/game state. Test settings/keyboard/background/hidden controls
   without interpreting a delivered tap as game success.

No new complete-match, save/load or DotA acceptance is claimed. These limits
supersede the historical no-device-authorization/build-space boundary above.


### Scoped commit verification (2026-11-02, same investigation)

The exact staged `TouchControls.mm` was reconstructed from HEAD with only the
popup method changes in `build/popup-scoped-source`; unrelated cheats, worker
orders and import experiments remain outside this commit. It passes the same
zh/en UIKit fixture tests using `REFROZEN_TOUCH_SOURCE=$PWD/build/popup-scoped-source`.
The visibility mutation gate accepts that override too and kills IOS-POPUP20
against this scope, baseline0/mutant1 with the required assertion. Receipt:
`build/popup-visibility-mutation/result.json`; old full-tree evidence preserved
as `full-tree-*` alongside it. Production worktree source remains unchanged.

The staged overlay and Entry compile with the actual iPhoneOS compile-command
flags (`-O2 -g -DNDEBUG`, no LTO), producing platform2 objects. This is an object
compile check, not a new linked/signed artifact; one existing UIKit deprecated
`contentEdgeInsets` warning remains. Fresh model/production bridge/original
runtime helper tests also pass. Logs:
`build/popup-air-runtime/scoped-{zh,en,iphoneos,mutation,runtime}.log`;
exact compile commands `build/popup-scoped-source/compile-receipt.json`.

Mac remains locked on the fresh CUA check; no repeat signing or XCTest attempts
were made without changed authentication conditions. The same external unlock
request remains pending. Air visual/command acceptance is still unverified.


### Temporary command-state recovery (2026-11-02)

Confirmed production-bridge regression: once an anchored selection briefly
enters a non-normal command state or loses its CGrid during a rebuild, the old
`clear()` discards the anchor permanently. `transient-red.log` fails exactly at
`normal selection restores popup without another pick`. The fix hides the
snapshot and invalidates its pending lease/window/frame while retaining only
the selected identity and roof source. Once normal state returns, capture is
fresh; changed selection still clears the anchor. No command is dispatched
against temporary or stale state.

Fresh focused `python3 -I tests/test_ios_command_popup.py` PASS at O2 with
ASan/UBSan (`transient-precommit.log`). The existing mutation gate now kills all
21 bridge/model/helper mutants, including IOS-POPUP21 (restored state does not
recreate popup) and IOS-POPUP22 (old queued command revives after mode change).
`build/command-popup-mutation/identity.json` records unchanged normal sources
and restored scratch copies. IOS-POPUP20 is the separately passed production
UIKit visibility gate, unaffected by this bridge-only change.

Both complete targets relinked serially. iOS platform/registrar/function audit
PASS (`transient-precommit-link.json`, 94,560 functions). Mac original BootyBay
with native tap plus F10/Escape captures real selected peasants, hides during
pause, then captures again without a new pick (snapshot ids1/2 then3/4).
`transient-mac.log`, `transient-mac.input` and `transient-mac-shots/` retain
commands/output/pixels. This bounded26s run ended by watchdog, peak35threads;
not a normal exit or complete-match test. GPU screenshots do not contain UIKit.

Current full iOS output is `build/ios-game/ReFrozenIOS.app`, unsigned after
relink. The previous diagnostic app and signed fallback remain preserved.
Mac is still locked; no repeated signing/XCTest attempt was made. User unlock
and private-key authorization is pending. Physical visibility and actual
production/build command activation remain unverified. Do not install any
unsigned copy or claim the repaired bridge is already on Air.


### Overlay suspension recovery (2026-11-02)

The previous layout fixture bypassed `CommandPopup.cpp`: its no-op enable stub
retained the fixture even when the real bridge would discard the anchor. The
new `--production-bridge` mode links production TouchControls and CommandPopup;
only guest memory, clock, GPU readback and original wndproc are test boundaries.
The RED run against HEAD fails specifically at `settings close restores
production popup without repick` (`ui-suspension-red.log`). GREEN zh/en runs
pass with real settings, edit and collapse handlers, pending-click invalidation,
changed selection and explicit camera dismissal. No whole-game claim is made.

`releaseInputs` now suspends rather than dismisses. `setEnabled(false)` clears
pixels, leases, queued frame/window and capture deadline, retaining selection
identity. On resume the real presentation callback revalidates that identity;
changed/deselected objects never revive an old anchor. Explicit camera motion
still dismisses. C++ O2 ASan/UBSan RED/GREEN and22/22 mutations pass; UIKit
IOS-POPUP20 and IOS-POPUP24 are KILLED with unchanged normal sources and restored
scratch. Gate now runs both mutants, with production bridge enabled for24.

Reproduce (from repository root, serialized):

```sh
python3 -I tests/test_ios_command_popup.py
python3 -I tests/ios/command_popup_mutation_gate.py
python3 -I tests/test_ios_touch_layout_ui.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --language zh --fixtures build/popup-local-ui-fixtures --production-bridge
python3 -I tests/test_ios_touch_layout_ui.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --language en --fixtures build/popup-local-ui-fixtures --production-bridge
python3 -I tests/ios/command_popup_visibility_mutation.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/popup-local-ui-fixtures
python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 48 cmake --build build/ios-game --target ReFrozenIOS --parallel 1
python3 -I scripts/ios/verify_game_app.py build/ios-game/ReFrozenIOS.app --map build/ios-game/ReFrozenIOS.linkmap --report build/popup-air-runtime/suspension-link-report.json
```

Original real-art fixture layout/hit routing still passes zh/en (zh via the
IOS-POPUP20 baseline; en `ui-suspension-fixtures-en.log`). Exact staged popup-only
TouchControls source passes production-bridge zh/en and actual iPhoneOS O2
object compilation (`scoped-suspension-{zh,en}.log`,
`build/popup-suspension-scoped/compile-receipt.json`), excluding other dirty
features. Full integration App was rebuilt from the working tree, remains
unsigned, with a separate preserved copy/checkpoint at
`build/popup-air-suspension-fix/`; previous signed fallback is retained.

Air old process7342 still has a selected object but no RFCommandPopup:
`suspension-device-state2.log` reads selectedCount1, gameplayVisible1,
hidden/editingLayout/collapsed0, panel/popup null; no GCKeyboard. Official LLDB
was detached. The installed executable predates the latest fixes, and changed
object debug-map warnings preclude treating it as this build's runtime evidence.
Mac remains locked and signing key authorization denied previously; no identical
signing retry. Resume after unlock with
`bash build/popup-air-suspension-fix/sign-and-install.sh`, then validate actual
worker build, hall production and settings/edit/collapse recovery through real
touch and UIKit-containing captures. Those Air acceptance checks remain open.

### Physical acceptance guard (2026-11-02)

`CommandPopupAcceptanceTests/test02LiveCommands` now requires all twelve original
command buttons to be enabled, hittable and fully contained within the on-screen
panel. A hidden view's mere accessibility existence no longer passes. Each
visibility assertion retains an `XCUIScreen` screenshot; a failure additionally
retains the accessibility tree. The hidden assertion requires the panel and all
buttons to be untouchable. Command delivery and actual game outcomes still need
separate observation.

Actual iPhoneOS Swift typecheck and unsigned `build-for-testing` PASS. Latest
build evidence: `build/popup-air-runtime/acceptance-visible-grid-serial-noindex.log`
(exit0,3.86s,peak65 total build-process threads). Whole-module mode has parallel
WMO disabled and index storage disabled; without the latter this Xcode reports
`index output filenames do not match input source files`. These are test-runner
build settings, not game optimization changes. Xcode's driver still prints
`-j18`; do not describe that flag as a bounded compiler-worker configuration.
The updated test runner is unsigned and has not run on Air.

The preserved game candidate remains byte-identical (SHA256
`a9c641a714dba33958e74ae536ad5df259beb6fb1fc4ada94c23e874a2154e17`,
UUID `3428E1EA-77D2-322D-81A4-7D907094CE77`). Its recovery script now directly
audits that binary before signing and again after signing, including iOS platform,
94,560 distinct defined generated entries, game/HLE/popup symbols, allowed system
dependencies and strict signature validation. It no longer borrows the link map
from a later integration build. Receipts are
`build/popup-air-suspension-fix/candidate-{unsigned,signed}-audit.json`; the signed
receipt does not exist until signing succeeds. Mac lock/signing-key authorization
still blocks deployment; no Air fix/visual acceptance is claimed.
