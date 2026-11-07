# Selected control-group identification

Scope: show a noninteractive localized “编队 N” / “Group N” badge and highlight
matching virtual number buttons after the original game confirms assignment or
selection. Preserve original Ctrl/number input, keyboard support, custom layouts,
and all four racial themes. Exact same members in several groups show every
matching number; a subset does not claim to be the complete group. Group0 is
shown as10, consistent with the existing touch button.

## Source evidence

Pinned TFT1.26a game.dll SHA256:
6d21bd9a0f9fbc8446f455c9e89ac994fed68174426fe608fcb9baefd4dec53c.
Original routine6F421F00 bounds index<10, calculates
`manager + (index*5+5)*4`, and calls6F421A80 to copy a list.
The input handler6F382150 maps key1 to index0, key0 to index9;
6F3824BD calls6F421F00 when recalling/comparing a group.
6F421A80 reads count+10h, first node+0Ch, node+08h unit and node+04h next.
The first synchronized selection list is the same manager at player+34h used by
GroupEnumUnitsSelected6F3CE590 and existing selection/follow readers.
The separate group mirror at+0DCh and local selection at+1E8h are deliberately
not mixed into the synchronized graph. Original source stays local/ignored.

## Design and implementation plan

1. Test bounded exact membership against independently hand-built memory graphs:
   reordered/same/partial groups, assignment, reassignment, cancel, all10groups,
   corrupt pointers/counts/cycles, identity fields, session mutation and expiry.
2. Read only on the guest presentation owner, at most10Hz. No guest calls or
   guest writes; publish timestamp+mask atomically to UIKit. Reject malformed
   snapshots; hide observations older than750ms. No input-only success state.
3. Display badge below existing status, clear of the top game strip, without
   intercepting gameplay touches. Hide in menus, modal settings and layout edit.
   Retain information with a physical keyboard; virtual number buttons still
   follow keyboard visibility and their actual remapped number binding.
4. O2 host tests, production UIKit simulator in both languages, targeted mutation
   tests, then cached complete iPhoneOS build. No device installation or
   TestFlight upload requested by this change. Update status and commit locally.

Physical-game acceptance remains separate: assign/recall with live units,
member death/removal, map transition, and overlapping groups. Simulator fixtures
prove original-memory-reader/UI integration, not gameplay or a complete match.

## Reproduction and evidence

Run from this repository, serializing the two simulator languages:

```sh
/opt/homebrew/bin/python3 -I tests/test_ios_control_groups.py
/opt/homebrew/bin/python3 -I tests/ios/control_groups_mutation_gate.py
/opt/homebrew/bin/python3 -I tests/ios/control_groups_mutation_gate.py --ui-only \
  --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
  --fixtures build/touch-layout-ui-A1D7923D-en-bridge/LayoutTest.app/PopupFixtures
# Use opposite-language fixtures so the source and destination never coincide.
/opt/homebrew/bin/python3 -I tests/test_ios_touch_layout_ui.py \
  --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
  --fixtures build/touch-layout-ui-A1D7923D-en-bridge/LayoutTest.app/PopupFixtures \
  --language zh --production-bridge
/opt/homebrew/bin/python3 -I tests/test_ios_touch_layout_ui.py \
  --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
  --fixtures build/touch-layout-ui-A1D7923D-zh-bridge/LayoutTest.app/PopupFixtures \
  --language en --production-bridge
bash scripts/ios/build_game.sh --certificate build/ios-host-startup-observation.json
```

Original-byte disassembly is retained locally in
`build/control-group-original-disassembly.log` and
`build/control-group-original-enumeration.log`; produced with Xcode
`xcrun llvm-objdump`, independently of the generated C++ reader.
The absent sibling game-port-knowledge checkout cannot supply its INDEX or
bring-up checklist; repository instructions, original binary and local evidence
remain the references for this incremental feature.

Review caught an English-system/no-saved-language mismatch. The corrected UI
uses the existing translation resolver, with system fallback, explicit language
overrides and selected-button accessibility checked independently.
The pre-fix failure is `build/control-group-language-red.log`.
The first strengthened multiple-group fixture used an incorrect group10 offset;
corrected to head50D4h/count50D8h per original stride20. Its failed run is retained
as `build/control-group-ui-zh-final.log`, excluded from acceptance.
An existing palette test extractor still referred to the removed `paletteTap:`
method; updated its endpoint to the adjacent `symbolFor:`. Its original failure
and corrected passing run are both retained, without changing palette behavior.

The local delivery is `build/control-group-delivery26/ReFrozenIOS.app`.
Actual compile commands, source hashes, signature/link checks and final test
results are recorded in its `receipt.json` and companion files. It is compiled,
linked and signed; not installed, launched or gameplay-accepted in this change.
