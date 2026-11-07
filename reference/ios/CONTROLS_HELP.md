# 操作帮助 / Controls Help — 2026-11-04

## Design and execution plan

Dedicated fifth settings tab (existing tab indices0–3 retained), localized to
Chinese/English and themed with the current racial accent/surface. Use a single
readable scrolling column, measured at the actual available width; avoid a web
view, bundled game artwork or a second help system. A separate include owns the
copy and layout. This is documentation/navigation, not a change to guest input.

Cover selection/context commands, camera/follow, cancel, command targeting,
skill tap/down-swipe/hold distinction, inventory use/inspect/drop/give/sell,
queue/modifiers/groups1–10, custom shortcuts/editing, text/hardware, performance,
save/load and troubleshooting. Explain original-game restrictions; do not promise
occupied-slot swapping, map-specific hotkeys, multiplayer or untested acceptance.

Execution (inline, following user authorization):
1. Add production UIKit assertions: fifth tab localization/reachability, all help
   topics, responsive text fit, last topic scrolling and no game input. Observe red.
2. Implement ControlsHelpPanel.inc and settings tab integration; run zh/en O2
   production bridge. Inject exact navigation and layout faults in scratch copies.
3. Run affected host regressions, rebuild cached full iPhoneOS app at actual O2,
   verify link/static registration and preserve source/artifact identity.
4. Distribution-sign the next unused build, upload via existing Transporter
   account, record Apple delivery and processing separately. No iPad operation.

## Verification and limits

VERIFIED: seven affected host suites pass; Chinese and English production UIKit
bridge pass at actual `-O2`. Harness checks all twelve topics, fifth-tab navigation,
localized gesture distinctions, nonoverlap/text fitting at1024×768 and852×393,
scroll access to the final topic, and no generated game input while reading.
Screenshots visually reviewed in both languages. English cross-references use the
actual “Controls & Visibility” tab name.

Three scratch mutations are exact KILLED: HELP-UI-NAV (wrong page), HELP-UI-FIT
(truncated label heights), HELP-UI-COPY (forced English). Baselines exit0, mutants
exit1 at the intended assertion; source unchanged and scratch restored. Initial
red test and unsuccessful gate iteration retained, not counted as passes.

Raw evidence: `build/controls-help-20261104/`; production source/artifact hashes,
actual compile commands and evidence hashes in `assessment.json`.
Full cached iPhoneOS rebuild exits0, `-O2 -g -DNDEBUG`, IPOOFF/noLTO; link verifier
checks platform2, system dependencies, static HLE/function tables and94,560
linked generated functions. Input App is unsigned after CMake linking; packaging
signs a separate copy. Seven host suites run serially with90s/32 total-thread
ceilings; native models retain their own10s/8-thread limit. An initial16-thread
outer cap interrupted two compiler/linker phases at20threads; retained logs are
labelled thread16 and are not product failures. No production/test assertions
were weakened to obtain a pass.

No physical-device operation this round. Current Air gestures/accessories, full
optimized SEH, device cold save/load and ordinary/DotA full-match gates remain
unverified. Help documents input methods and original-game restrictions, not a
claim that every map or peripheral combination has been accepted.

## Reproduce

```sh
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 180 --threads 32 \
  /opt/homebrew/bin/python3 -I tests/test_ios_touch_layout_ui.py \
  --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
  --fixtures build/popup-local-ui-fixtures --language zh --production-bridge
# Repeat with --language en.
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 240 --threads 32 \
  /opt/homebrew/bin/python3 -I tests/ios/command_popup_visibility_mutation.py \
  --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
  --fixtures build/popup-local-ui-fixtures \
  --only HELP-UI-NAV,HELP-UI-FIT,HELP-UI-COPY
bash scripts/ios/build_game.sh
/opt/homebrew/bin/python3 -I scripts/ios/verify_game_app.py \
  build/ios-game/ReFrozenIOS.app --map build/ios-game/ReFrozenIOS.linkmap \
  --report build/controls-help-20261104/ios-link.json
```

Release delivery is recorded separately in TESTFLIGHT.md once observed.


OBSERVED release: Nuke War0.1.0(5) delivered2026-11-04 16:36 local;
Transporter reports App processing complete. TESTFLIGHT.md and
`build/testflight-005/release-receipt.json` bind source2dc5221 to the signedIPA
and delivery screenshot. Beta review/tester availability not confirmed.
