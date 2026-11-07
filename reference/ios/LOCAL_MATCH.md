# Local full-game match and persistence evidence

## Normal opponent, 2026-11-03

OBSERVED in the full native Mac game: Booty Bay versus one medium computer
reached the original defeat dialog and original score screen at **00:15:51**.
The original replay-save flow produced `nukewareo.w3g`, then the original
custom-game lobby was reached. There was no surrender, cheat or result-state
write. Automated player commands mined resources; rejected construction sites
are retained and do not prove successful construction in this match.

Evidence: `build/inventory-normal-opponent-v1/assessment.json` binds the
runner, inputs, append-only inputs, raw log, cleanup receipt, screenshots and
replay by SHA256. `shots/normal-results.png` shows the original score screen;
`shots/postmatch-return.png` shows the original lobby. The player's name in this
isolated pre-existing Mac profile is WorldEdit; this scene does not test the
production iOS NukeHour default.

The game PID was terminated **after** returning to the lobby. Receipt has
`exit=-15`, `cleaned=true`; the external runner exited0 with peak38 threads,
1195.84 seconds, under1510s/48-thread bounds. Do not call SIGTERM normal process
exit. This is a normal Mac defeat/settlement observation, **not** the required
30–60 minute match or current-build physical Air acceptance.

Full Mac diagnostic binary SHA256:
`bcd0d13234589fd25e4b2e7f38375bf0b4e938fcbdd409a7229b5a2020e0be8b`.
It uses the isolated background-native-command adapter and iOS absolute pointer
policy described in INVENTORY_TOUCH.md; production sources and App are unchanged.
Booty Bay map SHA256:
`3180a12a1df1cbacc3c11da9260e35fff2a3fe53314f63155e5f0735b2408b9e`.
The saved inputs remain local; a new run needs a new independent XDG directory
and inspected random spawn, rather than overwriting the evidence directory.

## Offline replay inspection

```sh
python3 -I tests/test_replay_structure.py
python3 -I tests/ios/check_replay_structure.py \
 build/inventory-normal-opponent-v1/data/refrozen/install/Replay/nukewareo.w3g
```

Six focused tests PASS, including malformed headers/counts, truncation, invalid
block lengths, corrupt deflate and bounded expansion. The actual replay has
13 independently decodable fragments, TFT version26/build6059, declared duration
951275ms and SHA256
`6c71902603e25fb872912e376f6e0657015edf81af4141d20af668ede17d4ad7`.
The inspector bounds file/decompressed data and counts; it does not validate
checksums, decode action outcomes or certify physical/gameplay acceptance.
The winner/defeat claim comes from the inspected original UI, not this parser.

## Current simulator boundary

Fresh `build/local-continuation-20261103b/current-ui-{zh,en}.log` both PASS:
production UIKit recognizers/overlay/bridge, one/two-finger pan, pinch, joystick,
inventory tap/hold-drag/cancellation, camera preferences and Retina/black bars.
App peaks27/18 threads. UITouch inputs, SDL and guest-memory boundaries use the
fixture. These are real UIKit component tests, not a full simulator game.
No physical devices were discovered, controlled or installed this phase.

## Inventory persistence across process restart

OBSERVED: full Mac original F6 save after production-queue drag dropped the
hero's `stwp`; the six-slot snapshot then became empty and screenshot showed
the ground scroll. The process was stopped and reaped. A **separate process**
with a fresh isolated XDG profile loaded only a copy of that new save through
the original menu, selected/recentered the hero, and restored empty slots plus
the ground scroll. Normal native tap at client(405,278) picked it up. Slot0
returned to `stwp` with the exact original reference[11260,25885], other slots
empty; the inspected screenshot shows the scroll back in the inventory.

`build/inventory-persistence-load-v2/assessment.json` records these assertions,
cleaned receipts, binary and save identity, all input scripts/logs/screenshots,
and hashes for both save and load phases. The saved file and copied load input
are identical SHA256:
`5ab58e738f4a16eb288551f7836fd790dd57ed65c04141af12bf9eec91d3aac7`.
Each phase used a75s internal deadline, external90s/48threads, peak38, and all
owned processes/workers were reaped. The timeout receipt describes diagnostic
termination, not gameplay victory or normal application exit.

Retained first load attempt `build/inventory-persistence-load/` demonstrates
an invalid test assumption: the old(417,341) screen location became empty ground
after original F1 recenter. No pickup happened; no production bug was inferred.
The corrected second attempt uses the observed ground item's current location.
These tests do not establish long-game save compatibility, physical Air restart,
DotA save/load or whole-game optimized exception correctness.
