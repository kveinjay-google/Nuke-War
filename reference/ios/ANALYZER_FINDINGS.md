# Point-specific analyzer review — 2026-10-28

Scope: original `game/ios-input-126a` binaries and generated `game/generated/ios-126a`.
No analyzer ERROR rule was relaxed, no symbols regenerated, no original modified.
Read-only `-process -noanalysis -readOnly` inspection reused the existing Ghidra
12.2 projects. The bounded runs used JDK 25.0.5+8, 2 GiB heap and two active JVM
processors; game detail inspection exited successfully. Original bytes were also
decoded independently with Apple LLVM objdump 21.0.0 (`xcrun llvm-objdump`).

## game.dll: 6f506f50

OBSERVED: five EHDataTypeUtilities ERROR lines identify this address. It is byte
one of `89 86 1c 01 00 00`, the six-byte MOV at 6f506f4f in FUN_6f506ea0.
Independent disassembly from the preceding valid boundary 6f506f49 agrees:
MOV EAX,[EBP+0xc]; LEA ECX,[EBP+0x18]; MOV [ESI+0x11c],EAX; CALL 6f4fd690.
Generated `gen_game_113.cpp` performs that same 32-bit store and fallthrough.
No generated dispatch, label or immediate targets the interior address.

OBSERVED: the five references to the interior byte are DATA references from
6f952500, 6f9525b0, 6f952c40, 6f952ec0 and 6f952f50, not control-flow references.
Each source contains the identical four bytes `50 6f 50 6f` immediately before
text: respectively `s`, `sCl`, `VelocityMod`, `InterfLis`, `sBh`. Ghidra absorbed
these words into pointer arrays of 20 or 24 elements. Small functions return
these descriptor addresses (e.g. 6f487680 returns 6f952500); they do not branch
to 6f506f50. This descriptor-shaped data has been misinterpreted as an EH code
address. The repeated word's full application meaning remains unassigned; it
is not necessary to invent that meaning to establish it is not a missing MOV.

Classification: VERIFIED analyzer data/code interpretation artifact at this
specific address; no demonstrated lift defect. There is no valid instruction
boundary or observed control-flow edge at the ERROR address. This finding is
point-specific, and does not make other EH diagnostics acceptable automatically.
Local evidence: `build/ios-analyzer-game-point-detail.log`,
`build/ios-analyzer-game-objdump.log`, `build/ios-analyzer-game-descriptor.log`.

## ijl15.dll: 6002d1c1

OBSERVED: original bytes at 6002d1be are `8d 04 c5 c7 d1 02 60`:
LEA EAX,[EAX*8+6002d1c7], followed by JMP EAX at 6002d1c5.
The reported byte is inside its four-byte displacement. Independent objdump
and generated `gen_ijl15_003.cpp` agree on this decode and target arithmetic.

Ghidra's reference database includes a computed edge from 6002d1c5 to 6002d1bf,
inside the LEA. Decoding there explains how analysis reaches 6002d1c1. That
edge corresponds to the index -1 and cannot occur on this path:

- At 6002d139–142 four 16-bit components are loaded in two packed dwords.
- OR/test at 6002d15c–161 sends the all-zero case to 6002d23c.
- PCMPEQW comparisons at 6002d171/174 and OR/test at 6002d17a–186 send
  the all-nonzero case to 6002d24e.
- NOT/PANDN, masks 0x20001 and 0x80004, and shift/OR create the four-bit
  nonzero-component mask. On the remaining path it is 1..14.
- DEC at 6002d1bc therefore produces 0..13, never -1. All attainable target
  slots are 6002d1c7+8*i, i=0..13. Generated switch covers these and slot 14.

Classification: VERIFIED analyzer computed-edge artifact at this specific
address, not an omitted attainable instruction. No EH metadata is involved in
this finding. Original computed dispatch is preserved with a fatal default;
no blanket unreachable declaration or ERROR suppression was added.
Local evidence: `build/ios-analyzer-ijl15-point.log`,
`build/ios-analyzer-ijl15-function.log`, `build/ios-analyzer-ijl15-objdump.log`.

## Structural validation and launch gate

VERIFIED existing full audit: `build/ios-lift-structural-validation.log` ends
`HARD: PASS`, bounded exit 0, 19.19 seconds. Full detail is in
`game/generated/ios-126a/validate.txt`. It covers war3, game, Storm, Mss32,
msvcr80, ijl15, Mp3dec, Mssfast, Msseax2, Mssdolby, Reverb3: 94,560 functions,
2,805,958 generated instructions, 280,754 labels; 744 unimplemented sites in
10 documented-unreachable functions and zero reachable unimplemented sites.
There are 1,042 BadJump markers, all classified switch defaults, 136 traps and
354 unreachable markers. This is the validator count, not the earlier lifter's
2,827,564 instruction progress summary. Every Ghidra/exported function is lifted.

UNRESOLVED data launch gate: running the existing key-data checks against the
isolated input (`REFROZEN_ORACLE="$PWD/game/ios-input-126a"
/opt/homebrew/bin/python3 -I tests/test_font_keydata.py`) passed five independent
arithmetic/vector checks, then failed importing the existing installer helper:
`/opt/homebrew/opt/stormlib/lib/libstorm.dylib` is missing. Thus neither MPQ key
checks nor patch/data compatibility passed. Evidence:
`build/ios-input-key-preflight.log`. No key text was logged. No launch, menu or
map was attempted; obtaining an MPQ reader and passing original key/patch data
checks is still necessary. Compilation alone does not satisfy this gate.

Reproducible complete audit command (the existing log records the successful
result; this command is not a claim of a second run):

```sh
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 300 --threads 32 \
 /opt/homebrew/bin/python3 -I scripts/validate_lift.py \
 --generated game/generated/ios-126a --unreachable config/unreachable.tsv \
 --module game/ios-input-126a/war3.exe game/generated/ios-126a-symbols/war3 \
 --module game/ios-input-126a/game.dll game/generated/ios-126a-symbols/game \
 --module game/ios-input-126a/Storm.dll game/generated/ios-126a-symbols/storm \
 --module game/ios-input-126a/Mss32.dll game/generated/ios-126a-symbols/mss32 \
 --module game/ios-input-126a/msvcr80.dll game/generated/ios-126a-symbols/msvcr80 \
 --module game/ios-input-126a/ijl15.dll game/generated/ios-126a-symbols/ijl15 \
 --module game/ios-input-126a/redist/miles/Mp3dec.asi game/generated/ios-126a-symbols/mp3dec_asi \
 --module game/ios-input-126a/redist/miles/Mssfast.m3d game/generated/ios-126a-symbols/mssfast_m3d \
 --module game/ios-input-126a/redist/miles/Msseax2.m3d game/generated/ios-126a-symbols/msseax2_m3d \
 --module game/ios-input-126a/redist/miles/Mssdolby.m3d game/generated/ios-126a-symbols/mssdolby_m3d \
 --module game/ios-input-126a/redist/miles/Reverb3.flt game/generated/ios-126a-symbols/reverb3_flt
```

### Dependency recovery and further data checks

VERIFIED: rebuilt the release-pinned StormLib 9.40 archive
`f80b08bae168888702a4251312d6c2279f487673df611c2b5ef4f395e810c3b1`
into `tools/macos-stormlib/lib/libstorm.dylib`, arm64, macOS minimum 14.0,
Release/shared. Build used two workers; bounded exit 0, 5.91 s, two peak threads.
No Homebrew install or original files changed. Set `DYLD_LIBRARY_PATH` to this
local lib directory when using existing installer/key tests. Configure/build
logs: `build/ios-stormlib-{configure,build}.log`. Current memory pressure was
normal (68% free), no swap, 2 TiB data-volume free before this small build.

The recovered existing key test passes eleven arithmetic/installer checks, but
its official-oracle check still fails because the owner's original key readme
is absent. This is not a checksum failure. No keys were printed or copied.
`build/ios-input-key-preflight-storm.log` records the result.

VERIFIED separate read-only `scripts/ios/preflight_local_game.py` checks the
isolated input directly: all five pinned cores, valid decrypted RoC/TFT key
checksum and 26-character+NUL shape, valid owner checksum, CCD presence, patch
common.j and Blizzard.j presence. All 1,160 native declarations in patch
common.j have matching NUL-terminated names in pinned game.dll; zero absent.
This is structural/native-name compatibility, not proof of every asset or
runtime contract. The original source is only opened read-only via StormLib.

Patch MPQ SHA256 is
`873825f51ea7213e6a62a40f52967036d6f980411d1f7d76172febe12723b53f`;
common.j is 166,690 bytes, SHA256
`9cb04da1c75dd30025d96fec12b4302c2f6a1f1a8c864b66d6cf52c65ecde924`;
Blizzard.j is 451,847 bytes, SHA256
`d290865bd673f8394f4e6fb7b4d6720412fed3a447877523cec9e54e65b8e62c`.
No Blz/Dz extension native declarations observed. The converter's standalone
patch differs and lacks hashtable-era natives; it must not replace the root
patch as a supposed 1.26 repair. The converter 1.26 ZIP carries only the three
core binaries, not an independently pinned MPQ.

`build/ios-local-data-certificate.json` therefore deliberately reports PARTIAL
and `launch_accepted: false`; it contains hashes and counts, never decrypted
keys. The script exits 2 for this partial verdict, 1 on check failure. It does
not issue a VERIFIED certificate from structural checks alone. Exact patch
version/runtime compatibility remains the stated launch gate; no Mac menu or
map launch is claimed.

### Mac first compatibility experiment

Authorized bounded launch, explicitly an experiment with data-version uncertainty:

```sh
REFROZEN_BACKGROUND=1 REFROZEN_GAME_DIR="$PWD/game/ios-input-126a" \
 REFROZEN_SHOT_EVERY=300 \
 REFROZEN_SHOT_DIR="$PWD/game/attempts/ios-mac-first-shots" \
 /opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 60 --threads 96 \
 build/macos-baseline/refrozen > game/attempts/ios-mac-first.log 2>&1
```

OBSERVED first result: bounded exit 0, elapsed 4.90 seconds, peak 10 threads.
GameMain probe at 6f009850 was reached; SDL_GPU selected Metal and created
800×600 backbuffer. A missing GetSystemDefaultUILanguage lookup immediately
precedes a Warcraft III MessageBox containing question marks and `Windows` in
the raw log. Background mode answered OK, then ExitProcess(0). During cleanup,
game.dll DllMain(0) raised C0000005 and the loader caught it. Exit zero therefore
is NOT menu success. No periodic frame screenshot was produced, no map opened,
no offline match tested. The missing language API is an observed warning and
plausible cause, not a proven diagnosis without further runtime investigation.
The resource compatibility certificate remains PARTIAL/launch_accepted=false;
this first launch does not demonstrate patch/data acceptance.

The runtime currently reports 2..8 guest processors via its existing clamp;
no new worker pool was added. The launch remained below the measured 96-thread
external ceiling. No unrelated processes were terminated or changed.

### Scoped UI-language API fix and second experiment

Patch 0026 registers GetSystemDefaultUILanguage with zero arguments and returns
LANGID 0x0409, consistent with the existing modeled en-US system/user language.
MSDN specifies the system default UI LANGID; Microsoft's language identifier
table assigns en-US 0x0409. This is an API implementation, not changing the
game's locale/region branch or reporting that the Chinese pack is compatible.

The tiny actual lifted PE test (`tests/test_win32.py --locale-ui-only`, wrapper
`tests/test_win32_ui_language.py`) uses hand-encoded Intel CALL/CMP/JNE bytes,
imports the API and exits nonzero unless it returns 0x0409. It needs no external
assembler. RED against the unchanged runtime failed with unimplemented import
and exit 3 (`build/ios-locale-ui-red.log`). After the two-worker runtime rebuild
(exit 0, 5.05 seconds), GREEN passed (`build/ios-locale-ui-green.log`). The full
Win32 suite also includes the new check, but was not run: its existing external
llvm-mc/llvm-objcopy dependency is unavailable on this host.

IOS-LANG1 mutation (0x0409 to 0x0809) was KILLED by the expected
`FAIL lang: system UI language is en-US`. The isolated variant copied only
kernel32.cpp, compiled its own object, relinked its own runtime dylib from the
existing objects and ran the same actual lifted guest; the production source
and library were not mutated. Evidence `build/ios-locale-ui-mutation.log`:
bounded exit 0, 3.20 seconds, peak 4 threads. Mutation is registered in
`tests/mutants.py`; the generic full scratch runner was not executed.

Second bounded game experiment after this API fix:
`game/attempts/ios-mac-language.log`, exit 0, 1.34 seconds, peak 9 threads.
The missing API warning disappears, but the SAME dialog remains. Therefore the
missing API was not its cause. Read-only MPQ lookup recovered the original
UTF-8 `UI\StartupStrings.txt` text from both War3Patch and War3xLocal:
“此版本之魔兽争霸III需要特定语言版本之Windows。”
(This Warcraft III version requires a specific language version of Windows.)
MessageBoxA already receives question marks from prior conversion, so simply
logging MessageBoxW would not recover this message. The en-US runtime versus
Chinese resource/language requirements is now the concrete compatibility gate.
No locale/region check was bypassed and no menu was observed. Certificate stays
PARTIAL. Correct guest locale configuration needs investigation and consistent
API/codepage semantics before another experiment.


### Audit list version

The reused HARD PASS used `config/unreachable.tsv` blob
`b45dac7319ecbf81443d706885047c7123f97c1f`, SHA256
`0bc448acc261cee5c281fdcf8d5ad781548ae5692f4765111d6d5baea2e227ce`.
Validator `scripts/validate_lift.py` blob
`8337e7861577b86b7c8b8e0fda0afb394b867e24`, SHA256
`45127f4655f2c1de898a9127d67762e04429e32f1547a043f87db422d3393aee`.
No generated function bytes or lift symbols changed during point analysis.
The audit counts are reused within that unchanged scope; runtime/platform
changes still require independent compile, link and runtime validation.

### Explicit zh-CN guest locale and observed Mac startup (2026-10-28)

The remaining dialog was traced to the original game instructions, not waived:
`gen_game_000.cpp` at `6f0076ec` calls locale helper `6f6c4bf0`;
installed language/region code `0x13` is compared at `6f0076f1` and permits
LANGIDs `0804`, `1004`, or `0c04`. The helper in `gen_game_153.cpp` dynamically
resolves `GetSystemDefaultUILanguage`, falling back to
`GetSystemDefaultLangID`. No generated instructions or archive/key bytes were
changed to defeat this condition.

Additive patch `0027-runtime-explicit-guest-locale.patch` configures a modeled
guest locale using `<APPLICATION_ID>_GUEST_LOCALE`. Unset/empty or `en-US`
preserves default LANGID/LCID `0409`, ACP1252, OEM437. Explicit `zh-CN`
returns LANGID/LCID `0804`, ACP/OEM936, locale metadata and CPINFO DBCS ranges.
Unsupported locale names fail explicitly. Direct linked iconv performs actual
CP936/UTF16LE conversions, query counts, terminators, insufficient-buffer122,
and strict malformed-input1113; it is not an identity-only locale patch.
MessageBoxA uses the configured guest encoding when displaying/logging text.
This remains a limited Win32 locale implementation, not full Windows NLS:
existing ANSI case/classification APIs are still CP1252 and were not certified
for arbitrary DBCS text. Original game language decisions remain intact.

Actual lifted-guest tests (`tests/test_win32_ui_language.py`):

- Chinese RED against pre0027 runtime: exit1, 0.99 seconds.
- Default en-US identities, locale metadata and CPINFO: PASS, exit0,
  1.40 seconds, peak3threads (`build/ios-guest-locale-default.log`).
- zh-CN identities, metadata, CPINFO, CP936 bytes `d6d0cec4` ↔ UTF16
  U+4E2D/U+6587, required counts, insufficient buffers, malformed trailing
  lead byte with MB_ERR_INVALID_CHARS: PASS, exit0, 0.98 seconds, peak3threads
  (`build/ios-guest-locale-zh.log`).
- Unsupported locale `invalid`: controlled fatal guest exit3 (test wrapper
  exit1), 0.70 seconds, peak3threads, no silent fallback
  (`build/ios-guest-locale-invalid.log`).
- IOS-LANG1 UI LANGID mutation to0809: isolated mutant compiled/relinked and
  rejected by actual lifted guest, KILLED, exit0, 2.00 seconds, peak4threads
  (`build/ios-guest-locale-mutation.log`). Live sources/library unchanged by
  mutation. Full generic mutation suite remains unrun.

Cached Mac runtime rebuilt with two jobs, external180-second timeout and
96-thread ceiling: PASS, final incremental build1.12 seconds, peak2threads
(`build/ios-guest-locale-build2.log`). Root0024 links iconv directly on Apple.

With `REFROZEN_GUEST_LOCALE=zh-CN`, the same isolated
`game/ios-input-126a` installation reaches the real Chinese Frozen Throne
main menu, visibly version `1.26.0.6401`; screenshot
`build/ios-mac-zh-10500.png`, source
`game/attempts/ios-mac-zh-shots/frame_10500.bmp`. Single Player, Battle.net,
LAN, Options, Credits and Quit buttons are visible; network buttons were not
used. `game/attempts/ios-mac-zh.log`: host watchdog terminates the ongoing
menu loop after60.05 seconds, exit-15, peak35threads. This is external deadline
termination, not a game crash or clean application quit. Early screenshot
attempts failed because the output directory did not yet exist; after creating
it, actual decoded frames were inspected. Original files stay read-only.

A subsequent bounded command uses the existing guest `-loadfile` argument
forwarding in `src/main.cpp` (there is no host `--map` parser):
`-loadfile Maps/(2)BootyBay.w3m`. The map already exists in the isolated copy.
At frame4800, screenshot `build/ios-mac-booty-4800.png` shows actual gameplay:
human town hall, five peasants, gold mine, trees, minimap, Chinese HUD and
initial500gold/150wood/5-of-12supply. Source frame:
`game/attempts/ios-mac-booty-shots/frame_04800.bmp`.
No interaction, combat, save/load, long-session behavior, network play, or iOS
runtime acceptance follows from this screenshot. Full resource/version
certificate stays PARTIAL pending those separately scoped checks; this new
observation supersedes the earlier statement that no menu was observed.

BootyBay bounded run completed at its external deadline:
`game/attempts/ios-mac-booty.log`, exit-15, 90.10seconds, peak36threads,
watchdog reason `timeout after 90.0s`. No game fatal/MessageBox was logged.
This confirms the map remained running to the90-second deadline, not a clean
exit or exhaustive correctness test. The original source installation was
neither modified nor used as a writable process working directory.

### Bounded normal worker selection and mining (2026-10-28)

Existing Mac baseline executable, unchanged runtime/build and isolated game
copy only. Normal scripted input selected an idle peasant with F8, then used
relative pointer motion and right-click at the visually established gold-mine
entrance (approximately478,200 in the800x600 screenshot). No guest state,
resources, map data or command handler was patched. The effective script is
`game/attempts/ios-mac-controls3.input`: F8 at12s; move70,-115 at16s;
right-click at18s; move-80,100 at20s; screenshots at32s and50s.

The initial map screenshot `build/ios-mac-booty-4800.png` and previous selected
worker screenshot `build/ios-mac-controls2-worker.png` show500gold. The32s
screenshot `build/ios-mac-controls3-status.png` shows530gold and4idle workers;
the50s screenshot `build/ios-mac-controls3-later.png` shows560gold and the
selected peasant carrying a gold sack. These observations establish real
normal-input worker selection and gold harvesting/resource increments on the
Mac path. They do not establish a completed match, combat, save/load, network
play, long-session stability, or corresponding iOS runtime behavior.

Exact launch from repository root:
```sh
REFROZEN_BACKGROUND=1 REFROZEN_GUEST_LOCALE=zh-CN \
REFROZEN_GAME_DIR="$PWD/game/ios-input-126a" \
REFROZEN_TEST_FOCUS=follow \
REFROZEN_TEST_INPUT="$PWD/game/attempts/ios-mac-controls3.input" \
REFROZEN_SHOT_DIR="$PWD/game/attempts/ios-mac-controls3-shots" \
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 60 --threads 64 \
  build/macos-baseline/refrozen -loadfile 'Maps/(2)BootyBay.w3m'
```
Log `game/attempts/ios-mac-controls3.log` records
exit-15,60.13seconds,peak35threads, external timeout after60seconds. The
watchdog terminated the ongoing game; this was neither a clean game exit nor
a completed match. Initial10/14/17s screenshots failed because the directory
had not yet been created; it was created before32s, and both later BMPs were
saved and visually reviewed after conversion to PNG. No additional retry was
performed. The earlier controls2 click landed on ground behind the mine and
left gold at500; it is movement evidence only, superseded for harvesting by
controls3.

### Air worker mapping diagnostic follow-up (2026-10-28)

The newest session in `build/ios-game-air-worker-stack-startup.log` has12
`guest host-stack mapping failed` reports, each errno12 ENOMEM requesting
268435456bytes. Earlier sessions in the same accumulated log instead failed
pthread_create; they must not be combined into a single run. The old newest
session records neither successful mappings nor total/peak threads, so12failed
reports cannot establish the actual worker count or anomalous spawning.
`GuestProcessorCount()` clamps the reported CPU count to2..8; it does not cap
all guest CreateThread/service-thread calls. `GuestMemory::kSize` independently
reserves4GiB, and main/worker host stacks add256MiB each plus guards; these are
virtual reservations, not equivalent resident-memory consumption. An iOS
address-space/signing restriction is a hypothesis pending measured VM and
entitlement evidence, not a conclusion from ENOMEM alone.

The0030 helper now records one complete stderr diagnostic per mapping attempt:
phase,attempt,requested/totalbytes,protection,flags,fd/offset,address,errno,
cumulative successful maps,current active maps,peak active maps,and Mach task
VM/RSS/thread count with query status codes. A successful munmap decrements
active; protection failure is distinguished from mmap failure. No stack size,
retry policy or process wiring changed. Mach thread send rights and the
returned array are released after the diagnostic query. Counters/observations
are concurrent snapshots and may reflect other workers progressing nearby.
The actual pthread + production stack assembly -O2/LTO regression remains
PASS (`build/ios-host-thread-stack-diagnostic-test.log`,0.41s). New Air logs
are required before making a resource-cause claim.

### Normal custom-game computer-opponent configuration (Mac)

Previous `-loadfile Maps/(2)BootyBay.w3m` screenshots prove map loading and
normal worker operations, but do not independently establish an AI opponent.
Do not label those direct-load runs as computer-opponent matches without
separate opponent evidence.

A normal menu path has now been observed and started, without guest data/state
patches or cheats. From the Chinese main menu pressS(Single Player), thenG
(Custom Game). The actual800x600 single-player screenshot
`build/ios-mac-opponent-single.png` locates the Custom Game button at
approximately680,382. In this local profile's actual custom lobby Booty Bay is
already selected (list row approximately300,122); first rowWorldEdit isTeam1,
second row is `电脑（中等难度的）` (medium computer) andTeam2, both100%handicap.
The computer slot selector occupies approximately44..215,216..237; team2
selector approximately300..375,216..237. This is an actual existing configured
computer slot, not a claim that a closed slot was added via an unobserved
selection. Actual menu screenshot: `build/ios-mac-opponent-medium-lobby.png`.
The normal Start Game button is approximately687,493,hotkeyS; Cancel isA,
Advanced Options isO. No options were changed by special command or file edit.

The fully preprogrammed normal-player sequence
`game/attempts/ios-mac-opponent3.input` pressesS at12s,G at16s,saves the lobby
at20s,thenS(Start Game)at22s. Screenshot
`build/ios-mac-opponent-started.png` at40s shows actual loaded terrain, town
hall,five workers,500gold/150wood/5-of-12HUD; the70s screenshot
`build/ios-mac-opponent-running.png` preserves continued map rendering.
This establishes a normal custom-lobby launch configured with an opposing
medium computer; it does not yet visually establish enemy AI behavior,
combat,an AI win/loss,or a complete match. Random races were left unchanged.

Exact launch was the same existing baseline executable and isolated copy,
without-loadfile:
```sh
REFROZEN_BACKGROUND=1 REFROZEN_GUEST_LOCALE=zh-CN \
REFROZEN_GAME_DIR="$PWD/game/ios-input-126a" \
REFROZEN_TEST_FOCUS=follow \
REFROZEN_TEST_INPUT="$PWD/game/attempts/ios-mac-opponent3.input" \
REFROZEN_SHOT_DIR="$PWD/game/attempts/ios-mac-opponent3-shots" \
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 90 --threads 64 \
  build/macos-baseline/refrozen
```
Log `game/attempts/ios-mac-opponent3.log`:90.17s,peak35threads,exit-15,
external90sdeadline. It was not a clean game exit or completed match.
Earlier menu-only runs `ios-mac-opponent.log`(90.06s/peak34)and
`ios-mac-opponent2.log`(90.14s/peak35) established hotkeys/lobby; late FOLLOW
commands in the first run were not executed and are not interaction evidence.
All runs predate the new atomic-fullgame Mac rebuild. The preserved old binary
is `build/macos-pre-atomic/refrozen`,SHA256
`d03171073af913456e4ed02223ecded26701c1997aa3c6901f6b5dce464b2f41`.
Resource precheck was18CPU/64GiB,load7.33,free-memory58%,swap0,125GiBstartup
disk available,with existing2-job iOS build and no other refrozen game.
No runtime build,device operation,game data edit,or commit was performed.
