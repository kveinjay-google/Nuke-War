# Nuke War public source

## Provenance and scope

| Item | Version |
|---|---|
| Public repository | https://github.com/kveinjay-google/Nuke-War |
| Project website | https://nukehour.com |
| reFrozen baseline | c35e24bef1c6a34b4d715aa85a4952005811489e |
| Initial local source snapshot | 43ff8e6005adcd1dc1bfc432c7f7464579bb9d50 |
| Historical build 8 runtime source | 2c26dcd327bb64afb4b9eaed62b17c5cd4c0ee51 |
| iOS snapshot | 0.1.0 (24), 2026-12-13 |
| x86recomp base | ad1b16b30b3cc049e47a1ebbf96e8066b32191e1 |
| Full runtime SDL | 3.4.18 |
| Separate diagnostic probe SDL | 3.2.24 |
| FFmpeg target source | 8.1.1 |
| LLVM Demangle | 23.1.4, pinned blob inventory in config/ios/llvm-demangle.json |
| Last full target toolchain | Xcode 26.6 / 17F113, iPhoneOS SDK 26.5, minimum iOS 16.0 |

## Build 24 source update

The public history retains the upstream baseline and the first iOS snapshot.
This update consolidates the working sources used for build 24, including
changes outside the local commit history. Only the public iOS target and its
shared dependencies are in scope. Private device reports, signing materials,
game files and generated modules stay local. Supply your own device ID with
`--device-udid` and set `RF_TEAM_ID`, `RF_SIGN_IDENTITY` and `RF_PROFILE_UUID`
for acceptance builds.

Use a fresh dependency checkout. The setup script skips patch application
when the local x86recomp branch already exists. All 106 patches were replayed
in filename order against the pinned base. The resulting src tree and top-level
CMakeLists.txt matched the local build inputs. Patch 0105 contains only the
status-bar change relative to 0104. The SDL timing patches live in patches/sdl3.
StormLib 9.40 is fetched by CMake for map import with a pinned SHA-256.

The public export passed the portable checks below and focused speed preference,
SDL pointer, persistence, cursor and runtime tests on macOS. The SDL test used
an existing host SDL build. The full signed build used local licensed inputs.
The historical STATUS and TESTFLIGHT files are retained as dated records.

## Building on an Apple Silicon Mac

Install Xcode with its command-line tools, Homebrew Python 3, CMake, Ninja,
XcodeGen, Ghidra and JDK as required by the referenced preparation scripts.
Use separate host and iPhoneOS prefixes. Keep the fixed recompiler version and
all ordered patches. Begin from the repository root.

```sh
git clone https://github.com/kveinjay-google/Nuke-War.git
cd Nuke-War
bash scripts/setup_tools.sh
```

Read [BUILD.md](BUILD.md), [DEPENDENCIES.md](DEPENDENCIES.md),
[ANALYZER_FINDINGS.md](ANALYZER_FINDINGS.md), and
[STARTUP_RELEASE_GATE.md](STARTUP_RELEASE_GATE.md) before building the game.
The exact dependency archive hashes and source URLs are retained in the scripts
and dependency guide. Download the named source archives to
`tools/macos-deps-archives` before the dependency builds.

Prepare an isolated TFT 1.26a copy from your own legally obtained installers or
compatible installation. Preserve the original installation read-only. The
native installer and local preparation commands are described in the upstream
README and BUILD.md. CD keys are supplied locally. Generate the Ghidra instruction
and noncode evidence, then lift all eleven modules and require full structural
HARD PASS with the pinned manifests. Use a fresh local output directory.

```sh
bash scripts/ios/build_macos_graphics.sh tools/macos-deps-archives "$PWD/tools/macos-graphics" macos
bash scripts/ios/build_macos_graphics.sh tools/macos-deps-archives "$PWD/tools/ios-graphics" ios
/opt/homebrew/bin/python3 -I scripts/ios/fetch_llvm_demangle.py tools/llvm-demangle-23.1.4-connected
bash scripts/ios/build_target_media.sh
```

Build and run the matching Mac baseline as described in DEPENDENCIES.md. Review
resource compatibility and generate your own passing startup evidence using the
existing startup gate tools. Certificates from another owner's input/evidence
set are unsuitable. An ordinary build remains launch-pending until its own
certificate passes the gate. The known optimized fault reproducer and the
remaining full-runtime exception gates stay applicable.

Use the freshly generated directory explicitly on a new build cache. The emitter
and runtime must agree on faultable-memory mode. Existing caches reject
conflicting overrides. For the final target and verification commands use
BUILD.md and the actual locally generated paths.

```sh
RF_GENERATED="$PWD/game/generated/ios-126a-atomic" RF_FAULTABLE_MEMORY=ON   bash scripts/ios/build_game.sh --certificate "$STARTUP_CERTIFICATE"
python3 -I scripts/ios/verify_game_app.py build/ios-game/ReFrozenIOS.app   --map build/ios-game/ReFrozenIOS.linkmap --report build/ios-game-link-report.json
python3 -I scripts/ios/sign_probe.py --app build/ios-game/ReFrozenIOS.app   --profile "$RF_PROFILE" --identity "$RF_SIGN_IDENTITY" --device-udid "$DEVICE_ID"
xcrun devicectl device install app --device "$DEVICE_ID" --timeout 60   build/ios-game/ReFrozenIOS.app
```

Extended virtual addressing requires a device/system/profile that actually
supports the official capability and the corresponding explicit signing option.
Choose your own development Bundle ID and matching profile when building a fork.
The official distribution helper retains Nuke War's publisher identifiers.
Import the matching owner game files through the launcher after installation.
The imported resources must match the game code compiled into the App.

A fresh public checkout was checked with the portable source/CLI/license tests.
The complete iPhoneOS build evidence refers to the original local source build
and its ignored game/dependency caches. A clean-room end-to-end game rebuild
from this public checkout has not been performed.

## Portable publication checks

```sh
python3 -I tests/test_ios_public_cli.py
python3 -I tests/test_ios_dvt_result.py
python3 -I tests/test_ios_dvt_attachments.py
python3 -I tests/test_ios_player_sequence.py
python3 -I tests/test_ios_launcher_licenses.py
bash -n scripts/ios/build_target_media.sh
```

The license test skips the configuration check for an absent local FFmpeg build.
Its retained license texts and recorded hashes are still checked. Gitleaks 8.30.1
was used on the reachable public Git history. Its one inherited finding is a
synthetic installer-test string in tests/test_font_keydata.py, documented by its
exact fingerprint in .gitleaksignore. Original and generated game code, game
resources, maps, credentials and device reports remain excluded by Git rules.

## Remaining acceptance gates

The iPhone 12 Pro / iOS 16.2 mouse placement crash awaits device diagnostics.
The App now exports persistent diagnostic logs from the launcher. Full optimized
exception semantics, cold-start save/load, normal offline match completion and
the specified DotA AI match remain pending. Menu observations, source checks,
linking and TestFlight delivery are recorded separately in STATUS.md.
