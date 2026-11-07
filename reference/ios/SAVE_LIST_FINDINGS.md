# Blank Save/Load filenames: static investigation

2026-10-28. Initial static audit followed by root-authorized bounded Mac byte tracing and patch 0034. No device operations. The static investigation below is retained; the runtime evidence and fix in this section supersede its unresolved-root-cause status.

## Confirmed first loss and patch 0034

Actual Mac tracing established the following sequence in `build/save-name-trace/run-conversion.log` (around lines 1039–1077):

1. FindData at +44 contains `mac1.w3z`, `dist7.w3z`, `dist4.w3z`, and newly created `ztr28.w3z`.
2. Storm ordinal 501 preserves the complete ASCII bytes; the actual callback is **6F56D320**, name at record+8.
3. That callback reaches f_6F56CB40, which uses f_6F5BCBE0 -> f_6F6CDE50 -> f_6F6CDD00 for basename conversion. At **6F6CDD2C** it calls MultiByteToWideChar with CP936, flags=1 (MB_PRECOMPOSED), n=-1, cap=1024.
4. The HLE rejects flags=1 with result=0/error=1004. At **6F6CDD32**, EAX is zero. The subsequent converted basename at f_6F6CDD00 exit is `hex=00`. This is the first demonstrated loss; enumeration and Storm copying are not the failing boundaries.

The flags check accepted only bit 8 (MB_ERR_INVALID_CHARS). Patch `patches/x86recomp/0034-multibyte-precomposed-flag.patch` additionally accepts bit 1 for the supported legacy code pages, whose iconv mappings already produce precomposed code points. UTF-8 retains its flags 0/8 restriction. Composite, glyph, and unknown flags remain rejected; no blanket mask acceptance was introduced.

All temporary runtime and generated-source diagnostic edits were restored before the green build. Only the durable kernel32.cpp flag check remains changed in the runtime; the root-tracked patch carries that change. `gen_game_154.cpp` and `kernel32_file.cpp` match their pre-diagnostic snapshots byte for byte. The game executable returned to its original SHA-256 after generated-source restoration.

### Red and green evidence

- `build/save-name-trace/run-zh.log`: 140.10 s deadline, peak 34 threads. The distinct file `ztr28.w3z` was created via CreateFileA access=c0000000/disp=2; reads of real saved files use access=80000000/disp=3. Paths resolve to the actual per-user `install/Save/Profile1` directory. Filename copy/callback bytes remain intact.
- `build/save-name-trace/run-conversion.log`: 90.02 s deadline, peak 35 threads. Actual invalid-flags rejection and empty conversion captured. `shots/cold-load-list.png` visually confirms blank rows before the fix.
- `build/save-name-trace/test-red.log`: expanded real lifted-guest HLE test fails against pre-fix runtime (exit 1; 1.17 s; peak 3 threads).
- `build/save-name-trace/test-green-en.log`, `test-green-zh.log`: both pass after the fix (1.20/1.03 s; peak 3 threads). `tests/test_win32.py` now exercises imported HLE calls for ASCII with default ACP/1252/936 and flags 1/9, length queries and actual UTF-16 bytes/NUL; CP936 Chinese flags1 length/conversion; buffer shortage; rejected composite/glyph/unknown flags; rejected UTF-8 flags1/9; accepted UTF-8 flags0/8; strict malformed UTF-8. Existing locale identity and CP936 tests also run.
- `build/save-name-trace/run-green.log`: 90.04 s deadline, peak 35 threads; no remaining game process after the watchdog.
- `build/save-name-trace/green-shots/cold-load-list.png`: visually inspected; real Mac Load list now displays **ztr28, dist4, dist7, mac1**. No diagnostic environment variable is needed for the green run.
- `build/save-name-trace/build-green.log`: build succeeds in 3.38 s, peak 2 threads, `--parallel 2`. Patch applied to an isolated pre-fix source snapshot and compared byte-for-byte with current runtime source; `git diff --check` passes for the tracked test edit.

Green identity is in `build/save-name-trace/green-identity.json`:

- Executable: `d611b54e5604fd37725b8c8aa811d80870fbf54cbe3e2b317af957dcffcc8876`.
- Runtime: `448d7b9bf61c474e1f2ef98132f125179aebd18d142577d738d5043e5278e5c1`.
- Build scope: existing Mac Debug, faultable memory OFF; not an optimized iOS or physical-device acceptance.

Resource preflight: 18 CPUs/64 GiB; memory free 57%, swap 0, startup volume free 112 GiB. Builds used two jobs; all runtime runs used the external 64-thread watchdog. Early startup attempts lacking explicit zh-CN exited before menus, without touching saves; the successful runs use REFROZEN_GUEST_LOCALE=zh-CN. Separate logs retain these attempts.

The new `ztr28.w3z` is 1,426,873 bytes, SHA-256 `593d6cb5f326d9343e4c96add816a82f7c5db01a53db66908e47f66e67e00d9d`. This establishes creation and read paths, not correct state restoration. Overwrite-dialog text and Air behavior need their own green observation; the underlying shared conversion failure is demonstrated, but those additional UI outcomes were not observed by this agent.

## Observed boundary

See `SAVELOAD_FINDINGS.md` for root's Mac/Air evidence. Mac input `dist7` rendered correctly and produced a real, nonempty `dist7.w3z`; list rows showed icons without names, and the overwrite dialog showed an empty quoted name. This distinguishes a displayed/copied name failure from an empty filesystem name. The same symptom on Mac and Air makes an exclusively iOS UI issue less likely, but does not prove identical causes.

## Enumeration layout agrees with the guest

`tools/x86recomp/src/runtime/hle/kernel32_file.cpp`, `FillFindData` (around line 716), clears 320 guest bytes and writes the ANSI structure explicitly: attributes at 0; FILETIMEs at 4, 12, 20; file size high/low at 28/32; filename at 44 (up to 259 bytes plus NUL). Reserved fields and the alternate name remain zero. These offsets match PE32 WIN32_FIND_DATAA; no host wchar_t/native struct layout is involved.

FindFirstFileA (around 730) and FindNextFileA (around 758) use the same writer. Directory iteration preserves the original `readdir` filename, using lowercase only for matching/deduplication. An ignored stat failure can affect metadata but does not intentionally erase the copied name.

The guest wrapper `f_6F6D7880`, in `game/generated/ios-126a-atomic/gen_game_154.cpp`, provides an independent layout check:

- 6F6D78D9 supplies the find-data buffer to FindFirstFileA via IAT 6F86D18C.
- After saving EBP, the buffer is at current ESP+0x12C. At 6F6D7906 an additional pushed capacity makes the filename source ESP+0x15C, equivalent to find-data+0x2C (44).
- 6F6D7913 calls the STORM ordinal 501 string-copy thunk with capacity 0x7FFFFFFF.
- At callback dispatch 6F6D799B, the record starts ESP+0x14 and its copied name starts ESP+0x1C: record+8. Attributes are record+4; low size is record+0.
- FindNextFileA at 6F6D79AE receives the same find-data buffer.

Thus a speculative change to the runtime filename offset is not supported.

Several consumers explicitly use record+8, including callbacks f_6F56D320 (6F56D330) and f_6F657AA0 (6F657AAB). The former forwards the name to f_6F56CB40; its caller f_6F56D350 enumerates a path assembled from object fields +0x348 and +0x44C. These are useful tracing sites, but this audit has not established that they are the observed Save/Load dialog path.

## Strings and locale

`runtime/process.cpp` PutStr copies bytes including NUL. Enumeration uses raw host filename bytes. This is a real non-ASCII issue to test separately: macOS UTF-8 names are not generally Windows ACP bytes. It does not explain ASCII `dist7.w3z` or `AIR1.w3z` disappearing.

`runtime/hle/guest_locale.h` selects default en-US/ACP1252 or zh-CN/ACP936. MultiByteToWideChar and WideCharToMultiByte in kernel32.cpp use the configured converter and include NUL for input length -1. ASCII is stable across these supported code pages. LCMapStringA's CP1252 assumptions and IsDBCSLeadByte's constant false remain non-ASCII limitations, not demonstrated explanations for the current ASCII symptom.

The game and Storm import FindFirstFileA/FindNextFileA. The CRT also imports W variants; runtime W implementations were not found. A CRT-specific W path remains a scoped gap, but must be shown in the failing call chain before attributing this symptom to it.

The filename copy is lifted Storm code, not an HLE string copy: game thunk f_6F6EB5C4 -> IAT 6F86D588 -> ordinal 501, export 15033CE0, implemented in gen_storm_005.cpp. It has alignment-sensitive optimized word copying and signed bounds arithmetic. Ordinal 503 (15033F20) concatenates paths. Their complexity suggests useful fixture coverage, not evidence that either is wrong.

## Smallest discriminating checks

Run under root's coordinated runtime work; do not change behavior until the first bad boundary is demonstrated.

1. Exercise actual FindFirstFileA/FindNextFileA against two known ASCII files. Verify return handles, filename bytes at +44 including NUL, size/attributes, and canaries surrounding the 320-byte buffer. Include end-of-enumeration behavior.
2. Exercise actual lifted Storm ordinal 501 on these bytes with capacity 0x7FFFFFFF across all four source and destination alignments. Compare output, terminator, return register, stack cleanup, and canaries. Add ordinal 503 separately for path construction.
3. Capture bounded bytes at Find return, before/after 6F6D7913, and callback entry (record+8). This tells whether enumeration, guest copy, or a later consumer first loses the name. Capture callback address to identify the real dialog path rather than assuming a generic caller is save-specific.
4. Once the relevant callback is known, follow its stored string to list-row text and overwrite-format argument. The common empty label/dialog could arise downstream even when enumeration is correct; it may also reflect two separate presentation paths.
5. Only after the ASCII case is resolved, test UTF-8 host filenames under ACP1252 and ACP936 to distinguish encoding limitations from the blank-name regression.

No existing captured logs inspected in this audit expose these boundary bytes. A valid save file establishes persistence, not a successful restore or correct list-label construction.

## Focused mutation verification for patch 0034

2026-10-28 follow-up: the earlier locale catalog had no mutation coverage for
0034. Added registered IOS-MB1 (reject legal legacy flag1), IOS-MB2 (wrongly
accept flag1 for UTF-8), and IOS-MB3 (accept unimplemented legacy flags).
The actual `tests/mutate.py` main coordinator ran with isolated single-object
build hooks, reusing unchanged configured Mac objects and linking separate
dylibs. A real lifted-guest baseline passed first, all three mutants built and
were **KILLED** by the named expected check, and the scratch source/library were
restored afterward. Normal kernel32.cpp, Mac dylib, and executable hashes did
not change. No full rebuild or device operation was performed.

Command: `python3 -I scripts/ios/run_bounded.py --seconds 90 --threads 64 python3 -I build/save-name-mutgate/run_gate.py`.
Result: exit0, 10.11 seconds, peak4 threads, serial one-job compilation.
Evidence: `build/save-name-mutgate/{gate.log,results.tsv,identity.json}` and
passing-baseline/mutant test logs. Full method, expected check labels, limits,
and the distinction from the unadapted/full mutation suite are recorded in
`reference/TEST_COVERAGE.md`. Existing en-US/zh-CN locale GREEN evidence above
is retained. Resource preflight: 57% memory free, swap0, startup free111GiB;
CPU load8.35 with other build work active, so this task used only one compiler
at a time. This focused gate does not sign off the earlier full milestone
mutation suites.
