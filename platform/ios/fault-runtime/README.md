# Optimized full-runtime fault fixture

This independent iPhoneOS arm64 App links the actual runtime, five generated
functions and self-authored synthetic PE from `tests/test_ios_fault_runtime.py`.
It enables the opt-in faultable memory boundary; this is not whole-game SEH
acceptance. Each mode needs its own launch because real guest ExitProcess exits
the host process. All execution and validation occurs on the main thread.

Build unsigned from the repository root:

```sh
scripts/ios/build_fault_runtime.sh
python3 scripts/ios/verify_fault_runtime.py build/ios-fault-runtime
```

The App is `build/ios-fault-runtime/ReFrozenFaultRuntime.app`; compile/link
evidence is `build/ios-fault-runtime/build-report.json`. Signing, installation
and device launches are deliberately separate and owned by the device operator.
Use the existing profile/identity and device UDID with `scripts/ios/sign_probe.py
--profile PROFILE --identity IDENTITY --app APP --device-udid UDID`. That helper
currently writes `build/ios-game-entitlements.plist` even for this App.

```sh
xcrun devicectl device install app --device "$AIR" build/ios-fault-runtime/ReFrozenFaultRuntime.app
xcrun devicectl device process launch --device "$AIR" --terminate-existing --console org.refrozen.local.kevin.faultruntime -- --fault-mode=0
```

Launch sequentially for modes 0–17, 32, 33, 40, 41, 65, 73 and 97 (25 total).
An intentional process exit after the report is expected. After all launches:

```sh
xcrun devicectl device copy from --device "$AIR" --domain-type appDataContainer --domain-identifier org.refrozen.local.kevin.faultruntime --source Documents --destination "$RESULTS"
python3 scripts/ios/check_fault_runtime_reports.py "$RESULTS" --expected-build-id "$BUILD_ID"
```

Use BUILD_ID from the verified build-report.json; build IDs bind fixture bytes,
runtime sources and the actual configured optimization flags. The verifier
rejects sources changed between the pre-build stamp and post-build check.
The collector requires the expected ID and identical build/compiler/OS/device
metadata across all reports.

Each launch first atomically replaces its mode JSON with `phase: started` and
`passed: false`. Only `phase: finished` can pass. Reports use schema
`refrozen.optimized-fault-runtime.v1`, with unique run IDs, timestamps, exact
fault/continuation/touch counts, main-thread/HLE-depth checks, compile settings,
runtime gate and exclusions. Per-mode `.log` files append across launches.
The checker accepts reports directly in RESULTS or a copied Documents folder,
and writes nothing. It cannot establish device identity or freshness beyond
reported timestamps; retain device launch/copy evidence externally.

## Verified strict Air run — 2026-10-28

All 25 launches passed for build ID
`fad2286786bbab435147155620e067cabc19630b347dd240efaf70efefd4cc2e`,
with fixture SHA256
`23c23c76587aef18e7f6519cc41a4c1c4223c159777d88d0f7aef29e9204d1d7`.
Root retained reports in `build/device-air-fault-runtime-strict/` and aggregate
`build/ios-fault-runtime/air-strict-summary.json`. Device reports identify iPad,
iPadOS 26.6.2 and clang 21.0.0. This records the actual deployed binary; later
source edits or rebuilds require a new matching build ID and device matrix.

The flags are mixed: Release defaults `-O3 -DNDEBUG -flto=thin`, explicit final
`-O2` on dispatch/HLE/process, and generated code final `-O2` with ThinLTO,
non-call exceptions and frame pointers. Reports embed those actual flag strings.
The strict guest filter validates primary address 0x20000000 and precise
read/write kind, plus nested address 0x21000000/write in nested modes. Counters,
continuation, HLE depth and main-thread execution also pass. These are scalar
fault modes; atomic/HLE raw-memory coverage is separate, and
`whole_game_seh_accepted` remains false.
