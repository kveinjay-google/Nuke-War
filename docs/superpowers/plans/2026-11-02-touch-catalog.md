# Touch catalogue and map import implementation

Goal: extend the existing racial touch UI with long-press layout editing, a reserve palette, camera joystick, groups 1–5 and Ctrl; add independent launcher map import.

Architecture: retain the existing normalized preference format and actual SDL input path. Ordinary button actions dispatch on release; long-press takes ownership before dispatch. A separate tested joystick model emits directional key edges. Editing shows active controls on the canvas and all available controls in a scrollable palette. Every change persists immediately. Optional advanced controls start in reserve. Map import stages and validates maps before moving new files into the active Maps directory, preserving existing maps and saves.

Implementation sequence (inline execution, no delegation):
- Add optimized native tests for joystick dead zone, direction transitions, cancellation and non-finite input; observe failure, implement model and rerun.
- Extend UIKit controls and catalogue: long press, palette add/remove, drag, camera joystick and modifier lifecycle cleanup. Retain original artwork, localization, map-only visibility and keyboard behavior.
- Verify production preference methods, gesture regressions and actual iPhoneOS compile/link. Add UIKit acceptance for editing and persistence.
- Inspect existing ZIP and map validation helpers, test direct/ZIP map import with rejection and conflict preservation, then wire resource management and help.
- Sign/install on authorized Air when available, save evidence and accurately separate local verification from device results. Commit only this request's changes; preserve thermal work.

Validation commands: `python3 -I tests/test_ios_touch_joystick.py`, existing `tests/test_ios_touch_*.py`, `python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 cmake --build build/ios-game --parallel 2`. UIKit tests use one runner and bounded timeout. No guest-resource or generated-code files are committed.

Settings extension: Operations & Display provides persisted performance, hide-all and physical mouse Y inversion switches. Hide-all preserves the gear and surface gestures. Actual PresentFrame counter, process user+system CPU time (100% per core) and Mach physical footprint feed a noninteractive one-second HUD; failures show an unavailable value. Native touchscreen coordinates/deltas remain unchanged. External keyboard hides touch controls while the telemetry label is independent. Tests exercise production arithmetic, pointer filtering, malformed defaults and cross-process persistence.
