# Nuke War launcher branding

Nuke Hour develops Nuke War. Official website: https://nukehour.com.
The bilingual About page and Home identify Nuke War; open-source project descriptions and bundled licenses remain on the Licenses page. About presents only Nuke Hour, Nuke War features, the website and the unofficial-project notice. Bundle identifier remains unchanged to preserve installed data.

Current Air build: `build/nuke-war-brand/ReFrozenIOS.app`. See STATUS.md for actual device evidence and outstanding import/gameplay acceptance.

# reFrozen launcher

Native pre-game lobby, Chinese/English according to system language. Original
frozen citadel background, ice-blue/gold controls, an original home-screen icon.
iPad uses a two-by-two import grid; landscape iPhone uses one compact row.
Scroll remains available for long errors/progress and small screens.

## Import your own complete TFT 1.26a copy

1. **Folder**: choose the installed game root through Files. iCloud Drive,
   connected external storage and SMB are available through system providers.
2. **ZIP**: choose a standard stored/deflated ZIP containing the installed game.
   Up to four wrapping folders are detected. ZIP64, split/encrypted archives,
   links, special files, unsafe paths and duplicate paths are rejected. This
   imports an installed directory, not Windows installer EXEs or RAR/7z files.
3. **Computer transfer**: connect both devices to the same trusted Wi-Fi, tap
   Transfer from computer, and open the displayed session URL in a browser.
   Choose ZIP and upload. One serial receiver streams to private storage;
   received ZIP then follows the same extraction/validation transaction.
   The service stops on success, explicit Stop, another import, backgrounding
   or game start. No game download service is contacted. HTTP is local and
   unencrypted; the URL has a fresh random session token. Keep the device unlocked.
4. **Files/Finder**: copy a folder/ZIP into this App's Documents via Finder File
   Sharing or Files → On My Device → reFrozen. Tap Files/Finder to choose a
   detected item (including delivered files in Inbox); system browsing remains
   available if more than eight items exist. An already valid Documents/Game
   is detected at startup.

All routes validate against this App's **compiled-inputs.json**, including the
original required key-data files. Only an exact matching supported TFT 1.26a
copy enables Start. This is an owner-specific precompiled build, not a universal
on-device translator for arbitrary game versions. No original/recompiled game
code, keys, MPQs or maps may be committed or publicly distributed with this repo.
Public download/release packaging is not part of this local implementation.

Old active data and saves remain available on failure. Successful replacement
retains the previous directory. Interrupted/private copies remain in Application
Support/GameImports; this version does not automatically delete them. Allow room
for ZIP, extraction, a validated candidate and retained previous data. There is a
512 MiB free-space reserve and a 32 GiB expanded/import budget. Each ZIP has at
most 20,000 entries. Upload requests have an 8 KiB header limit, 30-second upload
idle timeout (200 ms cancellation polling), 30-second header deadline and 30-minute upload deadline.

Start leaves the native lobby and Entry **revalidates** active data before calling
the original synchronous game entry on the UIKit thread. Normal launches always
show the lobby. Automated game tests may explicitly set
`REFROZEN_AUTOMATION_SKIP_LAUNCHER=1`; failed validation still shows recovery.
Do not set this for user-facing cold-start acceptance.

## Reproduce the local checks

From repository root, with existing fixed dependencies/generated code/cache:

```sh
python3 -I tests/test_ios_launcher_zip.py
python3 -I tests/test_ios_launcher_upload.py
python3 -I tests/test_ios_game_data_transaction.py
python3 -I tests/test_ios_import_recovery.py
python3 -I tests/ios/launcher_mutation_gate.py
python3 -I tests/test_ios_game_import_ui.py --simulator <dedicated-UUID> --language zh
python3 -I tests/test_ios_game_import_ui.py --simulator <dedicated-UUID> --language en
python3 -I tests/ios/game_import_ui_mutation_gate.py --simulator <dedicated-UUID>
python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 \
  cmake --build build/ios-game --parallel 2
python3 -I scripts/ios/verify_game_app.py build/ios-game/ReFrozenIOS.app \
  --map build/ios-game/ReFrozenIOS.linkmap --report build/launcher-link-report.json
```

Simulator harness uses synthetic non-game bytes and a Python-generated nested
ZIP. It exercises actual production UIKit/import code, validation, retained saves,
recovery pagination, failure/retry and Start's synchronous run-loop return.
`launcher-initial.png`/`launcher-ready.png` are native-view renders at actual UIKit
bounds; `screen.png` is a separate simulator screen capture. They prove launcher
UI, not execution of the game in a simulator. Some simulator physical displays
remain portrait/letterboxed while the App's UIKit view is landscape.

## 2026-10-31 evidence and limits

- iPad zh/en: `build/launcher-pad-zh-final`, `build/launcher-ui-en-final`.
- iPhone zh/en: `build/launcher-phone-zh-final`, `build/launcher-phone-en-final`.
- Protocol/ZIP mutation: `build/launcher-mutations/results.tsv`, all five KILLED.
- UIKit mutation: `build/game-import-ui-mutation/results.tsv`, four KILLED;
  source identity report confirms original source preserved/restored.
- Full iPhoneOS link report: `build/launcher-link-report.json` checks iOS Mach-O,
  system dependencies, HLE registrars and all 94,560 generated guest functions.
- Full build/sign evidence: `build/launcher-build-signed-source.log`,
  `build/launcher-sign.log`; signed local App: `build/launcher-air/ReFrozenIOS.app`.
- This App includes the already present, **uncommitted paused thermal diagnostic**
  in TouchControls/DisplayPolicy/runtime; it is not a clean-checkout release of
  the launcher commit alone. `build/launcher-worktree-receipt.json` records the
  build source hashes/configuration. User-owned acceptance files are untouched.
- **Not installed/tested on Air this round**: respect the user's cooling pause.
  Real Wi-Fi upload, cloud/provider permissions and this launcher's transition
  into the real game menu remain unverified on hardware. Existing game menu/map
  evidence does not substitute for these new launcher checks. Full normal match,
  DotA and whole-game optimized SEH remain unaccepted.

## Five-page launcher (2026-10-31)

Home now shows only the title and primary Start game / Import resources action.
Persistent bottom navigation opens Resources, Help, About and Licenses. Existing
folder, ZIP, trusted LAN web upload, Files/Finder Inbox and recovery controls live
on Resources; import validation and transactional activation are unchanged.
Busy Home routes to progress, and Start still uses the original validation gate.
Help includes six bilingual sections with complete installation/import steps.
About links to https://retronative.github.io/refrozen/ (HTTP 200 checked) and
upstream source, identifies contributors, original artwork and unofficial status.
Licenses includes 12 component groups, full offline originals, runtime/host scope
and selectable text; switching pages and returning preserves reading position.

Final actual UIKit synthetic-data tests passed on iPad and iPhone in Chinese
and English: `build/launcher-pages-{pad,phone}-{zh,en}/result.json`. Each directory
contains `launcher-page-{home,resources,help,about,licenses}.png`, ready Home and
license-reader renders. These are simulator native-view renders, not real-device
gameplay. The three license source/hash/configuration checks also pass.

Full App: `build/launcher-pages-air/ReFrozenIOS.app`; personal IPA:
`build/launcher-pages-air/ReFrozenLauncher-personal.ipa`. Build/sign logs:
`build/launcher-pages-build.log`, `build/launcher-pages-sign.log`; link report:
`build/launcher-pages-link-report.json`. Actual O2/noLTO full target retains
94,560 generated functions. Build used parallel1 with 1800s/64-thread watchdog,
exited0 with peak24threads. `build/launcher-pages-worktree-receipt.json` records
source/binary provenance including paused preexisting thermal changes. No device
install or launch this round. This personal IPA is not a public-release launcher.

## 2026-11-01 Selective ZIP staging

ZIP import now selects one shallowest installation root identified by war3.exe
and extracts only the shared required-input list plus Maps/**/*.w3m or w3x.
Required paths are canonicalized to the runtime's casing. Ambiguous roots fail
explicitly. Editors, installers, converters, Movies and Apple metadata are not
inflated or charged to extraction capacity. All central-directory entries still
undergo path, duplicate, symlink and encoding checks; retained payloads undergo
CRC verification. Existing core SHA256 checks and transactional activation remain.

The original PE files remain runtime dependencies: process.cpp RunProcess maps
each configured DLL via MapModule, then loads war3.exe with PeImage::Load;
pe_image.cpp reads sections, imports, relocations, TLS and resource data. Static
ARM64 code replaces instruction execution, not these mapped data. Therefore
war3.exe/game.dll/Storm.dll and msvcr80.dll cannot simply be skipped.

Local verification: tests/test_ios_launcher_zip_filter.py,
tests/test_ios_launcher_zip.py, tests/test_ios_game_data_validation.py and
tests/test_ios_game_data_prepare.py PASS. Actual user archive selective extraction
PASS, 340 files / 1,255,810,492 bytes instead of 1,559,377,944 expanded bytes;
303,567,452 bytes (about 289.5 MiB) avoided. This does not make mismatched game
inputs compatible. Logs build/zip-filter-*.log; linkage retains 94,560 functions.
Device import/gameplay after this change remains unverified.
