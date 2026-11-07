# Touch Command Center option surfaces

2026-11-05 user correction: option boxes should be simple, without heavy
ornamental corners. Settings rows now have a dedicated UIKit style rather
than stretching gameplay artwork around every option. Use a 1pt low-contrast
race-colored border, 8pt corners, restrained tint and readable text. Selection
uses a slightly stronger tint and race accent, without increasing border width.
Apply consistently to all five settings pages, including toggle rows, tabs,
race selectors, bindings and cheat actions. Keep existing targets, switch
indicators, actions, spacing, bilingual labels and racial outer panel.

Implementation and verification sequence completed locally:

1. Saved production baseline render before changing the style.
2. Added settings-only styling in `TouchControls.mm`; gameplay badges untouched.
3. Executed real production UIKit at O2 in the project simulator, serially in
   Chinese and English. Each run checks four races and all five pages for
   absent ornamental backgrounds, thin borders and racial selected-tab color.
   Existing gesture/settings/persistence regressions also pass; peak20threads.
4. Inspected rendered appearance/options screens; full iPhoneOS O2 target
   compiled and linked with2jobs/24peakthreads. Mach-O platform2,94560 generated
   functions and required static registrar objects verified.

Evidence: `build/settings-simple`, including before/after captures, language
results, actual compile command, link verification and source/binary hashes.
This is local UI validation, not physical game acceptance. No new signing,
installation or TestFlight upload; Air remains build28.

```sh
python3 -I tests/test_ios_touch_layout_ui.py \
  --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
  --fixtures build/popup-local-ui-fixtures --language zh --production-bridge
# Repeat serially with --language en. Fixture data stays local and ignored.
python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 \
  cmake --build build/ios-game --target ReFrozenIOS --parallel 2
python3 -I scripts/ios/verify_game_app.py build/ios-game/ReFrozenIOS.app \
  --map build/ios-game/ReFrozenIOS.linkmap \
  --report build/settings-simple/ios-link-verification.json
```
