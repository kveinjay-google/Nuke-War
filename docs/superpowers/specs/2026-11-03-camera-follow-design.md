# Selection camera follow

Updated 2026-11-04 by explicit user correction: follow intent, mode and strength save automatically across launches and maps. Execution permission and target remain session-only.

Absolute mode centers immediately; buffered mode uses exponential smoothing (half-life 120 ms, configurable 60–300 ms), caps a single elapsed update to 250 ms and snaps teleports beyond 2048 game units. These are our defined semantics, not a claim of Riot’s private implementation.

An opt-in camera lock follows the current local selection. It can be enabled before selecting. One hero/unit is centered directly; a group is centered at the arithmetic mean of its selected unit coordinates. Changing selection changes the target. Empty/invalid selection waits without guest camera calls; leaving the map resets execution only. Manual pan/joystick temporarily suspends following, releasing resumes automatically. Zoom preserves intent. Non-normal command modes, background, settings and edit mode suspend updates. Guest exceptions propagate and latch execution off for that session to prevent repeated failures; explicit toggle or a new map clears the latch.

Use the pinned original TFT 1.26a coordinate conversion and SetCameraPosition on the original UI owner input pump. Preserve the interrupted Ctx and scratch words. Never synthesize orders, edit unit positions, cache unit pointers across ticks, or call the guest from UIKit. Bound iteration to 256 selections and updates to 60 Hz. Invalid selection/coordinates fail closed.

Add bilingual Follow action using existing race artwork, editable placement and palette, active border and accessibility state; settings exposes the same saved toggle. Detailed instructions belong in Controls Help. Default off until enabled by the user. Existing icon visibility/keyboard rules continue to apply.

Validation: production bridge/model fixture at O2+LTO with finite/group/selection/lifecycle/owner/reentrancy/context/scratch/error cases, scratch mutations, existing gesture suites, full iPhoneOS build/link. Static original-interface evidence and compiled tests do not establish real-device behavior. Air validation remains separate.
