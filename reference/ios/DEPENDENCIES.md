# Native dependency builds

Mac and iPhoneOS use separate prefixes and CMake trees, even on the same arm64
Mac. `build_macos_graphics.sh` accepts a third `macos` (default) or `ios` argument.
It validates the four archive hashes from the release recipe before extracting,
requires a new absolute prefix, keeps source/build logs, and uses two workers
with an external 30-minute / 64-thread ceiling per dependency build.

Source archives (names and SHA-256 pins in scripts/release/build_deps.sh):

| Archive | Source |
|---|---|
| glslang-16.6.0.tar.gz | https://github.com/KhronosGroup/glslang/archive/refs/tags/16.6.0.tar.gz |
| spirv-tools-vulkan-sdk-1.4.363.0.tar.gz | https://github.com/KhronosGroup/SPIRV-Tools/archive/refs/tags/vulkan-sdk-1.4.363.0.tar.gz |
| spirv-headers-vulkan-sdk-1.4.363.0.tar.gz | https://github.com/KhronosGroup/SPIRV-Headers/archive/refs/tags/vulkan-sdk-1.4.363.0.tar.gz |
| spirv-cross-vulkan-sdk-1.4.363.0.tar.gz | https://github.com/KhronosGroup/SPIRV-Cross/archive/refs/tags/vulkan-sdk-1.4.363.0.tar.gz |

Download to a new local archive directory, preserving partial downloads for
inspection. The script checks bytes, not just filenames. Example from repo root:

```sh
bash scripts/ios/build_macos_graphics.sh tools/macos-deps-archives "$PWD/tools/macos-graphics" macos
bash scripts/ios/build_macos_graphics.sh tools/macos-deps-archives "$PWD/tools/ios-graphics" ios
```

Mac builds include glslangValidator and spirv-cross executables for build-time
shader generation. iPhoneOS builds disable these executables and compile target
libraries against iPhoneOS SDK 26.5 with deployment minimum 16.0. No Mac library
from these prefixes may be linked into the iPhoneOS app.

The LLVM Demangle subset is pinned to LLVM 23.1.4 commit
7a941dfb2877a0b8cf30323fefa85ad019e0b0f5. Its fourteen source/header Git blob IDs
are recorded in config/ios/llvm-demangle.json. This avoids downloading all LLVM.
The fetcher checks every blob and writes a local SHA-256 manifest; it refuses
existing output. Direct fetching encountered HTTP 429 in this session; the
connected GitHub reader supplied the same files, verified against all fourteen
pinned blob IDs. The initial partial directory remains preserved.

```sh
/opt/homebrew/bin/python3 -I scripts/ios/fetch_llvm_demangle.py tools/llvm-demangle-23.1.4
cmake -S platform/host/demangle -B build/macos-demangle -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DRF_LLVM_SOURCE="$PWD/tools/llvm-demangle-23.1.4" \
  -DCMAKE_INSTALL_PREFIX="$PWD/tools/macos-llvm" \
  -DCMAKE_OSX_ARCHITECTURES=arm64 -DCMAKE_OSX_DEPLOYMENT_TARGET=14.0
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 300 --threads 32 \
  cmake --build build/macos-demangle --parallel 2
cmake --install build/macos-demangle
```

The actual local source path used `tools/llvm-demangle-23.1.4-connected` after
the direct-download failure. For the initial Mac baseline only, SDL 3.4.18 and
FFmpeg are discovered from Homebrew. They are not iPhoneOS dependencies. Their
versions and evidence are in STATUS.md. The iOS probe retains its separate SDL
3.2.24 source pin; full runtime now uses SDL 3.4.18 in the separate iOS media prefix (below).

Mac baseline configure (generated code remains ignored and local):

```sh
cmake -S . -B build/macos-baseline -G Ninja -DCMAKE_BUILD_TYPE=Debug \
  -DRECOMP_LLVM_ROOT="$PWD/tools/macos-llvm" \
  -DCMAKE_PREFIX_PATH="$PWD/tools/macos-graphics;/opt/homebrew" \
  -DRECOMP_GLSLANG="$PWD/tools/macos-graphics/bin/glslangValidator" \
  -DRECOMP_SPIRV_CROSS="$PWD/tools/macos-graphics/bin/spirv-cross" \
  -DREFROZEN_GENERATED="$PWD/game/generated/ios-126a"
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 \
  cmake --build build/macos-baseline --target refrozen --parallel 2
```

Compilation is separate from permission to accept the generated code: resolve
Ghidra analyzer findings, obtain the mandatory full lift HARD PASS, and validate
MPQ patch/key compatibility before running the game. No menu, map or match has
been verified by dependency compilation.

For iPhoneOS the script explicitly adds its target install prefix to
CMAKE_FIND_ROOT_PATH, so glslang can discover the target SPIRV-Tools package
under iOS CMake search rules. The first failed configure and subsequent
configure/build logs are retained locally. All four dependency builds now
pass for both platforms. The full Mac executable also links successfully;
this does not establish a working menu or data compatibility.


## Full iPhoneOS target media and App (2026-10-28)

`bash scripts/ios/build_target_media.sh` builds SDL 3.4.18 and FFmpeg 8.1.1
against iPhoneOS SDK into `tools/ios-media`, and builds the same pinned LLVM
Demangle source separately into `tools/ios-llvm`. SDL source archive SHA256:
`9c75cf16330322c217dedd2e0609f1124f1b54b8633e763467b4684d0f4334a3`.
FFmpeg source archive SHA256:
`b6863adde98898f42602017462871b5f6333e65aec803fdd7a6308639c52edf3`.
The latter is checked against the retained Homebrew 8.1.1 formula source pin;
only source versions are shared with Mac. Target libraries are rebuilt.

FFmpeg enables real MP3/Bink audio/video codecs, Bink demuxing and the file
protocol; networking, programs and automatic host dependency discovery are
absent. Its build system rejects spaces in source/build paths. The script
validates a checkout-specific symlink at
`$HOME/.cache/refrozen-ios-workspace`; the prefix still names this
checkout's iOS libraries. Initial space-path configure failure is preserved.
Both media builds use two jobs and explicit time/thread ceilings. Logs remain
under `build/ios-sdl-runtime`, `build/ios-ffmpeg`, and `build/ios-demangle`.

`bash scripts/ios/build_game.sh` reuses the existing generated code and caches.
Before stamping or configuring, build_settings.py reads REFROZEN_GENERATED and
RECOMP_FAULTABLE_MEMORY from the existing cache. Incomplete caches and conflicting
explicit RF_GENERATED/RF_FAULTABLE_MEMORY overrides fail without changing it.
A fresh cache defaults to ios-126a-atomic and faultable memory ON; this selects
the current implementation, not a passing exception-correctness claim.
It confines pkg-config to iOS media, uses only target dependency prefixes,
passes Mac shader tools as explicit executable paths, and disables host tools,
tests, dynamic runtime libraries and IPO in the iOS target. SoftFloat source
is shared, its objects are target-built. `platform/ios/game` builds all real
runtime/HLE libraries, generated object files, upstream game main and SDL/UIKit
entry together. No empty runtime/API implementation replaces a missing library.
The resulting App is local and ignored: `build/ios-game/ReFrozenIOS.app`.

Build-time shaders receive `--msl-ios`; runtime SPIRV-Cross selects the iOS MSL
platform. Separate fixed-function vertex/fragment MSL outputs compile with the
actual iPhoneOS Metal compiler (`build/ios-metal-check/*`). A first test-harness
attempt to combine both independently named main0 stages into one metallib
failed; separate stage libraries match the runtime contract and pass.

Input stamp generation streams all fifteen owner input files (including War3xLocal.mpq), compares them to
the preparation manifest, and bundles hashes only. The App requires a matching
sandbox copy and an explicit passing host certificate before guest execution;
registry/bootstrap evidence alone does not satisfy this gate. Files/Finder
exposes Documents/Game; settings/logs use Application Support. Original owner
installation remains read-only. No profile, keys, resource bytes or generated
code are committed.


The wrapper explicitly pins `REFROZEN_GENERATED` to the directory whose local
`lift-provenance.json` is verified before configuration. After the full audit
was rerun successfully, this existing cache was sealed with `--mode adopted-cache`;
this records adoption, not a fresh lift. Future lift_local.sh runs seal immediately
after its successful audit. The seal binds eleven PE module hashes, the exact
C++ file inventory/hashes and validator report hash; changed code, modules or
report are rejected. `tests/test_ios_input_stamp.py` covers tampered code and
reprepared input rejection. A passing certificate may be forwarded explicitly:
`bash scripts/ios/build_game.sh --certificate /absolute/local/certificate.json`.
The certificate is a host acceptance record, not a substitute for device tests.


## Historical ordinary-signing address-space blocker — 2026-10-28

All pinned target libraries and the full App compile/link; a new library build
is not the immediate Air blocker. The0030 bootstrap preserves256MiB worker
stacks and reaches10successful mmap operations (9active/peak) before ENOMEM
on attempt11. The newest session in
`build/ios-game-air-vm-diag-startup.log` records26–32task threads and
approximately253–255MB RSS during failures. Its427.5GB task_vm includes
system reservations and is not an available-VA or physical-memory limit.
Guest4GiB reservation and host stacks coexist; exact usable VA capacity is
still unmeasured. Subsequent signal-stack allocation also fails.

The isolated official Extended Virtual Addressing capability harness is
**locally BLOCKED by provisioning profile capability**, not by a compile
error or an observed account authentication failure.
`build/ios-extended-va-signing/report.json` records three bounded automatic
signing attempts, exit65, with the selected wildcard development profile
missing both the capability and
`com.apple.developer.kernel.extended-virtual-addressing` entitlement.
The harness has not been installed and normal game signing is unchanged.

Next dependency action: enable that official capability for the existing
explicit game App ID through Xcode/Apple Developer and regenerate a matching
development profile, rerun the isolated signing harness, then verify actual
signed entitlement/profile agreement before another bounded full-App run.
Do not shrink stacks, bypass signing, or repeat an unchanged failing launch.
This capability experiment does not itself certify game memory demand,
menus, gameplay or Release SEH. Earlier plain4GiB probe reservations remain
valid for their small probe workload only.


## Current official Extended VA dependency — resolved for observed startup

The prior profile-capability blocker is superseded by an official portal
profile:9CKX69N7A8, `reFrozen Air M4 Extended VA 20261028`. Xcode downloaded
it to its profile cache;
`build/ios-extended-va-signing/downloaded-profile-report.json` confirms the
explicit game App ID,Extended VA=true,Air UDID,and matching development
certificate. Private signing materials remain local. The old harness exit65
report remains historical evidence for the earlier wildcard profile.

root signed,installed,and launched the same complete App with the matching
official profile. `build/ios-game-air-eva-startup.log` and
`build/ios-game-air-eva-booty-startup.log` now reach27cumulative successful
256MiB worker mappings,26active/peak,passing the old attempt11ENOMEM point.
This resolves the observed startup mapping dependency for this configuration;
it is not a measured system VA limit or a long-session memory acceptance.
The separate guest4GiB reservation and256MiB host stacks remain intact.

root visually confirmed actual Chinese menu
`build/ios-game-air-eva-menu.png` and Booty Bay terrain/five peasants/HUD
`build/ios-game-air-eva-booty.png`. These are resource-loading/rendering
evidence. Air normal-input gold harvesting is now observed at500→530→560
(`build/ios-game-air-eva-controls2-status.png` and
`build/ios-game-air-eva-harvest-later.png`); actual finger touch,audible audio,home-screen cold startup,
save/load,complete match,DotA,and whole-game SEH remain unaccepted.
Next dependency checks should preserve this explicit capability/profile
match; current signing-script changes remain uncommitted.


The harvesting evidence is from the currently installed earlier complete App.
The complete-game atomic-emitter/cache rebuild is still in progress and has
not inherited this device observation. Patch0032 already has host helper and
real-runtime25-mode ExitThread signal-stack lifecycle evidence; physical
device restoration/release remains a separate gate. Ten-minute map operation,
whole-game SEH,and complete-match acceptance remain pending.

## Current delta — 2026-10-28 11:15

Historical atomic-cache rebuild-pending text above is superseded:242cpp relift and fulliOSApp linked/installed; Air normal Booty match reached13:16 normal defeat/score/menu. Current fixed x86recomp base unchanged; patchchain0001–0033 matches193livefiles. FulliOSruntime0033 rebuilt9.99s/2jobs using existing target dependencies, actual generatedO2/LTOOFF. Air112alignedatomic fixturePASS does not accept whole-gameSEH. Current fullAppSHAef592a3e2d181c6a5fe50f99201897ccade24f70bff9f27d0590e153492324e4; HLEphysical/savecoldload/homeicon/audio remain pending.

## Current delta — 2026-10-28 12:05

Fixed engine/lifter versions unchanged. Patch0034 accepts legal
MB_PRECOMPOSED only for supported legacy codepages; UTF8 restrictions remain.
Fresh base+0001–0034 matches193livefiles exactly
(build/patch-chain-check-v7-report.json). Complete iOS App rebuilt7steps4.28s
2workers, signed/strictlink94560functions/installed/startedAir. SHA256
711a574d92cbbbfd267c915f2d77ca08355cdaec6f59bc00d8111e54a00727d2,
UUID14A547B9-FE3B-357B-A56D-765BFD582FE3; recorded actual generatedO2/LTOOFF.
Root real-HLE locale enUS and zhCN testsPASS. AirLoadlist now shows actual
air9f/hle33a/air1 names. Save-state restoration still under verification.
Air67realHLEfixture strictPASS from prior0033build remains scoped evidence,
not upgraded to newbuild wholeSEH.

## 2026-10-28 touch integration

Pinned versions unchanged; patch series now0001–0036.0035 adds complete
CriticalSection guest access preflight;0036 iOS-only SDL absolute touch handling
under relative mode. Runtime SDL remains3.4.18. Native UIKit controls compile
with ARC as part of ReFrozenIOS, linked to the full runtime/generated code;
there is no alternate game implementation or empty runtime substitute.
Air install evidence:`build/ios-game-install-touch-controls-final-air.json`.

2026-10-28: additive 0037-platform-registry-overrides.patch keeps the same pinned
x86recomp revision and prior 0001–0036 patches. It adds an explicit per-launch
DWORD override list (empty for existing callers) after persisted registry load.
iOS owns only Warcraft III\Video reswidth/resheight, initialized from the
reported native display pixels in landscape. No Mac/iOS dependency upgrade.

2026-10-28: additive `0038-wave-deferred-buffer-streaming.patch`, same pinned
x86recomp/SDL 3.4.18. winmm waveOut retains guest pointers and streams the
next two device periods (+16 input history frames), preserving queued Miles
updates. Host -O2 regression and Air CoreAudio PCM evidence: `AUDIO_FINDINGS.md`.
No generated game code or dependency version changes.


2026-10-28: additive `0039-unaligned-atomic-guest-preflight.patch`, pinned
x86recomp revision and patches 0001–0038 unchanged. The unaligned 32/64-bit
fallback now synchronously checks the complete operand for guest RW access
before its existing atomic primitive, reusing the CS/Interlocked revalidation
contract outside host locks. It preserves the global raw-HLE-fault guard.
This does not accept cross-page atomicity, overlapping concurrent unaligned
operations, concurrent VM changes or whole-game SEH. Mac runtime effective
-O2 / ThinLTO (last optimization option wins); generated tests -O2 / LTO.
Apple Clang 21.0.0 (clang-2100.1.1.101). Commands captured in
`build/atomic-preflight-runtime-commands.json` and
`build/atomic-preflight-ios-generated-command.txt` (iOS -O2, LTO off).
Full fixed-base sequential 39-patch replay matches all 60 patched files:
`build/patch39-replay-report.json`. Full iOS rebuild is in progress; no new
installed-device acceptance is implied.

## Host-only StormLib lookup (2026-10-29)

`scripts/native_install.py` and its importing map tools now resolve host
StormLib through `scripts/host_stormlib.py`: packaged `lib/libstorm.dylib`,
then existing `tools/macos-stormlib/lib/libstorm.dylib`, then Homebrew. Only
regular files (including file symlinks) qualify; failure lists checked paths.
No iOS prefix is searched. Both Mac kit recipes include the helper. Pinned
library, build caches and game files are unchanged. Actual development and
minimal packaged `native_install.py --help` passed; this is not a fresh full
kit build or installer extraction acceptance. Read-only common.j extraction
from the existing isolated game's War3Patch.mpq succeeded.

For read-only Ghidra in this workspace the actual JDK is
`tools/jdk25/jdk-25.0.5+8/Contents/Home` (Temurin25.0.5+8), not the absent
Homebrew openjdk@25 prefix. Fixed Ghidra12.2 and bounded maxcpu1/2GiB settings
were reused; no dependency upgrade.

2026-10-29: additive `0040-bc-texture-decode-fallback.patch`; fixed x86recomp base unchanged, patches0001–0040 replayed successfully from ad1b16b30b3cc049e47a1ebbf96e8066b32191e1. SDL3.4.18 and iPhoneOS dependency prefixes unchanged. CPU BC fallback is header-only, no added library. Full iPhoneOS link/sign verified; no device validation this phase.

2026-10-29: additive0043-native-touch-test-input.patch, same ad1b16b fixed base and SDL3.4.18. Adds opt-in scripted UIKit-style native taps to the existing host input harness. Full43patch replay matches all64affected files; build/native-test-input-patch-replay.json. Existing generated code/cache/dependency prefixes retained. Mac and iOS complete links and strict local signing PASS; no device operations.

2026-10-29 additive0044-host-native-button-coordinates.patch: explicit native envelope owns its position on host as on iOS; ordinary host mouse behavior unchanged. Same fixedbase/SDL/dependency prefixes.44patch sequential replay matches64files; build/native-coordinates-patch-replay.json. FullApp relink/signPASS; no device operations.

2026-10-30 additive0046-native-text-character-input.patch: fixed ad1b16b30b3cc049e47a1ebbf96e8066b32191e1 and SDL3.4.18 retained. Value-only registered SDL event dispatches committed ANSI bytes through actual WM_CHAR owner queue; no new external dependencies. Full46patch replay matches65affected files, build/native-text-patch-replay.json. Full iOSApp linked and signed at build/air-native-text/ReFrozenIOS.app; native keyboard/device behavior unverified.

2026-11-03: additive `0059-native-target-tap.patch`, after the existing 0058
patch. Fixed x86recomp base ad1b16b30b3cc049e47a1ebbf96e8066b32191e1,
SDL3.4.18 and Mac/iPhoneOS prefixes unchanged. The main SDL pump owns a bounded
motion/down/up transaction for original world-target confirmation; no dependency
or generated-game-code change. Full59patch replay matches all69affected files:
`build/inventory-continuation/patch59-replay.json`. Complete iPhoneOS O2/no-LTO
App linked and signed locally; no physical-device operation in this phase.

Reviewed0059 replay: `build/inventory-continuation/review-patch59-replay.json`
confirms all59patches/69files match. Reviewed candidate records59source hashes;
fresh `review-current-source-identity.json` confirms all match, including the
exported patch and actual runtime header/window source. SDL3.4.18, fixed engine,
generated code, SDK and dependency prefixes remain unchanged.

2026-11-05: additive `0061-native-world-graphics-boundary.patch`, following0060.
Pinned x86recomp base ad1b16b30b3cc049e47a1ebbf96e8066b32191e1 and SDL3.4.18
remain unchanged. Synchronous visitor exposes only the current calling GL owner;
a destruction observer retires world snapshots before device destruction. Full
61-patch replay matches all70 affected files, including the working runtime
(`build/hud-native-diagnostic/patch61-replay.json`). iPhoneOS26.5.sdk, separate
Mac/iPhoneOS prefixes and generated cache retained; the two additional game
wrapper definitions were adopted and completely revalidated, as documented in
NATIVE_VIEWPORT.md. Complete iPhoneOS O2/noLTO link and local signing pass; no new
device result in this phase.
