# Native portrait repositioning

Goal: long-hold an original hero or idle-worker portrait, drag it, release to
save; a short tap still selects through the original game control. Both HUD
modes use the same controls and persisted normalized centers.

Implementation: sample the pinned original CHeroBar / CPeonBar geometry on the
guest owner, publish copied geometry to UIKit, and use the original layout
anchor functions on the guest owner to reposition controls. No framebuffer
cropping, replacement portrait artwork, or UIKit guest-memory writes.

1. Reproduce missing persistence with `tests/test_ios_touch_preferences_validation.py`.
2. Add bounded portrait sampler/gesture tests, then implement native anchors,
   delayed tap ownership, hold/drag/cancel and normalized persistence.
3. Verify original game rendering and hit tests on Mac, production UIKit input
   harness where available, focused regressions and exact-text mutation kills.
4. Build the full iPhoneOS target using the existing cache, record evidence and
   commit. No device installation is part of this request.

Acceptance: 550 ms hold enters move; pre-hold movement over 12 pt cancels;
multitouch and app deactivation never emit selection/orders. Release saves,
cancel restores the previous center. Stale/hidden/replaced portraits cannot be
clicked. Seven original hero slots and the idle-worker control have separate
positions. Reset layout restores their default centers. Placement leaves
space below the top information bar and inside the safe game viewport.


Completed locally: original native anchor/sampler, gesture ownership, separate
persistence, cancellation/reset, safe bounds and detached minimap exclusion on
drop/restoration. Six focused O2 regressions, 54 exact mutants, bilingual UIKit
and full iPhoneOS O2 link/sign checks pass. Mac original rendering/hit evidence
retained. No device installation; physical gestures remain unverified. Recovery:
reference/ios/NATIVE_PORTRAITS.md and build/portrait-delivery28/receipt.json.
