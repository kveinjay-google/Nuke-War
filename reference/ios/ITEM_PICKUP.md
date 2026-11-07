# Native touch ground-item pickup

## Root cause and original-game evidence

OBSERVED: contextual touch routing recognized CUnit and destructibles, but not
CItem. The picker used the original right-click filter only for workers, so an
owned hero could miss an item before contextual routing ran.

Pinned TFT 1.26a `game.dll` SHA256:
`6d21bd9a0f9fbc8446f455c9e89ac994fed68174426fe608fcb9baefd4dec53c`.
CItem vtable `6F9320B4`, RTTI `6FA73D58`, type descriptor `6FA73D50`, COL
`6F9CF008`; constructor `6F2B7520` writes the vtable at `6F2B754D`.
Generated constructor is in local-only `gen_game_061.cpp`.
Original handler `6F3983E0` uses selection filter `0x236` versus right-command
filter `0x212`; picker `6F60F850`, sprite-filter accessor `6F4D3150`.
Read-only analysis logs: `build/skill-long-press/item-constructor.log`,
`item-picker-original.log`, `build/touch-context-tree-picker-decompile.log`.

The fix uses the original right-command filter for validated owned selections,
recognizes CItem, and dispatches the existing original right handler once.
The game retains authority over pickup ability, inventory capacity, pathing and
item eligibility. No inventory, ownership or success-state writes are added.
Physical mouse left clicks, spell targeting, absent/foreign selection and
exception restoration have regression coverage.

## Reproducible local checks

```sh
/opt/homebrew/bin/python3 -I tests/test_ios_touch_context.py
/opt/homebrew/bin/python3 -I tests/ios/item_pickup_mutation_gate.py
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 \
  cmake --build build/ios-game --parallel 1
```

VERIFIED: model `-O2` and production wrapper `-O2 -flto -Wl,-ld_classic`,
ASan/UBSan; `build/item-pickup/final.log`. Five mutants killed at their intended
assertions, including an isolated export of the selectively staged source:
`build/item-pickup/scoped-mutation.log`,
`staged-source/build/item-pickup/mutation/results.tsv` and `identity.json`.
This verifies routing and restoration, not a live inventory transaction.

VERIFIED: complete iPhoneOS build/link, 8.58s, peak 23 threads;
`build/item-pickup/build.log`, `link.json`: platform 2, 94,560 generated
functions, HLE registration objects retained. Signed candidate:
`build/item-pickup/ReFrozenIOS.app`, `sign.log` strict verification PASS.
The App contains the existing integration worktree in addition to this focused
fix; the selective commit does not claim ownership of unrelated changes.

## Air M4 checkpoint

Device `<DEVICE_UDID>`, bundle `org.refrozen.local.kevin.game`.
Original ongoing match saved through the normal menu as
`PickupBackup-20261103`; device Save/Profile2 file confirmed and copied to
local-only `build/item-pickup/PickupBackup-20261103.w3z` (1,703,972 bytes),
SHA256 `ff7968eebd79a602badc245f9feaf61dc04b0191d8c474acb774b4516bc85c4b`.
Evidence: `save-name-submit.xcresult`, `container-files.json`, `save-backup.json`.
Updated signed candidate installed and launched successfully (`install.json`,
`launch.json`, PID 7444); real launcher observed in `launcher-look.xcresult`.
At this initial checkpoint pickup was pending; the later live transaction below supersedes it.

OBSERVED: updated App reached the real main menu (`start-game-tap.xcresult`)
and loaded the saved normal match via Single Player / Load Game
(`load-backup.xcresult`). Original altar revival is currently in progress;
hero inventory pickup was pending at that checkpoint (later verified below). Main-menu button-ID attempt failed
before touching the App because the helper prefixes `rf.touch.`; the subsequent
observed-point tap succeeded. Both results are retained, not counted as a game
startup regression. Signed executable SHA256:
`8657e7d31cce3a743a72f2edff28b3b59f1cd567565641905fca8db7bb309911`.


## Live Air inventory transaction

VERIFIED: same signed candidate on Air M4, no debugger attached. In the normal
loaded Human match, original right-inventory/left-ground interaction dropped a
Town Portal scroll. The hero remained selected, inventory slot 1 became empty,
and the scroll appeared as a named ground object. One native **left touch tap**
on that ground object returned the scroll to inventory slot 1 and removed it
from the ground. No guest memory or inventory values were written by the test.

Evidence (local-only game screenshots and XCTest event receipts):
- Before/drop: `build/item-pickup/fast-real-drop.xcresult`,
  `fast-real-drop-attachments/BC3499A7-5E7C-4B91-BE34-BC75089CB8BB.png`,
  `fast-real-drop-attachments/FBD1105C-23E3-4AC1-A2F3-32AD269BC87B.png`.
- Single tap/picked up: `build/item-pickup/real-pickup.xcresult`,
  `real-pickup-attachments/C55989F5-7815-49AA-BC69-9CD4BB4DD3CD.png`.
- Original touch coordinates, waits and pauses are preserved in the adjacent
  `.steps.json` files. XCTest exit 0 alone is not the acceptance criterion;
  ground/inventory screenshots were inspected.
- Fresh model/production regression: `current-regression.log`; fresh focused
  mutation: `current-mutation.log`, 5/5 intended KILLED.

UNRESOLVED, separate from the successful pickup transaction: earlier prolonged
fixture attempts ended with all local units disappearing and normal defeat UI.
The cause is not established. `select-drop.xcresult`, `fixture-exit.xcresult`
preserve observations (statistics elapsed 0:23:32); do not attribute this to an
observed enemy attack or count it as completed match acceptance. The test was
reloaded and pickup was completed before that interruption. First inventory
drag attempt did not drop an item; one helper attempt failed because Select was
hidden. Those failed attempts remain recorded. The diagnostic startup log copy
timed out at 30 seconds, leaving a partial 1.4-GiB local file; it is not treated
as a complete log. User save backup was preserved.


## Distant pickup confirmation

VERIFIED on the same Air build: F1 selected the hero, a normal ground tap moved
him away from the dropped scroll, then one native left touch tap on the scroll
made him walk back and collect it. Inspected before/after attachments show the
hero separated with empty inventory, followed by the hero beside the old item
position with inventory slot 1 occupied and no ground scroll.

- Commands/events: `build/item-pickup/walk-pickup.json` and
  `walk-pickup.steps.json`; runner result `walk-pickup.xcresult`.
- Before: `walk-pickup-attachments/E5FCE35F-C26E-415A-98D8-0A1161519A40.png`.
- After: `walk-pickup-attachments/258E70DB-F40B-4AA8-8BBE-41D3549DCAD8.png`.
- Latest isolated staged-source mutation receipt:
  `build/item-pickup/current-staged-mutation.log`, baseline PASS, 5/5 intended
  KILLED. Existing optimized regression and signed executable identity reused;
  no source changes occurred between device transactions.

These two successful pickups validate this reported defect with a Town Portal
scroll in a Human hero save. Inventory-full, inaccessible-item and other hero
races are not separately live-tested; those decisions remain in the original
game. This is not complete-match acceptance.

VERIFIED cleanup: `restore-test-buttons.xcresult` and inspected attachment
`restore-test-buttons-attachments/91900D13-9977-4E11-B1D2-A8687450DFA7.png`
show the test-only Command/Select buttons hidden again, other layout retained,
and game paused at the normal menu. Original user save remains backed up.
