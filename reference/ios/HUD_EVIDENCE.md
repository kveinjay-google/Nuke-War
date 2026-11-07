# Read-only HUD evidence checks

This host tool reads existing XCTest screenshots, respects PNG orientation and
restricts Vision OCR to the original top resource strip. Tooltip costs and unit
stats must never become resource balances. Missing, ambiguous or low-confidence
numbers fail closed; the tool does not guess OCR digit substitutions.

The fixed landscape HUD regions apply to the current Air full-screen layout.
Other layouts require separate review before use. Resource movement supports
individual economy claims only: it cannot prove building completion, combat,
victory, lifecycle correctness or an entire match.

```sh
python3 -I tests/test_ios_hud_evidence.py
python3 -I scripts/ios/run_bounded.py --seconds 90 --threads 32 \
  xcrun swiftc -O scripts/ios/read_hud_text.swift -o build/read_hud_text
python3 -I scripts/ios/run_bounded.py --seconds 80 --threads 48 \
  python3 -I scripts/ios/check_hud_evidence.py --ocr build/read_hud_text \
  --before /absolute/before.png --after /absolute/after.png \
  --delta '{"gold":-75,"food_used":1}' --out build/hud-result.json
```

Reports include screenshot SHA-256, raw OCR observations, parsed balances,
explicit expected deltas and accepted=false unless all required values match.
No device operation, game memory access or gameplay mutation occurs.

Observed on existing Air evidence (2026-10-29): training500→425 / food5→6,
tree150→180, gold500→550, farm-start gold425→345 / wood150→130. Old invalid
farm placement retains425/150 and correctly fails the construction-cost check.
Reports: build/hud-{training,tree,gold,farm-start}-evidence.json and
build/hud-invalid-farm-negative.json. These are new host checks of previously
captured evidence, not new device runs. Farm completion is still unverified.

## XCTest assertions prepared, not yet executed on Air

`HUDResourceEvidence.swift` reads screenshot PNG metadata and the original HUD
using iOS Vision. `HUDResourceObservation.swift` attaches both the screenshot and
parsed balances to xcresult. test03 requires75gold training cost and population
increase,80gold/20wood construction cost and a6-supply capacity increase. Supply
is an extra completion check; screenshot review still establishes building identity.
Tests04/05 require increased actual gold/lumber rather than only foreground state.

The same native reader compiled with Swift-O on Mac passed five real screenshot
fixtures plus corrupt-image and lost-orientation rejection (7 cases total):
`build/hud-native-host-{build,evidence}.log`. The iPhoneOS test bundle built and
signed: `build/hud-assertion-acceptance-final-build.log`. These updated assertions
have not run on Air. The user requested no device operation while Air is in use.

Host reader reproduction (append tuples: screenshot gold lumber used cap):

```sh
python3 -I scripts/ios/run_bounded.py --seconds 90 --threads 32 \
  xcrun swiftc -O platform/ios/game-acceptance/Tests/HUDResourceEvidence.swift \
  tests/ios/test_hud_resource_evidence.swift -o build/test_hud_resource_evidence
python3 -I scripts/ios/run_bounded.py --seconds 60 --threads 48 \
  build/test_hud_resource_evidence /absolute/oriented-xctest.png 500 150 5 12
bash scripts/ios/build_game_acceptance.sh
```

The last command builds/signs generically; it does not install or start a device.

## iPhone observation — 2026-10-29

The original top HUD regions were separately reviewed at2868×1320 on iPhone17ProMax. map-frame.png reads500/150/5/12 in both the production Swift reader and host OCR. phone-gather-points.png reads620/150/5/12; exact gold+120 check passes (`build/iphone17-debug/phone-gold-evidence.json`). These captures came from the game framebuffer and omit UIKit overlays. Input was the SDL diagnostic native-tap hook, not UIKit XCTest. No conclusion about touch delivery or a full match follows. Other resolutions/layouts still need review.
