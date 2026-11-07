# Native world coverage when hiding the console

2026-11-05, `port/ios-native`, based on `c7c2d86`. User correction: hiding the
lower HUD must reveal more world, rather than enlarge a cropped framebuffer.
Keep top resources and original left hero/idle-worker portraits visible.

## Boundary and evidence

The original PE disassembly is retained locally in
`build/hud-native-diagnostic/{projection,camera,ui-route}.asm`. CWorldFrame update
`6F39C090` uses the parent clip bottom `.13`; the frame's own layout bottom can
already be zero. Cache that original parent clip for the active world frame,
because subsequent original layout passes can recompute the parent from the
expanded child. Expand the actual world clip, retain the original lifted body,
and restore the caller-owned rectangle through RAII. Toggle-off restores the
original bounds. Loading/menu state never enables this path.

Camera setup `6F4E6C80` receives either `worldFrame+0x12c` or the shared rectangle
`6face6b4`. The latter must also match the actual world camera at frame+0x140.
Original projection instructions give:

```
aspect = width / height
Pxx = 1 / (aspect * tan(diagonalFov / (2 * sqrt(1 + aspect²))))
```

Solve the same Pxx for the new height, call the original camera code, then restore
the temporary FOV field. This preserves horizontal field coverage and object
scale, adding vertical world coverage around the camera centre. This is not a
framebuffer crop, a zoom, or a replacement for original world picking.

`6F6081C0` captures the rendered world before HUD draw through a synchronous
current-GL-owner visitor (patch0061). The original HUD remains internally drawn
to preserve atlas sampling and original interactions. Final presentation copies
only the console band from the world snapshot at identical coordinates. Top
resource information and left portraits are untouched. The real minimap alone
is resampled and inversely mapped. Snapshots retire after presentation and before
device destruction. Optional diagnostic readback is disabled unless explicitly
requested by environment variable.

UIKit's original inventory/command hit tests are disabled only while the hidden
console presentation is active. Explicit overhead buttons keep their existing
queue paths. Minimap ownership uses the displayed rectangle before inverse
mapping, so the invisible old minimap region is terrain, not a navigation surface.

## Reproducible checks

From the repository root, using existing pins, prefixes and caches:

```sh
python3 -I tests/test_ios_viewport_hooks.py
python3 -I tests/test_ios_current_graphics.py
python3 -I tests/test_ios_native_viewport.py
python3 -I tests/test_ios_native_projection.py
python3 -I tests/test_ios_hud_presentation.py
python3 -I tests/test_ios_hidden_hud_input.py
python3 -I tests/ios/hidden_hud_input_mutation_gate.py
python3 -I tests/ios/native_viewport_mutation_gate.py
python3 -I tests/ios/hud_presentation_mutation_gate.py
python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 \
  cmake --build build/macos-baseline --target refrozen --parallel 2
bash scripts/ios/build_game.sh --certificate build/ios-host-startup-observation.json
python3 -I scripts/ios/verify_game_app.py build/ios-game/ReFrozenIOS.app \
  --map build/ios-game/ReFrozenIOS.linkmap \
  --report build/hud-native-diagnostic/ios-link-verification.json
```

Native boundary tests compile O2 with ASan/UBSan, run under 10-second/8-thread
watchdogs, and check original ABI, bounds, hide/show, ordinary C++ unwind cleanup,
projection and resource lifetime. This does not resolve signal-to-guest-SEH
correctness. The 18 compositor and 13 viewport/owner mutants are all KILLED at
their exact expected assertions; receipts preserve source identities. Full
61-patch replay from fixed base matches all70 affected files
(`build/hud-native-diagnostic/patch61-replay.json`).

Independent review found the hidden UIKit source-HUD hit regions still claiming
new terrain. `hidden-hud-input-red.log` reproduces the occupied inventory failure;
the production ObjC++ method bodies now pass O2 host execution, including restored
HUD slots, detached map ownership/inverse, and fitted presentations. Four exact
input mutants are KILLED (`build/hidden-hud-input-mutations/receipt.json`). Host
UIKit/guest boundaries are explicit, so this does not certify OS touch delivery.
Full recognizer fixtures were added and compile (`uikit-compile-final.json`), but
launches on A1D7923D and separate3470F963 simulators timed out before fresh results.
The three `hidden-surface-ui-red*.log` attempts are environment failures, not RED
assertions or PASS results. Owned test processes/simulators were stopped; unrelated
simulators were not disturbed. A fixture-only CGPoint property assignment compile
error was corrected; its failed log is retained separately. Review recheck found
no further confirmed code issue; real recognizer/device input remains open.

## Existing generated cache adoption

Fresh lifting uses the new manifest replacements directly. For an existing,
verified cache, `scripts/ios/prepare_viewport_hook.py <generated-directory>` only
renames the two function definitions to `_lifted`; calls and function tables keep
their public wrapper names. It validates both definitions before any write and
is idempotent. Do not blindly regenerate a provenance seal after arbitrary edits.
This local adoption was compared against the previous sealed hashes after undoing
only those names: both complete TU byte streams match their previous seal, and
the table is unchanged (`cache-adoption.json`).

The complete eleven-module validator was then rerun, HARD PASS:94,560 functions,
2,805,958 instructions, zero reachable unimplemented sites,744 documented
unreachable sites in10 functions. Exact command and versioned manifest identity
are in `validator-command.json` and the lift provenance. The current
`config/unreachable.tsv` is retained unchanged. The initial full build refusal on
changed hashes is preserved in `ios-full-build.log`; only the validated adoption
was subsequently built.

## Observed scope

Mac real Booty Bay rendering: `native-global.png` retains top/left UI and adds
bottom terrain; matching the same starting scene to `baseline.png` gives672
inliers/708 matches and scale0.999308 (global-focal-measurement.json). Final O2
boundary capture is `native-o2.png`; its random starting location differs from
that earlier baseline, so `o2-focal-measurement.json` is an excluded comparison,
not evidence of a scale change or a passing scale check. Actual compile commands
verify O2/noLTO for generated code and both iOS/Mac viewport/camera boundaries.

A final O2 normal/expanded pair navigates through the actual minimap to the
same map area (`normal-aligned-command.json`, `expanded-aligned-command.json`).
Excluding UI, SIFT low-contrast detection on unmodified pixels finds558 matches /
476 inliers; RANSAC scale1.003578, within the preselected0.5% tolerance. See
`o2-aligned-lowcontrast-measurement.json` for ROI, thresholds, matrix and source
hashes. Fog made default-contrast detection yield only5 inliers; that earlier
`o2-aligned-measurement.json` is insufficient and excluded. These standard
screenshots precede composition and validate world projection, not console
removal. The separate `native-o2.png` demonstrates final hidden-HUD composition.

Expanded-area input uses original world picking and right-command serialization:
`expanded-input.log` records the actual peasant target, then ground opcode12 /
order d0003. Standard test screenshots occur before final console composition;
use the explicit final snapshot for hidden-HUD appearance. Bounded runs end by
intentional timeout124, not by completing a match. No game logic or victory state
is modified for these checks.

`old-hud-input.log` additionally records actual Mac native taps into both the old
inventory band and original minimap position becoming original worker ground
orders. This validates the raw game route, independently of the UIKit hit-test fix.

Complete iPhoneOS App build27: compiled, linked, development-signed, iOS platform2,
94,560 generated entries and static HLE retention checked. Local artifact:
`build/native-viewport-delivery27/ReFrozenIOS.app`. No installation, iPad GPU/input
verification or TestFlight upload in this phase. Air remains on build26. Native
portrait repositioning, device frame pacing, optimized complete SEH, cold save/load
and full ordinary/specified DotA matches remain open.
