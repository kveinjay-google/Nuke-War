# Expanded touch keys — approved coverage continuation

Implement the approved TOUCH_COMPLETION_PLAN custom-key/ten-group scope inline.
Preserve current icon art, movable palette and ordinary original SDL delivery.

- Complete groups6–10 using original keyboard6,7,8,9,0. Start hidden; add from
  existing palette, drag/hide/save normally. Assign+number emits Ctrl/number in
  the existing shared-owner order. Do not remap existing group1–5 positions.
- Eight bounded custom slots start in reserve. Rebind A–Z,0–9,F1–12, original
  keypad, navigation and ordinary editing keys in existing settings. Each slot
  optionally adds Ctrl/Shift/Alt (mask0–7) to its pulse. Existing sticky modifier
  buttons remain available for world clicks and held combinations.
- Acquiring modifiers precedes primary down; primary up precedes modifier ups.
  Shared references prevent one chord releasing another owner. Edit, background,
  modal, hide and hardware transitions release everything. No primary latches
  or repeating timers, no runtime/game-state writes. Fixed long hold stays edit.
- Existing preferences remain compatible. Unknown action/key, non-integral masks,
  negative masks and masks above7 are removed. Max8 slots, max3 modifiers each;
  finite static action table bounds allocations. Bilingual UI; no hotkey subtitle
  on ordinary controls. Custom labels identify configured key/chord itself using
  compact modifier symbols and short key names; editor/accessibility retain the
  full chord to avoid truncation inside the reserved label strip.

Acceptance: fail-first O2 host preference/model tests and production UIKit
original event order/overlap/lifecycle/recreation in dedicated zh/en simulator;
exact mutation kills for changed routing/validation/cleanup. Full iPhoneOS
O2 link/source identity/signature locally, no physical device activity/upload.
Original map-specific responses and physical touch/keyboard stay unverified.
