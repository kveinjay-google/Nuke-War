# Mouse construction crash and persistent diagnostics

## Current result

UNRESOLVED. A user reports that every mouse building placement crashes on an
 iPhone 12 Pro running iOS 16.2. The affected build number, map, race and native
crash report are unavailable. Air reports do not identify this iPhone incident.
No root cause or iPhone repair is claimed.

OBSERVED. The retained Mac normal-input run reaches a real human farm foundation
with a worker and construction progress bar. Its screenshot has been reviewed.
The process ended at its external timeout, without an observed construction
crash. This is evidence for the Mac route only. Input and evidence are in
`build/mouse-placement-diagnostics/mouse-build.input`, `mac-run.log`,
`mac-mouse-run.log` and `construction-start.png`. These are local, ignored files.
The pinned SDL iOS mouse route sets button coordinates, posts ordinary Win32
mouse messages and emits DirectInput button state. A physical mouse does not
carry the native completed-touch envelope. There is no evidence justifying a
change to building orders or suppression of exceptions.

## Implemented fallback

The full App starts persistent diagnostics before launcher/runtime startup.
Stderr and stdout go to private session logs. The existing runtime fault and
fatal handlers remain in control. The observer records physical SDL mouse
button edges, device/window identifiers, cursor coordinates and uptime without
reading guest memory or changing queued inputs. Text-input events are excluded.
Metadata includes app version/build, hardware model, iOS version and entry,
launcher, game-running or game-returned phase. Periodic records include physical
footprint, resident memory, thermal state and lifecycle/memory notifications.

Three session slots retain initialization and two rotating tails per session.
Each part rotates at a 4 MiB threshold checked every 250 ms, so short bursts may
exceed the threshold. The oldest session is reused on subsequent launches.
A missing game-returned phase denotes interruption and does not classify it as
a crash. Export reads fixed log files, plus the latest three runtime crash and
three watchdog reports. Legacy logs and runtime reports contribute at most
2 MiB each, with explicit omitted-byte markers. The export streams to a partial
file, then atomically replaces the completed text report. Failed rotations keep
the previous descriptor writable. No game binaries, MPQs, maps, saves, registry
or key-data files are copied into the report.

Use **Resources → Export diagnostic logs**, then save to Files or share.
Chinese and English help explain retention and export. Export is available
without valid game resources, after reopening the App following a crash.
For native OS crashes or jetsam termination, obtain the matching `.ips` from
Settings → Privacy & Security → Analytics & Improvements → Analytics Data.
App-level logs cannot replace system reports when iOS terminates a process.

## Verification and recovery

The O2 storage test uses ASan/UBSan and a 15-second/8-thread watchdog. The real
pinned SDL 3.4.18 queue test verifies both mouse edges, unchanged coordinates,
non-consumption of input and exclusion of typed text. The production UIKit
fixture deliberately exits with `_exit(73)`, reopens the launcher, exports the
previous session and synthetic runtime report, and presents the system share
controller. This tests persistence and export, not a real game fault.

Reproduce from the repository root with the existing project simulator.

```sh
/opt/homebrew/bin/python3 -I tests/test_ios_diagnostic_log.py
/opt/homebrew/bin/python3 -I tests/test_ios_mouse_diagnostics.py
/opt/homebrew/bin/python3 -I tests/test_ios_diagnostics_ui.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --language zh
/opt/homebrew/bin/python3 -I tests/ios/diagnostics_mutation_gate.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 cmake --build build/ios-game --target ReFrozenIOS --parallel 1
/opt/homebrew/bin/python3 -I scripts/ios/verify_game_app.py build/ios-game/ReFrozenIOS.app --map build/ios-game/ReFrozenIOS.linkmap --report build/mouse-placement-diagnostics/link-verification.json
```

Run simulator suites serially. Earlier retained attempts include a missing
runtime include, a process-exit/ps sampling race and an overlapping simulator
attempt. Those failures are excluded from accepted results. Mutation outcomes
must be exact KILLED, not a compiler failure or timeout.

The full target uses the existing generated code, runtime, SDL, dependency
prefixes and cache. Its Mach-O minimum OS is 16.0. This does not establish
runtime compatibility with iOS 16.2. This change has no new physical-device
installation, signing, TestFlight upload or iPhone placement acceptance.
The ordinary build's launch stamp remains pending, as required by the existing
signing guard. For a later delivery, use the canonical certificate-aware build
and signing procedure in `HERO_MOVEMENT.md`, then verify the final package.

The next investigation requires the affected iPhone to run the diagnostic
version, place a building normally, reopen the launcher and export the report.
Correlate the final mouse edge with the guest/host failure address or memory
termination, then apply a focused repair with an actual regression test.

## TestFlight delivery — 2026-11-07

Nuke War 0.1.0 (8), source `2c26dcd`, was observed Delivered in Transporter at
07:09 America/Los_Angeles. Apple processing was still in progress. Beta approval
and tester availability for build8 remain unverified. No affected iPhone crash
reproduction or physical gameplay acceptance was performed for this delivery.

Reproduction of the release preparation uses the existing authorized profile and
input-bound observation certificate. Preserve the existing output and select a
new output directory and unused build number for another delivery.

```sh
bash scripts/ios/build_game.sh --certificate build/ios-host-startup-observation.json
/opt/homebrew/bin/python3 -I scripts/ios/package_testflight.py \
  --app build/ios-game/ReFrozenIOS.app \
  --profile 'build/testflight-007a/Payload/Nuke War.app/embedded.mobileprovision' \
  --identity 9110E4DDDF3D5E7E49463C1A3899362322D98ADF \
  --output build/testflight-008 --build 8
```

The exact IPA, hashes, identity checks and upload observation are retained in
`build/testflight-008/release-receipt.json`. Release gate tests and full linked
App verification are in `build/testflight-008-checks`. Source and previously
accepted evidence hashes matched the diagnostics receipt before packaging.
The launcher route is Resources → Export diagnostic logs. After reproducing the
failure, reopen the launcher and export before additional game sessions rotate
out the relevant log. The fault root cause remains UNRESOLVED.
