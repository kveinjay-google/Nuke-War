# Inventory, text entry and hardware controls — 2026-11-03

Latest user scope: test on Mac and the dedicated iOS Simulator. Do not discover,
control or install on physical devices while the user is using the iPad.

## Player operations

- Tap an occupied original inventory slot, then tap ground to drop. This uses
  the original right-slot targeting cursor followed by the original left target.
- Hold an occupied slot for 550 ms, then drag into the game world and release
  to perform the same transaction. Early movement, additional fingers, settings,
  editing, backgrounding and stale identities cancel without using the item.
- Original item use remains on the six virtual **Use** buttons in the Items tab.
  Physical mouse/keyboard paths remain unchanged.
- Drop onto a shop to request a sale. Original TFT checks shop eligibility,
  distance, item restrictions and price. A queued request alone is not a sale.
- **Input** opens a native bilingual chat editor directly. Send enters the original
  chat path; Cancel closes it unsent. See [CHAT_INPUT.md](CHAT_INPUT.md) for the
  original127-byte limit and current verification.
- A detected keyboard **or** mouse hides virtual buttons, tabs and the overhead
  command popup by default. Settings and direct finger game input remain usable.
  The bilingual settings switch explicitly restores controls with hardware.

## Runtime boundary

`InventoryTouchModel.h` samples six original CInventoryBar frames and item
references; independent expectations come from pinned TFT disassembly (local
`build/inventory-{original,layout}-evidence.log`,
`build/inventory-world-{evidence,layout-evidence,coordinate-evidence}.log`).
The world frame is CGameUI+0x3bc; +0x3fc is the chat edit bar and is never used
as inventory world geometry. Original slot order is 7/8,4/5,1/2.

`CommandPopup.cpp` reads on the guest presentation owner, publishes copied
snapshots at most every 100 ms, leases them for at most 750 ms, and accepts a
single pending transaction. Dispatch rechecks selection/item generations,
layout, window, dimensions and age. Commands go through the existing
`ClickNativeCommand` helper. The optional target is sent only when the original
right-slot handler actually enters targeting mode. There are no inventory,
gold, unit or map-state writes and no success stubs.

`TouchControls.mm` claims only occupied inventory-origin finger sequences.
Coordinates use the actual presentation rectangle; bars and HUD targets cannot
become drag-drop destinations. Physical input is left to SDL 3.4.18.

## Reproduction and evidence

From the repository root, run serially under the existing resource limits:

```sh
python3 -I tests/test_ios_inventory_touch.py
python3 -I tests/test_ios_command_popup.py
python3 -I tests/test_ios_keyboard_chain.py
python3 -I tests/test_ios_touch_chain.py
python3 -I tests/test_ios_touch_controls.py
python3 -I tests/test_ios_touch_preferences_validation.py
python3 -I scripts/ios/run_bounded.py --seconds 300 --threads 32 \
  python3 -I tests/ios/inventory_touch_mutation_gate.py
```

VERIFIED: 12 focused regressions exit0 in `build/inventory-final-checks/results.json`;
fresh continuation checks in `build/inventory-continuation/results.json`.
O2/LTO model and production bridge plus ASan/UBSan checks are separate from full
runtime gameplay. Pinned SDL keyboard test covers Return, Ctrl/group chords,
Shift, F1, arrows, repeat flags, DirectInput and releases; mouse chain has its
own SDL queue fixture. Neither proves physical Bluetooth delivery.

VERIFIED: actual production UIKit and bridge pass in Chinese and English on
simulator `A1D7923D-1C84-4CA6-8556-8CEECB5BF034`. Fixtures cover inventory
finger tap/drag/cancel, hardware visibility override and Settings retention,
and Input Return edges. Raw logs `build/inventory-final-review/{ui-zh,ui-en,
input-ui-zh,input-ui-en}.log`. Game memory/callees are fixtures; this is not a
full simulator game or an on-screen iOS keyboard acceptance test.

VERIFIED: 22 model/bridge/hardware mutants and three UIKit mutants are intended
KILLED, with unchanged production and restored scratch receipts. Details in
`../TEST_COVERAGE.md`.

VERIFIED: full iPhoneOS App compiled/linked at actual O2 without LTO;
iPhoneOS26.5/Apple Clang21.0.0; Mach-O platform2, 94,560 generated functions
and required HLE retained. `build/inventory-final-review/final-link.{log,json}`.
Signed local candidate: `build/inventory-local-candidate/ReFrozenIOS.app`,
strict signature verified; SHA256
`79a26d6e40d48ebea96299182297bd517ef2577df123c52d006f970f76d24ef2`,
arm64 UUID `AA98998F-F4EE-3A54-9079-B5F01EBD6D1F`.
Source hashes/compile samples: `build/inventory-continuation/candidate-receipt.json`.
**Not installed or tested on a physical device in this phase.** Local App
contains locally generated code and must remain ignored/local.

Mac-only live producer build (uses existing complete-game link cache):

```sh
python3 -I scripts/ios/run_bounded.py --seconds 120 --threads 32 \
  python3 -I tests/build_inventory_live.py
```

`tests/ios/inventory_live_driver.cpp` is linked only to the diagnostic executable,
never the App. Both opt-in environment paths must be supplied; commands are
`sample TAG`, `drop SLOT TAG`, `drag SLOT NORMALIZED_X NORMALIZED_Y TAG`.
It reads copied snapshots and calls the production command queue. Run under an
external watchdog with isolated XDG_DATA_HOME and normal game input, as shown
in `build/inventory-peaceful/run.py`. Receipts prove enqueue only; screenshots
and actual inventory/gold changes are required for gameplay acceptance.

OBSERVED: living selected Archmage with original Town Portal in slot0 correctly
reads six frames and item generation (`build/inventory-mac-hero-safe/reader.log`).
Previous contested save tests are inconclusive: hero died before drop dispatch
(`build/inventory-live-drop/transactions.jsonl` and screenshots); earlier altar
snapshots were correctly rejected, not missing-inventory defects. Their owned
processes were terminated/reaped and cleanup receipts retained.

Current fresh normal BootyBay run: `build/inventory-peaceful/`; normal altar,
hero training and gathering, no cheats or guest-state changes. Drop/pickup/use
acceptance is being recorded separately below. BootyBay has a Laboratory,
**no Goblin Merchant**. Neutral shop tests require another normal map such as
TurtleRock; read-only map placement facts are local in
`build/inventory-continuation/{shop,turtlerock}-map-facts.json`.

UNVERIFIED: live neutral-shop purchase/sale and too-far/refused cases, physical
Bluetooth input, physical iOS inventory gestures/native keyboard, and complete
ordinary/DotA matches. Existing old-version pickup evidence remains separately
scoped in `ITEM_PICKUP.md`; it does not certify this new drag/drop path.

## Latest continuation: real target confirmation and round trip

Root cause (OBSERVED): TFT changes from inventory right-click into its target
controller during a subsequent update. Calling a second HUD helper immediately
does not complete a world target. A same-pump SDL down/up pair also disappears
before TFT polls held input. The original target constructor/vtable is checked
at UI+0x210; the active controller is UI+0x1b4 and normal controller UI+0x214.
Only the exact original target controller can complete the deferred transaction.

Patch `0059-native-target-tap.patch` adds a single value-only SDL queue envelope.
The SDL pump sends motion, waits at least 40 ms before left-down, and releases at
120 ms. One bounded main-thread transaction owns both edges. Resize, focus loss,
physical buttons, suspension/cancel epoch, invalid coordinates or expiry abort
the transaction and balance an already-owned press. No timer thread, guest
state mutation or fake successful command is used. The existing isolated
BACKGROUND test adapter permits this envelope in its separate diagnostic dylib;
production BACKGROUND input isolation remains intact.

VERIFIED on the complete Mac game: `build/inventory-roundtrip-keypad/` contains
the original normal-match save receipt, original input script, command samples
and raw BMPs. Visually reviewed `dropped.png` shows the scroll on the ground and
empty slot0 with the Archmage alive at 450HP; `picked.png` shows the scroll back
in slot0; `used.png` shows the original Town Portal effect and empty inventory.
The Use action was original Keypad7, not an inventory write. The external
watchdog ended the diagnostic after 78 seconds; this is no full-match result.
An earlier delayed pickup ran after the hero died and is explicitly excluded
(`build/inventory-paced-live/assessment.txt`).

VERIFIED: final zh/en actual UIKit with production bridge, updated target-mode
fixture and Return Input edges pass in
`build/inventory-continuation/keypad-ui-{zh,en}.log`. The simulator runs the
production overlay against controlled game memory; the full game round trip
runs on Mac. Neither is physical iOS gameplay or Bluetooth acceptance.

VERIFIED: final full App `build/inventory-current-candidate/ReFrozenIOS.app`
is compiled, linked and locally signed, not installed. Binary SHA256
`bfd6b4d5322b51219219c8085dbf72a418c913caa8490c0c9cac07b04e73411f`.
Current source hashes and actual O2/no-LTO compile commands are captured in
`build/inventory-continuation/current-candidate-receipt.json`; strict signature
log is beside the App. `current-link.json` retains iPhoneOS platform2, 94,560
generated functions and HLE objects. The previous local candidate predates the
paced target repair and is retained for rollback, not the current artifact.

All 59 patches replay from the fixed x86recomp base and match all 69 affected
local files (`build/inventory-continuation/patch59-replay.json`). No pinned
dependency, generated source or target installation prefix was upgraded.


## Reviewed candidate and actual complete-game recheck

Latest artifact is `build/inventory-reviewed-candidate/ReFrozenIOS.app`, SHA256
`1c4c3fb4111ea04c3aa3df5047283a42576237a57903c9bc65be77efd7c0e754`.
`review-{full-build,link,sign,sign-verify}.log` and
`review-candidate-receipt.json` in `build/inventory-continuation` record actual
O2/no-LTO, iPhoneOS platform2, 94,560 generated functions/HLE and strict signature.
It has not been installed this phase. All 59 patches replay and match 69 files
(`review-patch59-replay.json`); fixed x86recomp/SDL versions are unchanged.

Review corrected source-vs-window coordinate mapping with production FitRect,
added original item/controller/lease validation immediately before the paced
press, and made keyboard/text/cancel events invalidate queued envelopes as well
as active transactions. The value-only SDL payload preserves SDL's timestamp
header; no token is encoded in a timestamp that SDL may fill automatically.
39/39 intended mutation kills and clean identity receipts supersede prior counts.
Off-center targets in actual UIKit/production bridge pass Chinese/English,
pillarbox/letterbox and Retina (`review-fitted-ui-{zh,en}.log`).

Complete-game recheck: `build/inventory-complete-snapshot/{run.py,receipt.json,
transactions.jsonl,assessment.json,shots/}`. The original normal BootyBay save
SHA256 is `8df35a7a7eea807677e1cff62337f3fad08f55a64bab3ae36b996fded6f20e8e`.
Diagnostic executable SHA256
`c29a38e38c8797274a1f71899cd468f22fc46604e0343b1828fc74694e938729`.
The selected Archmage remains alive at 450HP: after-drop is a valid six-empty-slot
snapshot, after-pickup has the exact original item type/reference/generation,
and after original Keypad7 use is valid/empty with the portal effect visible.
No inventory, unit, gold or victory state writes occurred. The bounded 78-second
run was terminated/reaped after captures; it is not a complete match.

The earlier tool searched only occupied slots, so snapshot_valid=false after
drop did not mean the inventory was invalid or targeting was still active.
Only the test-only adapted copy now exposes complete copied snapshots, including
empty slots. Production code/cache/App is unchanged by this diagnostic change.
Real Bluetooth and system keyboard remain unverified; no physical device was
queried or controlled. Neutral/racial shop transactions remain separately gated.

## Complete Mac racial-shop transactions — 2026-11-03

OBSERVED: `build/inventory-trade-adaptive/` contains normal BootyBay menu,
construction, mining, altar/Archmage training, purchase and sale screenshots.
The first shop cell advertises a 100-gold Scroll of Regeneration; purchasing
it adds `sreg` to previously empty inventory slot1. The production inventory
queue then right-clicks the original Town Portal slot and targets the Arcane
Vault. `transactions.jsonl` proves slot0 `stwp` becomes empty while slot1
`sreg` retains the same reference/generation. Visually inspected sale-start
and sale-result captures show 3910 → 4115 gold; this 205 difference includes
concurrent normal mining and is not claimed as the isolated sale price.
`assessment.json` asserts inventory identities and hashes the input/captures.

The separate diagnostic uses the existing production O2 game/runtime cache;
binary SHA256 `bcd0d13234589fd25e4b2e7f38375bf0b4e938fcbdd409a7229b5a2020e0be8b`.
Map SHA256 `3180a12a1df1cbacc3c11da9260e35fff2a3fe53314f63155e5f0735b2408b9e`.
Run: `python3 -I scripts/ios/run_bounded.py --seconds 615 --threads 48
python3 -I build/inventory-trade-adaptive/run.py` (one shell command).
External watchdog observed peak37 threads; internal600s timeout terminated and
reaped the owned process, `receipt.json` cleaned=true. No game state, gold,
inventory or victory writes or cheats. The normal menu closes the opponent;
its automatic no-opponent victory is **not complete-match acceptance**.
This is a Mac racial-shop result; neutral shops/refusal/distance and physical
UIKit/keyboard/Bluetooth acceptance remain separate pending tests.

Earlier `inventory-solo-trade` failed building placement: screenshots show
Cantplace and its reused screen position overlapping the town hall in that
viewport. Corrected placement subsequently began construction. This is not
evidence for a product input repair; no production input change was made.


## Native text prompt and neutral-shop continuation — 2026-11-03

VERIFIED at the UIKit fixture boundary: Chinese/English production
`ShowGameText` passes at O2, including NukeHour, focus, validation and no early
commit. Three exact mutation kills and source identity records are described
in TEST_COVERAGE.md. Reproduce on the dedicated simulator:

```sh
python3 -I scripts/ios/run_bounded.py --seconds 150 --threads 32 \
  python3 -I tests/test_ios_touch_layout_ui.py \
  --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
  --fixtures build/popup-local-ui-fixtures --language zh --text-prompt
python3 -I scripts/ios/run_bounded.py --seconds 150 --threads 32 \
  python3 -I tests/ios/touch_text_uikit_mutation_gate.py \
  --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
  --fixtures build/popup-local-ui-fixtures
```

Use `--language en` for English. This is a native focused-field test, not proof
of visible system keyboard, Done/Cancel interaction or physical Bluetooth.

BLOCKED (local scenario, not whole project): neutral-shop normal-input
acceptance has not observed a transaction. `build/inventory-neutral-shield`
ended at 900s near merchant trees. `build/inventory-neutral-precise` ended at
650s; inspected merchant-exact.png shows a living shielded Paladin650HP at the
southern merchant. Subsequent shop click did not show its panel; later portrait
was gray/hero absent. Shield expiry/death and click position remain hypotheses,
not established product defects. `build/inventory-neutral-scripted` ended at
310s after its spawn guard rejected an east-central spawn for the fixed SE
route; this is not a trade failure. All receipts cleaned=true; all owned game
processes are gone. Earlier racial-shop purchase/sale remains valid.

Next useful neutral attempt requires spawn-adaptive normal routing, immediate
shop selection/purchase/sale within the original shield duration, and copied
inventory plus screenshots. Do not rerun an unchanged fixed route or alter
inventory/gold/victory. This local block affects neutral-shop claims only;
UIKit, keyboard/input and runtime work may continue independently.


## Native editor Done/Cancel interaction — simulator, 2026-11-03

VERIFIED: actual production `ShowGameText` compiled with `-O2`, no LTO, in the
isolated UIKit fixture. Public XCTest typed `Hero`, tapped Cancel, reopened,
typed `Hero` and tapped Done, then reopened and tapped Cancel. Copied-session
commits were exactly `NukeHour→NukeHour`, `NukeHour→Hero`, `Hero→Hero` in Chinese
and English. Final logs: `build/text-actions-final-{zh,en}.log`; per-language
`result.json`, `text-events.json`, exact compile argv and source hashes are in
`build/touch-layout-ui-A1D7923D-{zh,en}-text-actions/`. App thread peaks were
30/10; external runner peaks20, exits0. NativeTextActions xcresults/attachments
are retained under `build/touch-text-actions-runner/`. The Chinese final capture
shows the system software keyboard and XCTest records visible=true. This is a
simulator observation, not physical keyboard/Bluetooth acceptance.

XCTest synthesizes a virtual hardware keyboard. An explicit test-only
`GCKeyboard.coalescedKeyboard` boundary returns nil in this editor-only fixture;
the shipped App's keyboard detection/policy is unchanged. Original failed
attempts and open/commit diagnostic events remain local. No production source
was changed to force an editor over a real hardware keyboard.

The isolated interaction mutation gate precisely killed TEXT-UI-DONE (submitting
old value instead of edited text) and TEXT-UI-CANCEL (submitting BAD on cancel).
`build/touch-text-uikit-interaction-mutation/{results,identity}.json` records
2/2 expected assertion failures and all50 production/scratch files unchanged
or restored. Existing NAME/VALIDATE/FOCUS gate remains valid. Four fresh bounded
host regressions (session, encoding, actual guest wrappers, pinned SDL WM_CHAR)
all exit0 in `build/text-actions-checkpoint/results.json`.

```sh
python3 -I scripts/ios/run_bounded.py --seconds 250 --threads 160 \
 python3 -I tests/test_ios_touch_layout_ui.py \
 --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
 --fixtures build/popup-local-ui-fixtures --language zh --text-interaction
# Repeat --language en. Dedicated simulator only; no physical discovery.
python3 -I scripts/ios/run_bounded.py --seconds 600 --threads 160 \
 python3 -I tests/ios/touch_text_uikit_mutation_gate.py \
 --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
 --fixtures build/popup-local-ui-fixtures --interaction
```

The thread ceiling includes Xcode/XCTest orchestration, not a game worker pool.
Build jobs2, one XCTest worker, App ceiling32. Full iPhoneOS runtime/App and
complete-game/physical acceptance are not implied by this isolated fixture.


## Production hardware refresh — dedicated simulator, 2026-11-03

VERIFIED at the UIKit/production-refresh boundary only: `--production-bridge
--hardware-refresh` exercises actual `Refresh()` at `-O2`, no LTO. Test-only
GameController class-method boundaries model keyboard, mouse, both, then none;
SDL window and read-only map-present values are isolated stubs. No game runtime
or physical Bluetooth is claimed. Both languages pass; screenshots retain only
the clickable settings gear with hardware, restoring touch shortcuts on detach.
Every transition releases held Ctrl exactly once; explicit show-with-hardware,
finger surface, collapse control, map exit are checked. All swizzled methods
are restored in finally. Production sources and shipped hardware policy unchanged.

`build/hardware-refresh-zh.log` (App peak28),
`build/hardware-refresh-en-final.log` (App peak7), and fresh ordinary production
bridge `build/hardware-regression-layout-zh.log` (App peak9) all exit0.
Five isolated faults are precisely KILLED in
`build/touch-hardware-uikit-mutation/{results,identity}.json`: keyboard ignored,
mouse ignored, transition omits key release, overlay hides settings with hardware,
and finger gesture disabled with hardware. Source identities unchanged/restored.
External mutation runner peak16 threads, exit0; simulator App ceiling32.

```sh
python3 -I scripts/ios/run_bounded.py --seconds 100 --threads 32 \
 python3 -I tests/test_ios_touch_layout_ui.py \
 --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
 --fixtures build/popup-local-ui-fixtures --language en \
 --production-bridge --hardware-refresh
python3 -I scripts/ios/run_bounded.py --seconds 450 --threads 32 \
 python3 -I tests/ios/touch_hardware_uikit_mutation_gate.py \
 --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
 --fixtures build/popup-local-ui-fixtures
```

## Complete Mac neutral-shop transactions — 2026-11-03

OBSERVED: `build/inventory-neutral-autoplay-v3/` reached Turtle Rock's southern
Goblin Merchant using normal mining, altar construction, Paladin training,
Divine Shield and movement. Its original merchant panel was opened; purchasing
Boots of Speed adds `bspd` to empty slot1 while `stwp` slot0 is unchanged.
Production `queueInventory` then targets the shop with slot0: the portal is
removed while boots retain their exact reference/generation. Inspected captures
show the original floating +175 and gold1260→1445; the185 difference includes
normal mining and is not the isolated sale price. No gold/item/victory writes,
cheats, physical devices or App installation were used.

Binary SHA256 `bcd0d13234589fd25e4b2e7f38375bf0b4e938fcbdd409a7229b5a2020e0be8b`;
map SHA256 `aad17787ba2490e49ea1cc264ae41e7a34962299c50c2750c4cb6088c788f004`.
`assessment.json` records screenshots, copied six-slot receipts and15 artifact
hashes. The process ended at its520s diagnostic deadline, was reaped, and the
external540s/48-thread watchdog reports exit0, peak38 threads. This timeout is
intentional diagnostic termination, **not normal match completion**. The
normal menu closed the opponent, so its automatic victory cannot count either.

New offline evidence checker and its seven negative/positive tests:

```sh
python3 -I tests/test_neutral_shop_evidence.py
python3 -I tests/ios/check_neutral_shop_evidence.py \
 build/inventory-neutral-autoplay-v3
```

Both exit0. Checker proves recorded identity transitions, hash consistency and
recorded cleanup only; it explicitly does not certify visual, physical or match
acceptance. `recorded-input.txt` materializes97 consumed player commands at the
original game-clock times. Original `run.py`, adaptive spawn facts, initial
`input.txt`, append-only `follow.txt` and production-queue `commands.txt` remain
local. Replay needs a fresh isolated profile/output and the same inspected spawn;
it is not a deterministic RNG replay. Do not overwrite these evidence directories.

Root-cause evidence for earlier inconclusive attempts: `pointer` plus `click`
under this Mac relative/clipped mode left the original UI cursor at(.114,.109),
so it kept clicking the minimap. Actual native-touch motion updated the cursor
and original picking identified `ngme`; no production repair was justified.
v1/v2 cleanup receipts and `local-continuation-20261103/neutral-v2-assessment.json`
preserve those failed hypotheses separately.

UNVERIFIED: far-shop refusal/distance semantics. The far capture retained the
hero command grid, so clicking it did not attempt a merchant purchase; identical
inventory cannot prove refusal. A future test must keep a scout in normal vision
of the merchant and verify the merchant panel before testing an out-of-range
hero. The appended F6 was after timeout and never consumed; no save was created.
This narrows the old local BLOCKED scope to refusal/distance only; purchase/sale
now have evidence. Real Bluetooth, current-feature physical iOS acceptance,
ordinary/DotA complete matches and whole-game optimized SEH remain separate gates.

Production App/source unchanged: freshly rechecked59 source hashes, candidate
binary SHA256 `1c4c3fb4111ea04c3aa3df5047283a42576237a57903c9bc65be77efd7c0e754`,
and strict signature all match in
`build/local-continuation-20261103/candidate-identity.json`. Candidate remains
`build/inventory-reviewed-candidate/ReFrozenIOS.app`, not installed this phase.


## Shop distance refusal — complete Mac game, 2026-11-03

OBSERVED: `build/inventory-distance-solo-v2/` built a normal Human altar and
Arcane Vault, trained a living Archmage, moved him away by normal minimap
command, then selected the still-visible own shop. `far-shop-panel.png` shows
the actual merchant item grid. Clicking its recovery-scroll cell (640,490)
produced the original yellow message **“一个有效的支持目标必须在附近。”** in
`far-shop-click.png`. Both captures were visually inspected. This addresses
the earlier fog-of-war ambiguity; no purchase/item/gold logic was changed.

The binary is the same separate Mac diagnostic identified above, SHA256
`bcd0d13234589fd25e4b2e7f38375bf0b4e938fcbdd409a7229b5a2020e0be8b`;
Booty Bay map SHA256
`3180a12a1df1cbacc3c11da9260e35fff2a3fe53314f63155e5f0735b2408b9e`.
`assessment.json` binds 13 evidence artifacts and the exact visually observed
message. The bounded run ended at480s, peak37threads, cleaned=true; its planned
near-return suffix was not completed and no F6 save was created. Do not infer
an inventory delta, a successful same-run return purchase or save acceptance.
Existing independent near purchase/sale evidence remains valid.

The preceding `inventory-distance-racial` old-save attempt restored a scene
without a living hero; its assessment is INCONCLUSIVE, not a shop regression.
Two invalid building sites in v2 are retained; actual scaffold/cost and living
hero were checked before the merchant test. No cheats, guest state writes or
physical devices. Automatic no-opponent victory and timed termination are not
match completion. Live neutral-shop *distance* remains untested; own racial-shop
refusal now has direct evidence.

Fresh five bounded regressions exit0 in
`build/local-continuation-20261103b/results.json`. Candidate identity there again
checks all59 production source hashes, binary
`1c4c3fb4111ea04c3aa3df5047283a42576237a57903c9bc65be77efd7c0e754`, and strict
signature. No production change or device installation during this checkpoint.

## 2026-11-04 safe inspection and rearrangement

VERIFIED O2/LTO model plus production owner bridge and touch-chain regressions:
`build/inventory-rearrange-20261104/results-final.json`. Stationary550ms hold
queues only native hover; release cannot arm a drop. Hold then drag to another
inventory cell permits original slot move/swap logic, including empty targets.
World drop/give/sell semantics remain original. Same-cell/unrelatedHUD destinations,
changed complete state/dimensions, stale leases and lifecycle interruptions reject.

VERIFIED dedicated simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 English production
bridge (`ui-en-final-v2.log`) and Chinese two-mutation baseline runs
(`ui-mutations-final-v2.log`): deferred hover, no release click, changed item
identity, another-slot target. Synthetic UITouch/recognizer lifecycle and guest/SDL
boundaries are fixture scope. A retained initial new test failed because it began
immediately after lifecycle release without the normal foreground refresh;
the fixture now performs that refresh, no product lifecycle workaround.
15 host exact mutation kills in `mutations-final-v2.log`; two hold UIKit faults
exact KILLED, source unchanged/scratch restored.

OBSERVED complete Mac original game, `original-queued/`: production inspect and
atomic drag queues accepted; original stwp item reference11260/25885 moved
slot1→slot2→slot1, preserving identity. Screenshot views confirm both placements.
`assessment.json` binds original receipts/screens and test logs. External90s
watchdog, planned75s diagnostic deadline, process cleaned; not match acceptance.
Earlier `original-live/` independently confirms original right-source/left-target
consumer. This does not prove occupied-slot exchange, saves of rearranged slots
or physical touch. Existing item save/load evidence remains unchanged.

Reproduce host tests: `python3 -I tests/test_ios_inventory_touch.py`,
`python3 -I tests/test_ios_command_popup.py`, `python3 -I tests/test_ios_touch_chain.py`.
Original local diagnostic: `python3 -I tests/build_inventory_live.py
--background-command-adapter --ios-touch-coordinates`; bounded run script and
commands live under ignored original-queued. No iPad access/install/upload.
