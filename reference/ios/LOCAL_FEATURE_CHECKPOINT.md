# Local touch feature checkpoint — 2026-11-03

Scope: the user's current Mac/dedicated-simulator work, source commit `4c26b41`.
Physical devices are reserved for the user. No discovery, installation, control
or upload is part of this checkpoint. This is not overall port acceptance.

| Requested behavior | Current local evidence | Remaining boundary |
|---|---|---|
| Absolute/buffered hero and group follow | Production model/generated-call tests, bilingual UIKit, complete Mac hero and two-unit original camera observations; [CAMERA_FOLLOW.md](CAMERA_FOLLOW.md) | Current Air camera behavior |
| Finger pan, two-finger pan/pinch, joystick | Actual production UIKit/bridge regression; [CAMERA_CONTROL_TESTS.md](CAMERA_CONTROL_TESTS.md) | Physical touch smoothness |
| Item tap→ground and hold→drag, pickup | Production transaction/model/UIKit tests; complete Mac original drop/pickup and separate-process save/load | Current Air gestures and cold save/load |
| Racial and neutral shop purchase/sale | Complete Mac original transactions, item identity receipts and inspected screenshots; own-shop original distance refusal | Neutral-shop distance refusal and physical play |
| Input shortcut/native keyboard | Bilingual XCTest Send/Cancel/reopen and queue guards; exact events consumed by complete Mac original chat; [CHAT_INPUT.md](CHAT_INPUT.md) | Physical keyboard/Bluetooth delivery |
| Hardware hides virtual controls except Settings | Production Refresh simulator transitions keyboard/mouse/both/none and manual override; pinned SDL key/mouse queue tests | Actual Bluetooth hardware and device hotplug |
| Skill tap/hold | Original HUD and overhead short tap left, 550ms hold right, no release cast; complete Mac Moon Well OFF→ON→OFF; [SKILL_AUTOCAST.md](SKILL_AUTOCAST.md) | Physical hold acceptance |

Inventory, trade, hardware and their fixture limits are detailed in
[INVENTORY_TOUCH.md](INVENTORY_TOUCH.md). Fixed floating shortcut long holds
continue to edit layout; original HUD/overhead skill holds perform right-click.
Only original-game eligible skills support autocast.

Fresh checkpoint evidence, kept local/ignored:

- `build/local-feature-audit-20261103/host-results.json`: eight serial bounded
  suites exit0 (follow model/generated, inventory, pinned SDL keyboard, text,
  gesture, popup and neutral-shop evidence checker).
- `ui-results.json`: English/Chinese O2 production UIKit/bridge exit0,
  10.47/8.97 seconds, dedicated simulator
  `A1D7923D-1C84-4CA6-8556-8CEECB5BF034`. Guest/SDL/contact lifecycle fixtures
  remain explicit; this is not complete simulator gameplay.
- `identity.json`: all59 recorded source hashes match, strict signature passes,
  all10 original-autocast evidence hashes match. Existing four exact skill
  mutation kills remain valid; no production change since those runs.

Full local candidate: `build/skill-complete-candidate/ReFrozenIOS.app`, binary
SHA256 `64cd6d81214dfd72b3ebbcb349830b2d764d27244dfc7cfb7faf8c40337be4de`.
Compiled, linked and ad-hoc locally signed; not installed in this phase.
Actual O2/noLTO, Apple Clang21.0.0, iPhoneOS26.5, arm64 platform2,
94,560 generated functions and HLE registrars. Original build receipt records
pre-commit HEAD8da2f45; current source hashes bind it to committed4c26b41.
No need to rebuild unchanged generated code or repeat accepted mutations.

The local feature scope above has evidence within its stated boundaries.
The full port remains incomplete: optimized whole-game SEH/host-preflight,
current Air features and physical Bluetooth, 30–60-minute normal match,
specified DotA AI match and required device cold save/load remain unverified.
The unaligned locked-INC SIGBUS blocker is recorded in
[REMAINING_FAULT_PATHS.md](REMAINING_FAULT_PATHS.md); local feature tests do not
resolve it. Do not rerun that unchanged failure without a new hypothesis.

No owned game/build/test remains running after this checkpoint. Resume with
the latest fault evidence for independent local runtime work; physical work
requires a new user instruction releasing the reserved device.
