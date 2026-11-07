# Circular controls and original hero abilities

2026-11-05, port/ios-native, baseline 1a85d63.

The floating actions use circular medallions, restrained racial metal rims,
retained semantic paintings and a separate legible lower caption lane. Camera
and casting sticks use round wells/thumbs. Settings rows remain ordinary rows.
Chinese/English, saved positions, opacity, keyboard suppression and editing stay
supported. No new proprietary artwork is committed.

Hero skills come from the current original command descriptors and original
rendered pixels (including disabled/cooldown drawing), not assumed QWER keys.
Only a locally owned single selected hero exposes the smart dock. TFT's
IsUnitType(HERO=0), 6F3C7EB7 -> 6F03FDC0, tests unit+33 in A..Z and
unit+5C bit 40000000 clear. The local player slot/ownership is checked too.
Common movement/combat/menu orders are excluded; map-defined ability orders
are retained. Captures are bounded ROI, four Hz, guest-owner-only. Selection
by box/group/keyboard must work without acquiring an overhead popup anchor.

Tap uses the original command cell. Dragging an ability shows a cast stick
and world reticle; release requests that original command followed by a world
target only if the game actually enters its original CTargetMode. No-target,
passive, unavailable and refused skills must never become ground move orders.
Unit targets use the game's ordinary target picker, with no fabricated range,
target eligibility or ability execution. Cancelled drags issue no game input.
Long press inspects; a dedicated downward gesture retains autocast. Settings,
background, selection changes and stale controller identity invalidate input.
Second/multiple contacts cancel the gesture until all contacts lift. The bottom
20% chevron lane keeps downward autocast separate from 360-degree aiming.

Original target binding (OBSERVED in pinned original game.dll, SHA256
6d21bd9a0f9fbc8446f455c9e89ac994fed68174426fe608fcb9baefd4dec53c):
6F3658B0 reads descriptor[1]/[2]/[4], 6F37C420 routes by flags, and 6F37AAA0
writes those three values at CTargetMode+0C/+10/+14. The deferred target must
match that exact triple, then retain all nine words at +0C..+2C until the paced
original pointer-down. A different order must never consume the previous aim.
Read-only original evidence: build/hero-skill-tests/original-target-{evidence2,binding,binding3}.log.
The original binaries/decompilation stay local and ignored.

The spell painting is the original currently rendered ability icon in a new
circular frame, preserving hero/map-specific identity and current cooldown
appearance. This is not a hand-authored replacement catalog of every hero.
Aimed casts are screen-space targets through the original target picker;
there is no predicted world-range circle or aim assistance. Offscreen hero
origins reject drag aiming; ordinary tap-to-select-then-target remains available.

Reproduction (run serially; explicit simulator, never implicit device):
```sh
/opt/homebrew/bin/python3 -I tests/test_ios_hero_skills.py
/opt/homebrew/bin/python3 -I tests/test_ios_command_popup.py
/opt/homebrew/bin/python3 -I tests/ios/hero_skill_mutation_gate.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/popup-militia/fixtures
/opt/homebrew/bin/python3 -I tests/ios/command_popup_mutation_gate.py
/opt/homebrew/bin/python3 -I tests/test_ios_touch_layout_ui.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/popup-militia/fixtures --hero-skills --language en
/opt/homebrew/bin/python3 -I tests/test_ios_touch_layout_ui.py --simulator 637E50D2-C2F0-42CC-BBE2-878BA99D9E2B --fixtures build/popup-militia/fixtures --hero-skills
bash scripts/ios/build_game.sh
/opt/homebrew/bin/python3 -I scripts/ios/verify_game_app.py build/ios-game/ReFrozenIOS.app --map build/ios-game/ReFrozenIOS.linkmap --report build/hero-skill-tests/link-report.json
```

Verification: optimized host model + production bridge, UIKit iPad/phone
simulator fixtures, bounded mutation tests, then cached iPhoneOS link check.
Simulator/fixture evidence is not physical-device gameplay acceptance.

## Latest outcomes

VERIFIED locally: O2 ASan/UBSan model, production bridge and original runtime
HUD-click helper PASS. Final gates:18 host +21 UIKit exact KILLED; previous
43 popup host mutants also KILLED, with production/scratch identity receipts.
The added display-preference RED test reproduced lost opacity; GREEN now
covers opacity, individually hidden skills, collapsed controls and explicitly
disabled Skills group. Automatic display stays on when no explicit group
preference exists. New commands supersede pending aims immediately and old
aims cannot later complete; phone48pt skill circles have a visible gap.

Chinese/English iPad and iPhone hero fixtures PASS.
Chinese/English iPad and English iPhone full production-bridge regressions PASS
and are recorded separately in the local receipt. These use synthetic hero descriptors and synthetic touches
over recorded worker imagery: black synthetic skill crops are not claimed as
actual hero artwork or gameplay screenshots.

Full iPhoneOS cached build/link PASS, actual -O2/noLTO,2 workers,23 peak
threads. Link verifier: platform2,94560 generated guest functions, static HLE.
Artifact: build/ios-game/ReFrozenIOS.app. No re-sign/install/physical launch or
TestFlight upload this round. Logs, final source/compile flags/binary hashes
are retained in build/hero-skill-tests/receipt.json. Bounded startup gate was
restamped pending; no complete optimized exception acceptance is inferred.

Review repairs: rejected dispatch always releases its matching lease, while an
old duplicate ticket cannot clear a newer request. The reticle refreshes when
the hero/camera moves with a stationary held finger; aiming permits other
controls concurrently. All twelve slots have editable positions and hiding,
including map-defined extended ability pages; slots5–12 default to two spaced
rows. Reticle ownership prevents a hidden neighbor from cancelling an active
preview. Extra-slot labels remain localized without a null suffix. These
repairs have named failing fixtures and exact fault-injection tests.

The English phone regression exposed a test precision issue at the12-point
upkeep gap:28.079999999999998 vs28.08. A0.001-point CGRect tolerance retains
the spacing requirement. It also reproduced default follow/sticky Ctrl overlap
with the centered palette under notch safe insets; compact default positions
were moved, preserving all saved custom positions. Both have exact mutation
checks and named RED logs.

The general phone popup fixture had insufficient roof headroom:12 cells need
152pt plus about30pt physical gap and10pt safe inset, while roof y=.4 gives
only160.8pt at402pt height. It now checks correct suppression, then moves the
synthetic camera Y by-6(roof y=.7) for its command and display-link tests.
Production fitting was not relaxed. All failed diagnostics remain local.

Accepted39-case receipt combines18host results from the37-case full run with
21UI results from the final UI-only run. Their compiled production-source
identities are checked per scope; old43-popup-host source identities also
match. Final strengthened fixture regressions run after the gate; no
production source changed after that gate. Screenshots of synthetic hero
skills are test fixtures, not actual game hero screenshots.
