# Touch coverage completion — 2026-11-04

Approved scope: inventory rearrangement, safe inspection and custom keyboard
controls. Latest amendment replaces skill hold-right with downward swipe-right;
stationary hold inspects. No physical device activity or upload is authorized
in this local phase. Execute inline, preserve fixed versions/build caches.

## Interaction contract

- Original HUD/overhead skill cells: short tap = left, vertical downward swipe
  at least24pt and dominant over horizontal motion = one original right click;
  stationary550ms hold = hover only, no button edge. End/cancel never adds a cast.
- Hold/swipe accept only unchanged complete command state and dimensions;
  stale state, extra fingers, lifecycle change and unrecognized drags cancel.
- Original item cells: stationary hold inspects, subsequent hold-drag retains
  drop semantics. Destination inventory slot permits native rearrangement;
  world destination permits original drop/give/sell. Original checks authority.
- Fixed floating shortcuts retain layout-edit long press.
- Custom keyboard controls use real SDL key events, bounded action/hold counts,
  validated preferences and balanced modifier releases. No game-state writes.

## Sequential implementation and acceptance

- [x] 1. Add failing gesture tests: tap, downward swipe, upward/horizontal abort,
  stationary hold with zero button edges, second-finger cancellation, lifecycle.
  Files: `CommandGestureModel.h`, `tests/ios/command_gesture.cpp`,
  `tests/test_ios_command_gesture.py`. Run actual O2/LTO under10s/8threads.
- [x] 2. Integrate HUD/overhead recognizers and copied source geometry. Inspect
  via absolute native pointer motion to original HUD, without synthetic clicks
  or game-state writes. Update production UIKit harness and exact mutations;
  bilingual dedicated simulator, no physical discovery/install.
- [x] 3. Verify original tooltip and autocast using complete Mac game with
  bounded existing diagnostic, no cheats. Keep original screenshots/logs and
  distinguish helper/gesture/full-game evidence boundaries.
- [x] 4. Implement inventory-to-inventory targeting after original disassembly
  confirms source/right target behaviour. Add state/target/identity/empty-slot
  tests first, mutation gate, actual original inventory round trip and saves.
- [x] 5. Implement bounded custom keys and modifier modes, settings/editor,
  preference validation and local bilingual queue tests; follow existing racial
  assets and layout rules rather than generating unrelated art.
- [x] 6. Build full iPhoneOS target with existing prefix/cache, record actual
  optimization/platform, function table/HLE retention and source identity.
  Local signing only, no install. Update audit/STATUS/WORKLOG and commit each
  independently verified logical change. Existing unresolved SEH gate remains.

Verification commands and raw outputs belong under ignored `build/`; tests
compile with explicit deadlines and serial/default4-job limits. Source-only
claims, fixture acceptance, original gameplay and physical tests stay distinct.

2026-11-04 checkpoint: steps1–3/6 skill portion verified; see SKILL_AUTOCAST.md.
Inventory inspection/rearrangement and custom controls remain in progress.

Inventory step4: safe hold/drag and original empty-slot round trip passed; occupied-slot
exchange and persistence of reordered slots remain unverified; see INVENTORY_TOUCH.md.

2026-11-04 final local checkpoint: step5 and final step6 now verified after
inventory and expanded key changes. Seven host suites plus bilingual O2 UIKit
pass;4host/7UIKit exact mutation kills. Full App O2/noLTO platform2,94,560 generated
functions/static registrars checked and locally ad-hoc signed;55 source identities.
See EXPANDED_TOUCH_KEYS.md and expanded-touch-keys-20261104/assessment.json.
No physical device operation/upload; whole-game and physical acceptance gates
remain open. Earlier progress notes above are historical.
