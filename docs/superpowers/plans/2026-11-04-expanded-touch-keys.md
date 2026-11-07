# Expanded touch keys implementation plan

Goal: complete the approved ten-group and bounded custom-key input coverage.
Architecture: reuse fixed Action registry, preference dictionaries, shared
KeyHolds and existing palette/settings. Primary keys still enter SDL normally.
Tech: C++20, UIKit, SDL3.4.18; unchanged runtime/generated inputs.

- [x] Add failing preference/model and production UIKit assertions for group6–0,
  eight custom slots, extra keys, exact Ctrl+Shift+L order/shared owner/cleanup.
- [x] Extend native key/action tables and validated modifier preferences in
  TouchControls.mm. Use fixed eight entries and hidden reserve defaults.
- [x] Route modifiers through sendKey reference ownership; release primary first
  from actionUp and global lifecycle release; retain long-hold editor behavior.
- [x] Extend settings key picker with three modifier toggles and bilingual help;
  safe-area geometry/reserve/persistence covered by existing layout harness.
- [x] Run host tests, dedicated simulator zh/en and targeted exact mutations.
- [x] Build full iPhoneOS App under existing bounded two-job script. Verify
  actual commands/link map/signature/source receipts. Update evidence and local
  commits. No device discovery, installation, upload or physical claims.

Completed locally; evidence/limits: reference/ios/EXPANDED_TOUCH_KEYS.md.
Visual review caught a truncated custom-chord label; fail-first UIKit assertion,
compact modifier/primary label, retained full accessibility/editor name and
additional exact KEY-UI-COMPACT mutation resolve that case. No physical install.
