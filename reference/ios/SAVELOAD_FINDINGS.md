# Mac distinctive-state save/load investigation

Date: 2026-10-28. Scope: normal Mac menus, existing atomic-lift executable, separate from Air/iOS acceptance. No runtime edits, rebuild, signing, or device operations.

## 2026-10-29 current Mac binary: normal cold-load and continued economy

**OBSERVED:** normal Save → process termination → a new process → normal menu Load → continued harvesting succeeds for the unique `off29b` Booty Bay save. This supplements the older distinctive-farm case below; it does not replace that stronger state-distinction evidence.

- Binary source `4b7aa813ec1bb2a3f4cc0ec24fe69c0a124aa7f4`, SHA-256 `ae75652bfe48eb990c1a2ec8d29e276004e3964cb1c44cec48ad29aa753b0dba`; actual generated TUs use O2/no LTO, `FAULTABLE_MEMORY=OFF`. No iPad operations.
- Save run: `game/attempts/host-save-baseline-20261029/`, normal F8 selection/right-click mining and F10→Save; new filename `off29b`. Gold 500→540 before saving; saved-return screenshot shows 550. Unique save 1,428,542 bytes, SHA-256 `913791caf05d86c269d7f7fa96ebc4067dedaf2acb12d0b77057335f40d975ce`, unchanged after Load. Existing saves and original installation preserved.
- Cold normal-menu run: `game/attempts/host-load-menu-20261029/`; selected named row shown in `shots/load-dialog.png`, actual restored terrain/Human HUD/selected peasant and gold560 in `shots/restored.png`, continued normal harvesting to gold680 in `shots/continued-economy.png`.
- Normal F10→End Game→Quit Mission intentionally ends this diagnostic match; `shots/quick-score.png` shows game score screen at 0:01:46 (WorldEdit1255; computer3155); Return leads to single-player menu in `shots/quick-menu.png`. **This is intentional quitting, not a normal victory/full-match acceptance.** Both initial and follow input files and the run log are retained, including delayed/duplicated later quit actions.
- External commands: `python3 -I scripts/ios/run_bounded.py --seconds 160 --threads 64 python3 -I build/run_host_save_baseline.py` and the same wrapper with `build/run_host_load_menu.py`. Local launchers, environment, inputs and receipts are retained; they are run-specific diagnostic scripts, not a portable acceptance harness. Save:110.12s/35peak session threads; menu Load:150.26s/36. Both bounded wrappers exit0; owned game processes deliberately terminate with SIGTERM(-15), not normal process exit. No residual game process observed.
- Separate **UNRESOLVED** command-line entry: `refrozen -loadfile Save/Profile1/off29b.w3z` yields black background/cursor, not a restored map, within60.14s/36threads. Evidence `game/attempts/host-load-baseline-20261029/`, `build/host-load-baseline-bounded.log`. Normal UI Load succeeds, so this does not establish a broken save. Do not use this command as the cold-load acceptance route.
- Receipts' inherited old `exit` and start timestamps were corrected: wrapper exit remains in bounded logs; game exit is separately recorded. Start time is explicitly approximate, sourced from input-file creation immediately before Popen.

Limits: one current Mac map/save, no faultable-memory exception validation, no iPad cold-load, no complete normal match or DotA acceptance. Images/saves/decoded game data remain local and ignored.

## Result (2026-10-28)

**Distinctive-state save → process termination → new-process normal-menu Load passes on the Mac with the separately repaired 0034 runtime.** The saved and restored scenes both show 420 gold, 130 wood, 5/18 supply, a completed farm at the lower right, and the selected worker above that farm. The named selected row and actual file-open trace identify `dist5.w3z`. This is stronger evidence than merely reaching the map, and remains separate from iOS/Air validation.

## Evidence rules

A map appearing after Load is insufficient evidence of restored state. This investigation uses a normally built Human farm, changed resource totals, and the farm/worker position to distinguish restore from a new match. Earlier `mac1` screenshots at initial resources did not make that distinction; they establish reaching a map after menu Load only.

## Existing AIR1 container (read-only)

`game/attempts/ios-air1-save.w3z` is 1,423,930 bytes, SHA-256 `0d53d9422d45baad13386a021f44e63d2fd62f662fbcf3855682b29a33be88b2`. Its 68-byte Warcraft III recorded-game header declares 279 compressed blocks. Reading each block as `<compressed uint16, uncompressed uint16, checksum uint32>` followed by a zlib fragment consumes exactly the file length; each fragment emits its declared block length. This is fragment decompression (`decompressobj().decompress`), not a claim that each fragment independently has a final zlib trailer. Checksums were not validated.

Decoded bytes contain `Maps\(2)BootyBay.w3m`, `Booty Bay`, and `WorldEdit`. The summed decoded block sizes (18,284,265) exceed the header raw-size field (18,229,039); padding/format semantics remain unresolved. Do not interpret this observation as proven corruption or correctness. No unit/resource state parser was implemented. Local details: `build/macos-saveload-parse.json`, `build/ios-air1-save-save-decoded.bin`. The original file was not modified.

## Save UI observations

The Mac Save list also displays file icons without names. In attempt 1, typed `dist7` is visible and clicking Save creates `$HOME/Library/Application Support/reFrozen/install/Save/Profile1/dist7.w3z` (1,436,381 bytes). Thus blank list text alone does not mean filenames are empty.

Attempt 1 failed the distinctive-state prerequisite: absolute test-pointer homing crossed a screen edge and scrolled the camera; the attempted farm landed in unexplored terrain. Retained screenshots show the blocked red preview. No state-restore claim uses this attempt.

Attempt 2 repeats the previously successful relative farm-placement movement. The farm completes, resources change from 500 gold/150 wood/5 of 12 supply to 420 gold/130 wood/5 of 18 supply, and the completed farm is visible left of the gold mine. Typing `dist7` displays that exact text; clicking Save shows an overwrite confirmation with an empty quoted filename while `dist7.w3z` already exists. The confirmation was not accepted, and its old modification time is unchanged. Therefore an empty confirmation label is not sufficient evidence of an empty typed filename. No runtime explanation is proven.

Evidence: `game/attempts/ios-mac-saveload{,2}.input`, associated `-follow.input`, `.log`, and `-shots/`. Attempt 1 stopped by the 180-second watchdog (peak 34 threads); attempt 2 stopped by the 120-second watchdog (peak 35 threads). These are intentional termination, not clean exit.

## Attempts 1–4 binary identity and scope

Existing executable SHA-256: `d611b54e5604fd37725b8c8aa811d80870fbf54cbe3e2b317af957dcffcc8876`.
Existing Mac runtime dylib SHA-256: `71adf4bbbd1bde318116b5d0f2322e1ad63747b7e17b9700daacc18db2c53a0d`.
This is the prior Mac Debug runtime with faultable memory OFF; it has not been rebuilt with patch 0033. Findings cannot substitute for the Air HLE033 acceptance.

Attempt 3 uses previously absent `dist9`. The completed-farm screenshot at 94 seconds shows the same 420/130/5-of-18 state, and the Save input visibly reads `dist9`. Clicking Save still produces the empty-name overwrite prompt; no `dist9.w3z` appears. Thus existence of the typed filename does not explain the prompt by itself. The test `goto` action homes the pointer via the upper-left screen corner, potentially passing other UI elements; whether focus/hover changes the input state is unproven. Retain this as an unresolved click-versus-Return submission difference. Attempt 3 stopped at the 140-second watchdog (peak 35 threads).

A subsequent fresh-process Load-list observation enabled existing runtime trace and filtered it through `build/saveload-trace-filter.py`, retaining CreateFileA paths, input/screenshot markers, exceptions and watchdog summary; it is explicitly not a full trace. The list enumerated actual `mac1.w3z` and `dist7.w3z`, with two blank rows. No load was requested because distinctive `dist9` had not been written. Only that investigation's game process was terminated to proceed serially. Log: `game/attempts/ios-mac-saveload-cold.log`.

Attempt 4 submits a previously absent `dist4` using Return while the name field is focused, instead of moving to and clicking the Save button. A new `dist4.w3z` appears (1,424,598 bytes), and the dialog closes. However, this run's initial spawn/camera composition differs and the repeated farm placement does not succeed: the save-name/result screenshots still show 500 gold/150 wood/5 of 12 supply. This proves file creation only; it does not establish distinctive-state restore. Watchdog: 130.08 seconds, peak 34 threads. Existing save files were not overwritten.

## Distinctive save after the separate 0034 character-conversion fix

After the review agent independently fixed `MultiByteToWideChar` handling of legal `MB_PRECOMPOSED` and released the Mac, attempt 5 used runtime SHA-256 `448d7b9bf61c474e1f2ef98132f125179aebd18d142577d738d5043e5278e5c1`. Executable SHA-256 remains `d611b54e5604fd37725b8c8aa811d80870fbf54cbe3e2b317af957dcffcc8876`. This agent did not edit or rebuild the runtime. The review agent owns the root-cause/fix evidence in `SAVE_LIST_FINDINGS.md`; this document independently tests distinctive gameplay state.

Attempt 5 launches normally with no loadfile argument, chooses Human in the Booty Bay lobby, presses F8/B/F, moves the initial cursor relatively +150,+80 and clicks the visible lower-right clear ground. At 94 seconds, the completed farm is visible around screen (550,400), a selected worker is just above it, four idle workers remain nearer the mine, and resources are **420 gold, 130 wood, 5/18 supply**. This is visibly different from the new-match 500/150/5-of-12 state.

Normal F10/S opens Save. The name field reads `dist5`; existing list names are now visible. Return at 106 seconds closes the dialog and creates `Profile1/dist5.w3z`, 1,426,434 bytes, SHA-256 `89205beadbc40b4930af5717943f84c6c82a308c65ed9546ff3f70f10f267c89`. A local evidence copy is `game/attempts/ios-mac-dist5-save.w3z`. The original process then stops at the external 150-second deadline: peak 36 threads, elapsed 150.11 seconds. This is process termination, not an orderly Quit assertion.

Input/log/screenshots: `game/attempts/ios-mac-saveload5.input`, `.log`, `-shots/`. PNG review copies: `build/saveload5-completed-farm.png`, `build/saveload5-save-name.png`.

## Fresh-process Load of the distinctive save

After the save process had terminated, a new process ran with normal menu input S at 10 seconds, L at 14 seconds. The 18-second screenshot clearly shows **`dist5` in the first row, blue-selected**. The test requested Load via L at 22 seconds. It did not click an inferred unnamed row. No `-loadfile` argument or direct state injection was used.

The filtered runtime trace marks `before-load-request`, then at lines 221–227 records repeated `CreateFileA(Save\Profile1\dist5.w3z)` resolving to the actual host `Profile1/dist5.w3z`. At both 45 and 65 seconds, screenshots show the lower-right completed farm, selected worker just above it, the original four other workers by the mine, and **420 gold, 130 wood, 5/18 supply**. Those states differ materially from a newly started Human match (500/150/5-of-12). The current evidence therefore supports a real save-state restore for this Mac case. It does not establish correctness of all saves, old AIR1, all races/maps, or the Air build.

The cold-load process stops via its 90-second external watchdog: peak 38 threads, elapsed 90.08 seconds. No clean-Quit assertion is made. The original `dist5.w3z` hash remains unchanged after Load. All test processes are stopped.

Evidence:

- Input: `game/attempts/ios-mac-dist5-cold.input`.
- Filtered file-open/input/shot log: `game/attempts/ios-mac-dist5-cold.log` (not a full HLE trace).
- Original screenshots: `game/attempts/ios-mac-dist5-cold-shots/`.
- Reviewed PNGs: `build/saveload5-cold-list.png`, `build/saveload5-cold-restored.png`, `build/saveload5-cold-restored-later.png`.
- Save/input/log/screenshot SHA-256 ledger: `build/macos-saveload-evidence.json`.

Only this diagnostic document is proposed as repository content from this investigation. Generated logs, screenshots, decoded private data and save files remain local ignored evidence; no staging or commit was performed.
