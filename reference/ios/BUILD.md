# Reproduce the current probe

From repository root on an Apple Silicon Mac with Xcode, CMake, Ninja and XcodeGen:

```sh
bash scripts/ios/bootstrap_sources.sh
bash scripts/ios/build_probe.sh
/opt/homebrew/bin/python3 -I tests/test_ios_stack.py
/opt/homebrew/bin/python3 -I tests/ios/check_stack_mutation.py
```

`RF_PROFILE` and `RF_SIGN_IDENTITY` optionally select an existing ordinary profile
and matching identity for build_probe.sh. Otherwise build is unsigned. The signing
script checks Bundle ID compatibility; keep all profile/entitlement outputs local.

Install only to an explicit selected device. Current main target is Air M4,
UDID `<DEVICE_UDID>`; historical mini 6 evidence stays separate:

```sh
xcrun devicectl device install app --device "$DEVICE_ID" --timeout 60 \
  build/ios-probe/Build/Products/Debug-iphoneos/ReFrozenProbe.app
xcrun devicectl device process launch --device "$DEVICE_ID" --timeout 20 \
  --terminate-existing org.refrozen.local.kevin.ipadprobe
mkdir -p build/device-report
xcrun devicectl device copy from --device "$DEVICE_ID" --timeout 20 \
  --domain-type appDataContainer --domain-identifier org.refrozen.local.kevin.ipadprobe \
  --source Documents --destination build/device-report
```

Reports contain VM call details, sampled physical footprint, stack stages, GPU
format support and observed input/lifecycle events. Launch through Xcode and
through the home screen must be recorded separately. Avoid interpreting queued
audio as proof of audible output.

Game preparation accepts explicit owner source and converter archives. It requires
new output, verifies cores before writing, and never modifies the original:

```sh
/opt/homebrew/bin/python3 -I scripts/ios/prepare_local_game.py \
  --source "$OWNER_INSTALL" --core-zip "$CORE_126_ZIP" \
  --crt-zip "$CRT_124E_ZIP" --out game/ios-input-126a
bash scripts/ios/lift_local.sh game/ios-input-126a game/generated/ios-126a
```

Choose a new generated path for each run. The lift script refuses replacement,
then runs the mandatory audit. The existing eleven-module lift now has full
Ghidra instruction/noncode evidence and HARD PASS; exact command, counts and
list hashes are in ANALYZER_FINDINGS.md. Reuse only for unchanged lift inputs
and generated code. Data compatibility and real execution are separate gates.

Signal prerequisite test (Debug passes; `--optimize` is a known failing reproducer):

```sh
/opt/homebrew/bin/python3 -I tests/test_ios_fault.py
```

Independent instruction evidence can be generated with local Ghidra 12.2 and
JDK 25 via `scripts/ios/audit_instructions.sh`. It serializes modules, caps the
JVM CPU count at 2, heap at 6 GiB, and each analysis at 20 minutes (external
30-minute timeout / 96-thread ceiling). It does not update pinned functions or
jump tables. Copy resulting instruction/noncode files into the matching lift
symbol directory and rerun validate_lift.py; analysis differences must be
investigated, not waived.


For the checked Ghidra archive on Apple Silicon, build its bundled native
headless decompiler before auditing (no global installation):

```sh
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 900 --threads 32 \
  make -C tools/ghidra_12.2_PUBLIC/Ghidra/Features/Decompiler/src/decompile/cpp \
  -j2 ghidra_opt 'ARCH_TYPE=-arch arm64' 'ADDITIONAL_FLAGS=-mmacosx-version-min=13.0'
```

Copy ghidra_opt to a new
`Ghidra/Features/Decompiler/build/os/mac_arm_64/decompile` under that local
installation. Preserve any existing file for inspection. This builds the
headless decompiler only, not all GUI/debugger native components. Select a new
evidence directory when retrying an incomplete analysis. Test the audit gate:

```sh
/opt/homebrew/bin/python3 -I tests/test_ios_audit.py
```


## Full iPhoneOS App

```sh
bash scripts/ios/build_target_media.sh
bash scripts/ios/build_game.sh
python3 -I scripts/ios/verify_game_app.py build/ios-game/ReFrozenIOS.app \
 --map build/ios-game/ReFrozenIOS.linkmap --report build/ios-game-link-report.json
python3 -I scripts/ios/sign_probe.py --app build/ios-game/ReFrozenIOS.app \
 --profile "$RF_PROFILE" --identity "$RF_SIGN_IDENTITY" \
 --device-udid <DEVICE_UDID>
```

The build uses existing local generated code and target caches. See
DEPENDENCIES.md for source pins, separate prefixes and SDK settings. Compile
and link success do not mean the game's menu appeared. Initial bootstrap logs
are in the App's `Library/Application Support/refrozen-startup.log`; the App
verifies actual static HLE handlers and generated count before input checks.
`Documents/Game` must contain the matching owner copy. The bundled stamp is
PENDING unless an explicit host compatibility certificate passes; no key or
resource data is bundled in the repository. This is a minimal integration
entry, not a completed atomic import UI or lifecycle/input adaptation.

The optimized exception prototype stays opt-in/OFF for this initial App;
FAULT_RUNTIME.md explains covered generated operations and unverified paths.
The original `tests/test_ios_fault.py --optimize` failure remains a diagnostic
control, not an accepted Release configuration. Main-screen launch, audible
sound and gameplay require separate actual-device evidence.
