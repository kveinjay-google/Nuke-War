# Original command occupancy — 2026-11-05

## Evidence and scope

OBSERVED in the pinned TFT 1.26a game on macOS, Booty Bay, using normal
selection and the original C hotkey for Call to Arms. Original instructions,
decompilation and descriptor logs are retained locally under `build/` and are
not distributed. This is not physical iPad gameplay acceptance.

| Original metadata | Evidence |
|---|---|
| CCommandButton vtable | `0x6F93EBC4` |
| Original visibility | Button `+0x94` |
| CCommandButtonData | Button `+0x190`; null for empty cells |
| Data vtable | `0x6F93C8A4` |
| Dispatch identity | Data `+4/+8/+C/+10/+14`: ability, two orders, two flags |
| Original dispatch | `6F35E390` consumes these data members and checks visibility |
| Worker occupied slots | `0,1,2,3,4,5,7,8,9` |
| Militia occupied slots | `0,1,2,3,4,10` |
| Build / Call to Arms / Return to Work | Original orders `D001B / D0068 / D0069` |

Empty militia cells still have valid layout rectangles and `+0x138=1`.
Consequently, geometry and that latter field cannot identify occupied cells.
The old twelve-cell screenshot panel copied the terrain behind empty cells
when the original HUD was hidden. Also, layout words at `+0x168` do not capture
an in-place rewrite of CCommandButtonData.

## Change

Read and validate original button/data identity, include the six descriptor
words in the exact-state lease, and reject empty or hidden command requests.
Hide empty UIKit targets and pack occupied targets in original order while
retaining their original slot tags. Keep 44pt targets, 48pt spacing and roof
clearance; six militia commands occupy two rows. A zero-command page hides
the panel. Cost, cooldown, production and target validation remain original.

The opt-in descriptor diagnostic is bounded to sixteen changes. No game
code, binary bytes, maps or captures enter Git.

## Reproduction

```sh
python3 -I tests/test_ios_command_popup.py
python3 -I tests/ios/command_popup_mutation_gate.py
python3 -I tests/test_ios_touch_layout_ui.py \
  --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
  --fixtures build/popup-militia/fixtures --language zh
python3 -I tests/ios/command_popup_visibility_mutation.py \
  --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
  --fixtures build/popup-militia/fixtures \
  --only IOS-POPUP46,IOS-POPUP47,IOS-POPUP48
python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 48 \
  cmake --build build/ios-game --target ReFrozenIOS --parallel 2
python3 -I scripts/ios/verify_game_app.py build/ios-game/ReFrozenIOS.app \
  --map build/ios-game/ReFrozenIOS.linkmap \
  --report build/popup-militia/ios-link-report.json
```

Local fixture JSON includes recorded occupied slots, normalized original
rectangles and a real original-game screenshot. Without this additional
metadata older fixtures use twelve occupied targets for compatibility; the
explicit six-command regression still runs. Synthetic UIKit touches and
fixtures do not constitute a physical-device result.

## Still open

Worker buildings are still reached through the original Build button.
Combining construction with ordinary commands requires a separate bounded
original-page transaction and must not change normal Attack/hotkey behavior.
This fix does not claim that feature, profile-name repair, optimized full-game
SEH, cold save/load or a complete ordinary/DotA match has passed.
