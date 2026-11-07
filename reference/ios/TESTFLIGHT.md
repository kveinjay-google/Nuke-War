# Nuke War TestFlight — 2026-10-31

Independent App Store Connect app: Nuke War, App ID 6829201912, bundle
`com.nukehour.nukewar`, SKU `NUKEWAR-IOS-001`, team `267KQ4A3N4`.
The development app identifier remains unchanged; existing device data is preserved.

## Reproduce packaging

```sh
python3 -I scripts/ios/package_testflight.py \
  --app build/nuke-war-title-cancel/ReFrozenIOS.app \
  --profile $HOME/Downloads/Nuke_War_App_Store_20261031.mobileprovision \
  --identity 9110E4DDDF3D5E7E49463C1A3899362322D98ADF \
  --output build/testflight-001b --build 1
```

Output: `build/testflight-001b/Nuke-War-0.1.0-1.ipa` (0.1.0, build 1).
Output directory must be new. Profile: Nuke War App Store 20261031 (SA6K8AK24L),
expires 2027-09-05, distribution/get-task-allow=false, extended virtual addressing.
The script copies the App, builds icon assets, adds privacy declarations, strips
symbols and signs the copy. Input App is never modified.

## Provenance and validation

Existing full linked arm64 iPhoneOS App: source commit dab568a plus preexisting
uncommitted thermal and touch work. This is an experimental beta, not a clean
commit reproduction. Source worktree receipt is under build/testflight-001/.
Actual configuration: O2, debug symbols before packaging, no LTO, minimum iOS16,
Xcode26.6 17F113, iPhoneOS26.5 23F81a. Runtime and 94,560 generated functions
were linked in the reused input App. No new full game build was run for packaging.

Payload contains statically recompiled game logic; original PE/MPQ, keys, maps,
saves and user resources are absent. Users must import their own matching data.
The current explicit TestFlight upload request supersedes the earlier local-only
scope for this executable; proprietary inputs remain ignored and uncommitted.

Checks: packaging execution, strict codesign verification, privacy plutil lint,
Python syntax/help and arm64 metadata assertion passed. Initial Apple submission
failed with 90502: missing arm64 UIRequiredDeviceCapabilities. Corrected in the
packaging script and repackaged as testflight-001b. Apple delivery/processing
status is recorded separately below; local signature success is not TestFlight readiness.

## Limits

No new real-device test of the distribution-signed beta has occurred. Prior
menu/map evidence does not prove a complete normal match or full optimized SEH.
No public release, external tester invitation or App Store review is implied.

## Apple delivery

OBSERVED 2026-10-31 05:09 local: Transporter reports Delivered for Nuke War
0.1.0 (1), App ID6829201912; App is processing. Corrected IPA SHA256:
`173c23bfabf20c210f084f28146c8797ea10402a9d40f1edd4cb7d3451895041`.
Initial rejected package remains under testflight-001; do not upload it again.

### Build 1 processing failure / build 2 replacement

After delivery, Apple processing rejected build1 with 90683: missing
NSCameraUsageDescription, plus Bluetooth purpose warning. SDL links these APIs.
Build2 adds accurate descriptions (camera unused; denial does not block gameplay,
Bluetooth controllers optional). Build2 IPA: build/testflight-002/Nuke-War-0.1.0-2.ipa.
Use `--output build/testflight-002 --build 2` in the command above.

OBSERVED build2 delivered05:13; Transporter subsequently reports App processing
complete, with production icon. ASC upload table still processing when first
checked. SHA256 `3a5d01bbf66cd7b8c298574d0d90b03d32bd4bdd1409827c95f78bcd1c981736`.
Build2 strict codesign and purpose-string/arm64/version metadata assertions PASS.

## Final observed upload state

ASC confirms upload COMPLETE, build UUID
`3b87322e-c290-41a8-8292-5ccc332089f6`. TestFlight build2 exists, status
Missing Export Compliance. No testers or public link added. The compliance
form offers proprietary/standard/both/neither algorithms. MPQ resource
decryption prevents blindly asserting no non-system cryptography. Selecting
proprietary previews a documentation requirement; cancelled without submitting
a classification. Appropriate exemption/classification remains unverified.
Upload is complete; TestFlight installation/distribution is not yet enabled.

## 2026-10-31 release-Xcode investigation / build 3

OBSERVED: Apple's official developer download list identifies Xcode26.6 as a
release dated June25,2026 (separate RC entries exist). Downloaded directly from
https://download.developer.apple.com/Developer_Tools/Xcode_26.6/Xcode_26.6_Apple_silicon.xip
and expanded under build/toolchain-official-26.6. Its version is26.6 /17F113,
identical to /Applications/Xcode.app. SHA256 comparisons PASS for version.plist,
clang, ld, iPhoneOS platform version.plist and SDKSettings.plist. Raw receipt:
build/xcode-release-provenance.json; expand.log in the extraction directory.
Thus no Xcode update or executable rebuild is justified by a beta-toolchain claim.
The SDK23F81a suffix alone does not establish beta status.

VERIFIED packaging defect: build2 omitted DTXcode, DTXcodeBuild and
DTPlatformBuild. ASC displayed build platform "-" despite binary Validated.
Build2 now shows Expired; its original beta warning has not been independently
recovered. Missing metadata as the beta-warning cause remains a hypothesis until
Apple accepts the replacement for testing.

The packager now reads authentic metadata from the selected Xcode/platform and
records it in package-report.json. It checks the executable's IOS platform and
SDK version before packaging, rejecting a mismatched SDK rather than relabelling
it. This is a metadata/signature replacement, with the same compiled game code.

Reproduce with the command above using `--output build/testflight-003 --build 3`. Strict codesign, plist lint, Python syntax,
Mach-O SDK/platform and metadata assertions PASS. Build2 missing DTXcodeBuild
was independently reproduced before checking the replacement. New fields:
DTXcode2660, DTXcodeBuild17F113, DTPlatformBuild/DTSDKBuild23F81a.
IPA: build/testflight-003/Nuke-War-0.1.0-3.ipa.
SHA256: f7d038fb75065c7e88b5843717edec7163d381e6df7ffa9a7029e178ecaba80f.
OBSERVED 13:36 local: Transporter Delivered build3; subsequently its card says
App processing complete. ASC still lists build3 Processing at the follow-up
checks; Transporter wording alone is not TestFlight testing acceptance.
Processing/testing acceptance is not yet claimed.

FOLLOW-UP 13:50 local: refreshed ASC upload list still shows build3 Processing
(created13:36); no build3 detail/test-ready state is exposed yet. Upload is
confirmed, but the original beta restriction cannot yet be declared resolved.
Local verification and packaging fix committed as179065e. Resume by refreshing
the ASC iOS TestFlight page for App6829201912 and inspecting build3 once linked.


## 2026-11-03 build 4 — integrated touch and launcher improvements

VERIFIED source commit `a0c6aa19ca7b830bd024f401b4643ceac5f22171`, branch
`port/ios-native`. Integrates the existing overhead-command roof projection,
long-press right-click forwarding, resource rally targets, hero item pickup,
accepted worker-task deselection, NukeHour default-name migration, performance
label/CPU normalization, movable settings placement, standalone/ZIP map import,
and guarded original offline cheat panel. This lists included implementations,
not a claim that all real-device gameplay criteria have passed.

Fresh local checks: 13 focused functional tests, 5 resource-import tests,
worker 11/11, cheats 12/12, item pickup 5/5, popup 24/24, touch 25/25,
settings 16/16 and name/rally 7/7 mutation checks KILLED; UIKit popup20/24
also KILLED. Chinese/English production UIKit bridge and synthetic import UI
PASS on dedicated simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034. Raw evidence:
`build/testflight-004-checks/`, plus referenced gate receipts.

Complete incremental iOS build exit0; compile commands explicitly retain
`-O2 -g -DNDEBUG`, no LTO. Actual Mach-O platform2/system dependencies,
HLE/static tables and 94,560 generated functions verified. Full eleven-module
structure audit HARD PASS: zero reachable unimplemented sites, 744 sites in
ten documented-unreachable functions, unchanged `config/unreachable.tsv`.
No new Air gameplay test was performed for this release integration. Prior
Air near/distant item-pickup results remain scoped to that behavior; optimized
SEH, skill autocast, cross-device LAN and normal/DotA full-match acceptance
remain unverified.

Reproduce local build and packaging:

```sh
python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 \
  cmake --build build/ios-game --parallel 1
python3 -I scripts/ios/package_testflight.py \
  --app build/ios-game/ReFrozenIOS.app \
  --profile $HOME/Downloads/Nuke_War_App_Store_20261031.mobileprovision \
  --identity 9110E4DDDF3D5E7E49463C1A3899362322D98ADF \
  --output build/testflight-004 --build 4
```

VERIFIED Nuke War 0.1.0 (4), App6829201912, bundle
`com.nukehour.nukewar`, Team267KQ4A3N4. Authentic release Xcode26.6/17F113,
iPhoneOS26.5/23F81a; prior official provenance is reused unchanged.
Strict codesign, privacy plist, version metadata and ZIP content checks PASS.
No original PE/MPQ, keys, maps or saves are bundled; the payload contains the
statically compiled game logic as authorized by the TestFlight request.

IPA: `build/testflight-004/Nuke-War-0.1.0-4.ipa` (63,678,572 bytes).
SHA256 `3bd146b19660681381279805367a02749775c9347c2f31504f6399b7372e89d5`.
Source executable SHA256
`44837e8b537b37e839968e18719e48eacefc2eb936f994e8fd1f50abe81cb438`.
`release-receipt.json` ties the artifact to the source commit and checks.

First Transporter delivery attempt failed locally with -19239 (requires
.pkg/.ipa). The open dialog's selected item was the containing build folder.
A byte-identical IPA was copied to Downloads and selected explicitly as an
"iOS software package archive"; Transporter replaced only Nuke War build4's
failed local entry. No other application's deliveries were changed.
Apple delivery/processing result is recorded below after observation.

OBSERVED 2026-11-03 00:53 America/Los_Angeles: Transporter shows Nuke War
0.1.0 (4), App6829201912 in Delivered, with "App is processing".
Evidence: `build/testflight-004/transporter-delivered.png` and updated
`release-receipt.json`. Upload is complete; processing, beta review and
TestFlight tester availability are separate states and not yet claimed.

FOLLOW-UP: Transporter now reports "App processing complete" for build4;
`build/testflight-004/transporter-processed.png`. App Store Connect's web login
iframe remained blank after direct application navigation, so no build4 beta
review or tester-availability state was observed there. Processing complete is
recorded as Transporter's exact status, not external beta-review approval.
Final strict signature recheck and Info.plist lint PASS; IPA hash unchanged.


## 2026-11-04 build 5 — touch help and completed input coverage

VERIFIED source `2dc5221c6b8ffebde56890a1ed68f17e9a0943f3`, branch
`port/ios-native`. Includes dedicated bilingual Settings → Controls Help with12
sections, plus the committed downward-swipe autocast/auto-repair and hold-to-inspect
semantics, safe inventory inspection/rearrangement, groups1–10, eight custom
key/modifier bindings and existing touch/camera/chat integration. The original
right-click action is used only where the game's ability supports it.

Seven host regression suites and Chinese/English production UIKit O2 fixtures
PASS; three exact help mutation kills. Text fits measured iPad/phone widths,
all sections scroll into view and reading emits no game input. Full cached
runtime/game App rebuilt and linked at actual `-O2 -g -DNDEBUG`, noLTO; platform2,
system-only dylibs, static HLE/tables and94,560 generated functions verified.
Raw evidence and source identities: `build/controls-help-20261104/assessment.json`.
No physical device was operated. NewAir gestures/BT, full optimized SEH, device
cold save/load and ordinary/DotA full matches remain separate unverified gates.

Nuke War0.1.0(5), bundle `com.nukehour.nukewar`, App6829201912, Team267KQ4A3N4.
Official Xcode26.6/17F113 and iPhoneOS26.5/23F81a reused; all five installed
provenance files still match the previously authenticated official package.
Distribution profile/certificate validated; strict codesign, Info/privacy plists,
ZIP entries, source/executable/evidence hashes PASS. Packaging signs a separate
copy; the CMake input App remains unchanged. No original PE/MPQ, keys, maps or
saves bundled; statically compiled game logic included under user authorization.

```sh
bash scripts/ios/build_game.sh
/opt/homebrew/bin/python3 -I scripts/ios/package_testflight.py \
  --app build/ios-game/ReFrozenIOS.app \
  --profile $HOME/Downloads/Nuke_War_App_Store_20261031.mobileprovision \
  --identity 9110E4DDDF3D5E7E49463C1A3899362322D98ADF \
  --output build/testflight-005 --build 5
```

IPA `build/testflight-005/Nuke-War-0.1.0-5.ipa`:63,706,863 bytes.
SHA256 `46ff8102b3ca04285afb5f722a17bf3cccacdfaab6609d0bac1e39f0a2fbb420`.
Source executable SHA256
`1aa5f5cdf9682fd50b686adc0347d3bd69522209947331c9e0799e97acc20855`.
`build/testflight-005/release-receipt.json` binds source, checks and signed package.
Transporter selected the actual63.7MB IPA, confirmed NukeWar0.1.0(5)/App6829201912,
then Deliver was clicked. Apple delivery and processing are recorded below only
once observed; initiating upload is not counted as successful delivery.


OBSERVED: Transporter lists Nuke War0.1.0(5), App6829201912 in Delivered,
"Delivered2026-11-04 16:36" and "App processing complete". Evidence:
`build/testflight-005/transporter-latest.png`; release-receipt.json records its
SHA256. No failed/duplicate delivery attempt for build5. Upload and processing
are complete. Beta review and tester availability have not been confirmed;
Transporter's processing status is not treated as review approval.


2026-11-04 device follow-up (user requested): copied exact build5 release payload,
changed Bundle ID back to existing `org.refrozen.local.kevin.game`, and re-signed
with the existing Air-authorized development profile. Installed in place on AirM4
`<DEVICE_UDID>`; installed version0.1.0(5), devicectl foreground launch
success/PID8470, no debugger. Original executableUUID matches release, other
payload resources unchanged. Existing app was not uninstalled; install/drive_c
and registry remain present. This is a local development installation of the
same release content, not installation through TestFlight. No new gesture/map
or full-match acceptance. Evidence: `build/air-build5-20261104/deployment-receipt.json`.


## 2026-11-05 build 7 — touch presentation and command occupancy

VERIFIED source `4ac1d9ba0e632a7295d416c33914cda47b78b681`, branch
`port/ios-native`. Includes simplified Touch Command Center option surfaces and
original command occupancy filtering, plus the intervening committed racial
TouchArt, control groups, native expanded world viewport and portrait dragging.
Settings zh/en across four races and five pages, popup O2 host/production UIKit,
and their exact mutation evidence are reused at matching source hashes from
`build/settings-simple/receipt.json` and `build/popup-militia/receipt.json`.
No new physical device gameplay acceptance is claimed.

Cached full iPhoneOS runtime/game App rebuilt at actual O2/noLTO. Link checker
PASS: platform2, system-only dylibs, static HLE registrars and 94,560 functions.
Official Xcode26.6/17F113 and SDK26.5/23F81a provenance rechecked; all five
installed files match the authenticated official package. Distribution signing,
Info/privacy plists, exact ZIP inventory and file hashes PASS. Payload validation
now accepts exactly the five authored racial TouchArt files with matching hashes;
unlisted/replaced/symlinked files remain rejected. Release mutation gate 7/7
KILLED, production identity and scratch restoration verified. Evidence:
`build/testflight-007-checks`, `build/release-launch-mutation`.

```sh
bash scripts/ios/build_game.sh \
  --certificate build/ios-host-startup-observation.json
/opt/homebrew/bin/python3 -I scripts/ios/package_testflight.py \
  --app build/ios-game/ReFrozenIOS.app \
  --profile $HOME/Downloads/Nuke_War_App_Store_20261031.mobileprovision \
  --identity 9110E4DDDF3D5E7E49463C1A3899362322D98ADF \
  --output build/testflight-007a --build 7
```

Use a new output directory when reproducing; existing artifacts are preserved.
Final IPA `build/testflight-007a/Nuke-War-0.1.0-7.ipa`: 76,988,286 bytes.
SHA256 `4ed6a37df41bde6c1a0714cfccff18eeaa24287e8c8c12e44c3126c27b6a0f82`.
First `testflight-007` archive retained for diagnosis; it was not uploaded.
The final archive omits AppleDouble metadata and exactly matches the signed App.
No original PE/MPQ, keys, maps or saves bundled; compiled game logic is included
under the user's existing upload authorization.

Startup stamp has `host_preflight_passed=true`, scoped to the matching
`bounded-startup-observation` certificate. Optimized whole-runtime exception gate
remains pending; this is not replaced by hand-written probe or packaging success.

OBSERVED: Transporter accepted the final 77 MB IPA and showed Nuke War 0.1.0 (7),
App 6829201912 under Delivered at 2026-11-05 19:34 America/Los_Angeles, with
“APP 正在处理中。” Delivery is complete. Processing completion, beta review and
tester availability are not yet verified. Native CUA observation is recorded in
`build/testflight-007a/transporter-delivery-observation.json`, bound by hash in
`release-receipt.json`; no local screenshot was saved. No Air/mini/iPhone
operation this release; Air remains local build 28. Pending gameplay items remain
listed in STATUS.md.
