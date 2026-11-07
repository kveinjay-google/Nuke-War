# Build 5 startup regression and release gate

## Root cause (2026-11-04)

OBSERVED on Air M4 `<DEVICE_UDID>`: build5 displayed a black
screen. A read-only AFC seek of the 1,532,744,434-byte append-only startup log
retrieved its actual tail without copying historical traces again. The newest
entry registered all required HLEs, then reported:

```
ios-entry: host preflight or matching input check has not passed; guest execution withheld
```

The installed/released build5 stamp had `host_preflight_passed=false` and
scope `pending`. The ordinary `build_game.sh` command intentionally produces
that pending stamp; the build5 packaging command omitted the explicit existing
certificate. Packaging previously checked linking/platform/signing but did not
reject this non-launchable stamp. The earlier devicectl launch success only
established a process, and did not establish a functioning launcher or menu.

VERIFIED: build4 and earlier working local Apps carry the scoped
`bounded-startup-observation` stamp. Existing certificate
`build/ios-host-startup-observation.json` matches all15 current input hashes;
its three evidence-file hashes still match. Restamping with it also rechecks
all local input hashes and the actual cached generated-source provenance.
No acceptance bit was manually flipped; no game/runtime logic was changed.
Whole-game optimized SEH and complete-match acceptance remain unverified.

## Prevention and reproduction

`package_testflight.py` now rejects pending/invalid launch stamps before any
platform/signing work or output creation. It records the validated scope and
remaining exception gate in its package receipt. Ordinary diagnostic builds
remain pending unless explicitly provided a matching certificate.

```sh
/opt/homebrew/bin/python3 -I tests/test_ios_release_launch_gate.py
/opt/homebrew/bin/python3 -I tests/ios/release_launch_mutation_gate.py
/opt/homebrew/bin/python3 -I tests/test_ios_input_stamp.py
/opt/homebrew/bin/python3 -I tests/test_ios_build_settings.py
bash scripts/ios/build_game.sh --certificate build/ios-host-startup-observation.json
```

VERIFIED: regression RED before implementation; GREEN after implementation;
three exact mutation kills (pending permission, pending scope, omitted call),
production identities unchanged and scratch restored. Input/provenance and
cached-build settings tests PASS. Full cached iPhoneOS target required only
copying the corrected stamp; unchanged O2/noLTO executable retained all94,560
generated functions and required HLEs in the link check. Repro logs in
`build/air-build5-failure-20261104/`; original broken build5 payload retained.

## Corrected artifacts

Build6: `build/testflight-006/Nuke-War-0.1.0-6.ipa`; distribution strict signature
PASS. Locally re-signed copy at `build/air-startup-fix-20261104/ReFrozenIOS.app`
installed over the same development bundle, preserving existing data/saves.
Actual no-debug startup displays Nuke War launcher with enabled Start Game;
`build/air-startup-fix-20261104/launcher.png`. Further game-menu validation is
recorded in STATUS.md after execution; this launcher image alone is not gameplay.
