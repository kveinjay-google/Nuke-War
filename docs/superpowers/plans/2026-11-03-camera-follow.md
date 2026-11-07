# Camera follow implementation plan

Execute inline under the user's standing direct-execution authorization.

Goal: optional selection camera follow with temporary manual control. User correction 2026-11-04 supersedes the original session-only/unlock behavior below: persist intent automatically; wait for selection; reacquire across maps and after manual movement.
Architecture: read-only bounded selection snapshot, original guest coordinate/camera calls from the owner pump, atomic UIKit controls.
Tech stack: C++20, Objective-C++/UIKit, pinned generated TFT 1.26a, SDL 3.4.18.

- [x] Write and run failing `tests/test_ios_camera_follow.py` for production bridge: default off, one/many selection, empty/invalid, session reset, command targeting, suspension, throttling, context/scratch restoration, reentrancy and errors.
- [x] Implement `CameraFollow.h`, `CameraFollow.cpp`, `CameraFollowModel.h`; add optional owner-pump callback and reset in TouchGameQueue. Include source in iPhoneOS target, keep Mac callback optional.
- [x] Wire bilingual editable Follow action, settings switch and active state in TouchControls; cancel on actual pan/joystick; leave pinch enabled.
- [x] Add scratch mutations for wrong centroid/disabled guards/context restore; validate actual production input emission stops follow only for manual movement.
- [x] Run focused and gesture regression suites; incremental full iOS build under resource watchdog, inspect linked follow symbols and Mach-O platform.
- [x] Save static interface evidence and reproducible commands/status, commit verified change. Run Air only if device and UI authorization permit safe testing; label unexecuted device checks.

Physical Air behavior remains unverified: latest observation was blocked by device lock. No device acceptance box is implied by the completed host implementation steps.

2026-11-04 follow-up: persistent preference restored during validation, immediate save on toggle, session-only availability/manual/fault gates; expanded O2/LTO bridge tests and production UIKit tests cover arm-before-selection, restore, empty selection, new map, manual pause/resume and bounded guest error handling. Settings contains controls; detailed instructions and generic text entry are in Controls Help. Saved gear/collapse positions are clamped below the upkeep strip with a 12-point gap. Final evidence and device outcome are recorded in reference/ios/CAMERA_FOLLOW.md and STATUS.md.
