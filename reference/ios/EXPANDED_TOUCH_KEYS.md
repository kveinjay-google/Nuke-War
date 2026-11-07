# Expanded touch keyboard — 2026-11-04

## Operation

The original HUD and copied overhead command cells use short tap for the
original left-button action, downward swipe (24pt, vertically dominant) for
one original right click, and stationary550ms hold for hover/inspection only.
Autocast and auto-repair toggle only on commands that the original game supports.
Fixed floating shortcuts retain long-hold layout editing.

Control groups6–10 and eight custom keyboard buttons start hidden. Hold a
floating shortcut to edit, open the existing movable control palette, and add
the required buttons. Drag/hide/save works as for existing controls. Group10
sends the original keyboard0; Assign followed by a group emits Ctrl+number.
Existing group1–5 locations and bindings remain unchanged.

In Settings → Key Bindings, choose Custom1–8, select a key, and optionally
enable Ctrl, Shift and Alt. The native picker supports A–Z,0–9,F1–12, keypad,
navigation and ordinary editing/punctuation keys. A press sends a balanced
chord through the original SDL keyboard path, with shared modifier/primary
ownership; release, editing, modal/background and hardware transitions release
held input. There is no repeating timer or guest-state write.

Custom buttons use compact modifier symbols (⌃ Ctrl, ⇧ Shift, ⌥ Alt) and short
navigation labels such as Ins. The editor and accessibility label retain the
full chord. This avoids truncating a long name such as Ctrl+Shift+Alt+INSERT
inside the reserved icon label strip. Other buttons keep their function labels.
Chinese and English settings/help remain available. Preferences preserve layout,
visibility, bindings and modifier masks across independent process restarts.
Only eight registered slots and integral masks0–7 are accepted.

## Verified result

Seven focused host suites and zh/en O2 UIKit tests pass. Four host and seven
UIKit mutations are exact KILLED, source unchanged/scratch restored. Evidence
ledger: `build/expanded-touch-keys-20261104/assessment.json`. Full iPhoneOS App
compiled/linked and strictly ad-hoc signed locally at
`build/expanded-keys-candidate/ReFrozenIOS.app`; platform2,94,560 generated
functions and static HLE/table objects verified, actual O2/noLTO commands and
55 platform-source hashes captured in its `receipt.json`. Binary SHA256:
`bca9d3ffe190082bea14b7ff54b4202b68d53cd9dd7522840d2f09f2fd1c2bf6`.
Not installed or launched on a physical device in this phase.

## Evidence and limits

Fail-first cases are retained under `build/expanded-touch-keys-20261104/`:
`red-preferences.log`, `red-reserve.log`, `red-ui.log`, `red-ui-editor.log` and
`red-compact-label.log`. Final host, bilingual O2 UIKit, mutation and full-App
receipts are recorded beside them and in `build/expanded-keys-candidate/`.
The UIKit harness executes production overlay/queue code with synthetic touches,
SDL/guest boundaries and captured game fixtures. It does not run the full game
in the simulator, prove physical Bluetooth input, or establish map-specific
custom-key responses. Actual command tooltip/auto-repair consumer evidence is
recorded separately in [SKILL_AUTOCAST.md](SKILL_AUTOCAST.md); inventory evidence
is in [INVENTORY_TOUCH.md](INVENTORY_TOUCH.md).

Reproduce (only the explicitly named dedicated simulator):

```sh
/opt/homebrew/bin/python3 -I tests/test_ios_touch_preferences_validation.py
/opt/homebrew/bin/python3 -I tests/test_ios_touch_persistence.py
/opt/homebrew/bin/python3 -I tests/ios/expanded_keys_mutation_gate.py
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 180 --threads 32 \
 /opt/homebrew/bin/python3 -I tests/test_ios_touch_layout_ui.py \
 --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
 --fixtures build/popup-local-ui-fixtures --language en --production-bridge
# Repeat the preceding command with --language zh.
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 1500 --threads 32 \
 /opt/homebrew/bin/python3 -I tests/ios/command_popup_visibility_mutation.py \
 --only KEY-UI-GROUP,KEY-UI-MODIFIER,KEY-UI-ORDER,KEY-UI-RELEASE,KEY-UI-EDITOR,KEY-UI-LABEL,KEY-UI-COMPACT \
 --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/popup-local-ui-fixtures
bash scripts/ios/build_game.sh
/opt/homebrew/bin/python3 -I scripts/ios/verify_game_app.py \
 build/ios-game/ReFrozenIOS.app --map build/ios-game/ReFrozenIOS.linkmap \
 --report build/expanded-touch-keys-20261104/ios-link.json
```

No physical device discovery, control, installation or upload in this phase.
Whole-game optimized SEH/host-preflight, current physical touch/keyboard,
ordinary30–60min and specified DotA full matches and device cold save/load
remain separate unverified gates. Extra keys provide the Insert/Delete input
entry; original camera rotation and map-specific behaviour are not yet verified.
