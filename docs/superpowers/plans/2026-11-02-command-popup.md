# Selected-object command popup implementation

Goal: show the actual TFT command grid beside a directly selected unit/building, with touch-sized targets and original command handling.

Architecture: retain the original HUD. Read the pinned 1.26a CGrid/layout rectangles and selection identity on the guest/render owner. Copy only the command grid ROI at most 4 Hz. UIKit displays the original pixels in a 4x3 panel, approximately 28pt above the selected touch anchor, clamped to the safe map area. Commands cross a value-only SDL event and are revalidated on the window owner before the original wndproc receives mouse messages. No game-state command synthesis, shortcut guesses or new game assets.

Alternatives considered: moving the original CGrid would remove the bottom-right UI; maintaining a separate ability database would duplicate game logic and lose mods/disabled-state fidelity. ROI mirroring preserves the original behavior and art at a measurable readback cost.

Safety: exact selection index/generation and command-page snapshot must still match. One outstanding request, consumed once, maximum 750ms image age. Hide during settings/editing, keyboard use, background, deselection, targeting and camera movement. Default hook is null on other platforms. Readback is confined to a single frame/device lifetime; no asynchronous ticket survives device destruction.

- [ ] Write model tests for actual column/row addressing, original float rectangles, selection identity, malformed pointers/NaN, geometry and stale single-use requests; observe RED.
- [ ] Implement CommandPopupModel.h and test at O2 with sanitizers.
- [ ] Add production bridge: native selection observer, bounded ROI publication, owner-thread validated command forwarding. Test original message sequence and context restoration, stale-page/selection/expiry rejection.
- [ ] Add UIKit panel and lifecycle integration. Reuse original command artwork, no shortcut labels. Keep every command target >=44pt.
- [ ] Save runtime patch 0050; run focused regression and mutation gate, then full optimized iPhoneOS build/link checks.
- [ ] Sign/install on Air only, if available; verify building production, worker build submenu and target handoff. Record actual evidence and remaining limitations.

Acceptance does not substitute model tests for real game tests. Initial anchor is the object pick location; camera gestures close it until the next object tap. Continuous following of a moving unit requires separately verified world projection and must not be claimed by this first implementation.
