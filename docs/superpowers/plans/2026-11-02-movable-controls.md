# Movable controls and restored model-top command popup

User authorizes implementation and simulator tests; no real-device installation/control.

Design: retain the current racial artwork, command semantics and original HUD. Use stable
layout IDs for settings, collapse, group tabs, editor controls and the catalogue; persist
normalized safe-area centers, clamp complete rectangular controls after rotation. Catalogue
opens at screen center in the central lane, with a dedicated draggable title bar, close
button and a persistent reopen button. Keep editor controls recoverable above the catalogue.
Do not guess the building roof from a screen tap: observe the original world camera and
project the original model bounds; retain the 0.5 cm clearance and fail closed for stale data.

1. Add failing preference/real UIKit regression tests for utilities and catalogue position.
2. Implement shared rectangular placement, stable IDs and editor-only pan handling.
3. Trace the missing popup through original generated instructions and local runtime evidence;
   add an independent fixture reproducing any wrong offsets/conventions before fixing it.
4. Run focused O2 sanitizers and mutation gates; simulator UIKit on iPad/iPhone zh/en,
   including recreation, rotation, button movement and model-top clearance.
5. Full iPhoneOS link locally, save logs/state and commit scoped verified work. No iPad install.

Results: steps1–3 completed; step4 O2 native gates and 19/19 popup mutations pass.
Actual iPad UIKit simulator zh/en passes for all 41 actions+7utilities; internal
phone/landscape/portrait sizes also checked. Separate phone simulator not booted.
Real Mac game confirms selected town hall and worker capture after current-sequence
extent repair. Three iPhoneOS O2/no-LTO objects compile. Step5 full relink deferred
by startup disk below 10 GiB safety threshold; old App is stale. Dedicated simulator
shut down, no device touched. Evidence/recovery: reference/ios/TOUCH_LAYOUT_POPUP.md.
