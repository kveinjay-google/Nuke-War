# Inventory and hardware implementation plan

Goal: normal item drop/use/sale operations through original TFT commands and accessible text/hardware controls.
Architecture: bounded copied inventory leases in CommandPopup, direct-finger inventory gesture in TouchControls, unchanged SDL physical input path.
Tech: C++20, UIKit, GameController, SDL 3.4.18, fixed TFT 1.26a.

1. Add failing host policy and UIKit checks for mouse/keyboard hiding with gear retained and explicit override. Implement policy, reserve-to-default chat entry, and bilingual setting. Run focused model, preferences, UIKit and pinned SDL tests.
2. Add independently constructed six-slot memory and transaction fixtures. Confirm baseline lacks inventory recognition. Implement validated inventory reader and guest-owner dispatch; queue one bounded transaction, reject stale identities, layout, windows, modal/background and failed queue push.
3. Add tap/hold-drag model tests; integrate inventory-only touch ownership and cancel on early drag or second finger. Preserve raw targeting and item-use hotkeys. Run mutation gate and command popup regression.
4. Build full iPhoneOS App with two jobs under existing watchdog, verify actual Mach-O/link map, save evidence. Latest instruction: no real-device actions. Sign locally if available; verify production UIKit in the dedicated simulator and real drop/pickup/use/shop logic in the Mac game. Record unexecuted cases explicitly and continue independent work.
5. Update STATUS and TEST_COVERAGE, review diff and commit verified logical changes locally.
