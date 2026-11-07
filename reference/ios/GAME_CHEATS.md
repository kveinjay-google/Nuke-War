# Nuke War original offline cheat panel

Entry: in a loaded map, Settings → Debug & Cheats. Chinese and English follow
the existing touch-control language choice and race palette. This is the pinned
TFT 1.26a command vocabulary; campaign/custom-map scripts can restrict effects.

| Function | Original command | Parameters / behaviour |
|---|---|---|
| Gold and lumber | greedisgood | Amount 1–1,000,000 |
| Gold | keysersoze | Amount 1–1,000,000 |
| Lumber | leafittome | Amount 1–1,000,000 |
| Accelerated building | warpten | Toggle; not fixed one-second building |
| Reveal map | iseedeadpeople | Toggle |
| Invincibility / one-hit kills | whosyourdaddy | Toggle |
| Unlimited mana | thereisnospoon | Toggle |
| No food limit | pointbreak | Toggle |
| Continue after defeat | strengthandhonor | Toggle |
| Disable victory conditions | itvexesme | Toggle |
| Fast research | whoisjohngalt | Toggle |
| Upgrade technologies | sharpandshiny | Executes once |
| Bypass tech requirements | synergy | Toggle |
| Dawn | riseandshine | Executes once |
| Dusk | lightsout | Executes once |
| Time of day | daylightsavings | Integer hour 0–24 |
| Fast death | iocainepowder | Toggle |
| Ability cooldowns | thedudeabides | Original command; map-dependent |
| Bonus music | tenthleveltaurenchieftain | Original bonus music |
| Campaign jump | motherland | Race + chapter 1–12; chapter must exist in this campaign |
| Instant victory | allyourbasearebelongtous | Explicit confirmation |
| Instant defeat | somebodysetusupthebomb | Explicit confirmation |

The original ASCII dispatcher at `6F7B0FA0` is called with the same register
contract as the original chat submitter (`6F2FC75F–6F2FC774`): ECX points to the
command, EDX is 1. Runtime evidence and disassembly remain local in
`build/debug-recon/`. No generated bodies, game data or keys are committed.

UIKit submits a value-only bounded request. The bridge executes only from the
two original main input poll callers (`6F63163B`, `6F63166F`) on their guest
owner thread. It requires a ready HUD/game-state identity, the original offline
predicate (`6F53E670`) and non-replay predicate (`6F53F160`). Map/availability
changes invalidate queued requests. CPU registers/flags/guest stack position
are restored via the complete `Ctx` copy on normal and exceptional returns.

The UI reports the original parser's recognition result, not a fabricated
effect or persistent toggle state. Toggles say "Toggle"; they are never
automatically replayed on a new map. Numeric text cannot inject commands.
Normal-match acceptance must run separately without cheats. This panel does
not claim sustained infinite resources or fixed one-second building.

Reproduce host checks:

```
python3 -I tests/test_ios_game_cheats.py
python3 -I tests/test_ios_touch_game_queue.py
python3 -I tests/ios/game_cheats_mutation_gate.py
python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 cmake --build build/ios-game --parallel 1
```

The focused bridge test compiles the production implementation at O2 with
ASan/UBSan against a controlled guest ABI. It is not proof of game effects.
The UIKit acceptance test is
`GameCheatAcceptanceTests/testOriginalCheatsOnOfflineMap`; its screenshots and
original-command logs must be reviewed independently of test delivery success.
