# Native chat entry — 2026-11-03

## Behavior and cause

OBSERVED: the old Input shortcut sent Return only. The original chat editor does
not acquire the generic profile/save editor focus callback, so this did not
reliably present the iOS keyboard. Rejected focus/lift wrapper experiments remain
local under `build/text-chat-driver/rejected-candidate/`; no generated game or
runtime wrapper changes are part of this fix.

The Input shortcut now opens the native bilingual chat editor directly, after
opening original game chat with Return. Send queues complete ACP text then Return;
Cancel queues Escape without text. A rejected byte stops submission and requests
Escape. The existing Settings text insertion stays append-only, without Return.
Modal and live-window guards precede opening chat; the native field explicitly
becomes first responder. No game message/state writes or successful API stubs.

Original constructor chain 6F336BE0 → 6F56DDE0 → 6F6164E0 sets chat limit127
at field+0x1f0 (diagnostic vtable6F93A7A4). Chat validates encoded bytes, separate
from the generic128-character/256-byte insertion limit. Independent host checks:
127 ASCII accepted/128 rejected;63 CP936 Chinese characters126bytes accepted/
64 characters128bytes rejected; generic128 Chinese characters256bytes retained.

## Verification boundaries

VERIFIED: fresh Chinese/English production UIKit at O2/noLTO on dedicated
simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034. Actual XCTest taps Input,
types, cancels, reopens and sends. Exact16events are Return±, Escape±, Return±,
eight NukeHour bytes, Return±. Logs `build/chat-final-{zh,en}.log`; App peaks28/22.
The system keyboard screenshot was visually inspected. SDL/guest/GameController
boundaries are fixtures; this does not establish full simulator gameplay or
physical Bluetooth/iPad behavior.

OBSERVED: separate full Mac diagnostic game replays those actual UIKit events
through the production native-byte owner dispatch. Inspected
`build/chat-native-replay/shots/chat-submitted.png` shows original NukeHour chat;
reopened-after-send shows an empty original chat editor. All16queue results and
eight WM_CHAR bytes are logged. The diagnostic runtime only admits explicitly
tagged keyboard/native-byte events through the Mac background filter and adds
read-only logs. No production runtime edit.75s internal/90s external watchdog,
48-thread ceiling, peak38, cleaned=true; intentional SIGTERM at deadline,
not normal application exit or match acceptance. Hash receipt and command:
`build/chat-native-replay/{receipt.json,run.py}`.

Eight focused host regressions pass (`build/chat-focused-final/results.json`).
Eight host text mutants, including both chat-byte bounds, are exact KILLED.
Three real UIKit chat mutants are exact KILLED with unchanged production and
restored scratch identities (`build/touch-chat-uikit-mutation/`). The earlier
mutation classification attempt remains logged; confirmed rerun is
`build/chat-uikit-mutation-confirmed.log`. Full ordinary production-bridge UI
regression is `build/chat-full-ui-current.log`; earlier green-named log failed
popup capture and is not passing evidence.

```sh
python3 -I tests/test_ios_touch_text.py
python3 -I tests/test_ios_text_mutations.py
python3 -I scripts/ios/run_bounded.py --seconds 600 --threads 64 \
 python3 -I tests/test_ios_touch_layout_ui.py \
 --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
 --fixtures build/popup-local-ui-fixtures --language zh \
 --production-bridge --chat-interaction
# Repeat with --language en, serially.
python3 -I tests/build_chat_replay.py \
 --events build/touch-layout-ui-A1D7923D-zh-bridge-chat/result.json
```

## Complete iPhoneOS candidate

VERIFIED compiled/linked/local-signed, not installed this phase:
`build/chat-complete-candidate/ReFrozenIOS.app`; binary SHA256
be2ab6106c5875d398605a532774dae825ba6cc6a64370e10b76dac5c9e07cda.
Apple Clang21.0.0 (clang-2100.1.1.101), SDK26.5, arm64 platform2. Actual sampled
commands are O2/noLTO, including generated game, runtime and TouchControls.
94,560 generated functions and required HLE registrars retained; system dylibs
only. Source/flags/signature receipt is beside the App; full link report is
`build/chat-complete-ios-link.json`.59-source comparison changes exactly
TouchControls.mm and TouchTextInput.h; compiled game input manifest unchanged.

```sh
python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 \
 bash scripts/ios/build_game.sh
python3 -I scripts/ios/verify_game_app.py build/ios-game/ReFrozenIOS.app \
 --map build/ios-game/ReFrozenIOS.linkmap --report build/chat-complete-ios-link.json
```

Whole-game optimized SEH and host-preflight remain pending; build success does
not clear either. Physical-device access remains excluded by the user's current
boundary. Current-feature Air, physical Bluetooth,30–60-minute ordinary match,
specified DotA AI match and required device cold save/load are unverified.


## Guard and queue-pressure verification, 2026-11-03

VERIFIED at the production sender/UIKit boundary: a separate `--chat-edge-cases`
fixture rejects the second native text byte after accepting A. Real XCTest Send
then yields exactly Return±, Escape±, Return±, A, Escape±. There is no submit
Return or later B/C/D byte. Empty text cannot send;128 ASCII bytes cannot send;
a backspace to127 re-enables Send. Dead SDL window and an existing presented
controller must emit no Return or new prompt. These are controlled SDL queue
failures, not evidence of actual OS memory pressure or full-game fault recovery.

Five exact KILLED: CHAT-UI-WINDOW, MODAL, VALIDATE, PARTIAL and ABORT.
The latter two respectively continue after failed enqueue or send Return in
place of Escape. Independent edge-order assertions reject both. Baseline passes
first; production hashes unchanged/scratch restored in
`build/touch-chat-edges-uikit-mutation/{results,identity}.json`.
`build/chat-edge-mutations.log`: exit0,239.25s, outer peak15.

The first new-fixture compile lacked its explicit native_text_event header;
`chat-edge-missing-header.log` is retained. Another first selection executed zero
XCTests despite xcodebuild exit0, so the outer fixture timed out; retained
`chat-edge-zero-tests.log` and xcresult summary total0. Enumeration later lists
the class; exact-method selection executes1. The original discovery-cache cause
is unclassified. The runner now requires exactly1 total/passed and0 failures,
in addition to exit0 and the component result. Zero-test runs cannot pass.

```sh
python3 -I scripts/ios/run_bounded.py --seconds 600 --threads 64 \
 python3 -I tests/test_ios_touch_layout_ui.py \
 --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
 --fixtures build/popup-local-ui-fixtures --language en \
 --production-bridge --chat-edge-cases
python3 -I scripts/ios/run_bounded.py --seconds 600 --threads 64 \
 python3 -I tests/ios/touch_text_uikit_mutation_gate.py --chat-edge-cases \
 --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
 --fixtures build/popup-local-ui-fixtures
```

These additions change tests only. The previously signed full-game App remains
identical, subject to its existing physical/optimized-runtime acceptance limits.

Fresh final checks: `build/chat-edge-final-{en,zh}.log` exit0 (26.27/26.17s); ordinary English chat `chat-reviewed-normal-en.log` exit0/24.72s and generic Chinese editor `chat-reviewed-generic-zh.log` exit0/27.87s. Each actual XCTest summary reports exactly one passed test. No production change or physical device access.
