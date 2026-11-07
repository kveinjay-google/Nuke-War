# Camera Mode Guard Implementation Plan

Goal: keep single-finger camera gestures out of non-selection game modes.
Architecture: read-only pinned state helper in TouchSelection.h, used by the
actual singlePanAt handler. No guest writes or runtime protocol changes.
Tech: C++20, UIKit Objective-C++, Apple Clang O2.

- [x] Add host snapshot tests with named failures and demonstrate missing guard.
- [x] Implement bounded mode snapshot and wire actual handler.
- [x] Run optimized tests and standard isolated mutation coordinator.
- [x] Build full cached iPhoneOS target with one job, verify link and signing.
- [x] Record scope/evidence and commit only this change.
