# Mac normal-Quit shutdown exception investigation

Date: 2026-10-28. Scope: existing Mac atomic-lift executable, Debug runtime with `RECOMP_FAULTABLE_MEMORY=OFF`. No runtime edits, rebuild, device operation, or commit was made for this investigation.

## Result and limits

Normal main-menu Quit reproduces an **execute access violation at guest address `0x35800000` during `game.dll` process detach**. The loader catches `C0000005`, then the process reaches `ExitProcess(0)`. This is a caught shutdown fault, **not a clean-exit acceptance**. The original long-match log contained the caught exception but no fault address; the address comes from the separate traced minimal reproduction.

The available evidence does not establish whether this is an upstream runtime defect, game defect, stale callback/lifetime problem, or pointer-decoding mismatch. No native Windows or unmodified upstream control was run. Earlier menu-baseline observations in `ANALYZER_FINDINGS.md` also recorded a detach exception, so causation by the new atomic lift is not established.

## Minimal reproduction

Run from the repository root with the existing `build/macos-baseline/refrozen`. Input file `game/attempts/ios-mac-shutdown.input`:

```text
10 goto 680 518
12 click left
```

```sh
REFROZEN_BACKGROUND=1 REFROZEN_GUEST_LOCALE=zh-CN REFROZEN_TRACE=1 \
REFROZEN_GAME_DIR="$PWD/game/ios-input-126a" \
REFROZEN_TEST_FOCUS=follow \
REFROZEN_TEST_INPUT="$PWD/game/attempts/ios-mac-shutdown.input" \
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 90 --threads 64 \
  build/macos-baseline/refrozen > game/attempts/ios-mac-shutdown-trace.log 2>&1
```

Observed: `exit=0 peak_threads=36 elapsed=14.14s`. No match or save is required. The full trace is 259,631,945 bytes; retain it as local ignored evidence, do not add it to Git. A numbered concise excerpt is `build/macos-shutdown-excerpt.log`; artifact sizes and SHA-256 values are in `build/macos-shutdown-evidence.json`.

## Observed trace

Line numbers refer to `game/attempts/ios-mac-shutdown-trace.log`:

```text
6946757 [0100] kernel32.dll!FreeLibrary(6F000000) from 0040141E
6946758   game.dll: DllMain(0, 00000000)
6957742 [0100] kernel32.dll!TlsGetValue(0) from 78132BE8
6957743 [0100]   -> 7F0000D0
6957744 [0100] kernel32.dll!TlsGetValue(0) from 78132BFF
6957745 [0100]   -> 7F0000D0
6957746 [0100] kernel32.dll!TlsGetValue(1) from 78132C01
6957747 [0100]   -> 1480000
6957748   exception C0000005 at 35800000 (params 2: 00000008 35800000), walking SEH chain
6957757 [0100] kernel32.dll!<loader_frame>(10F620, 10FEA4, 10F670, 0) from 7F0FFFF0
6957766 warning: game.dll: exception C0000005 in DllMain(0), caught by the loader
6957767   ijl15.dll: DllMain(0, 00000000)
6963035 [0100] kernel32.dll!ExitProcess(0) from 78131720
6963036 ExitProcess(0)
```

Exception parameter zero `8` denotes execute, not read/write. `tools/x86recomp/src/runtime/dispatch.cpp` raises this execute AV when an indirect target is outside lifted code and `mem.IsCommitted(target)` is false. The address is therefore not a resolved code/resource module address in this run. The trace does not identify a corresponding MPQ/resource filename.

`hle/kernel32.cpp::CallDllMain` installs a loader SEH frame, catches `LoaderCatch` for process detach, prints the warning, restores guest registers and returns false. `ReleaseLifted` invokes detach before releasing imported modules. `ExitProcess` uses `std::_Exit(code)`. These mechanics explain the eventual zero status; they do not prove successful game cleanup.

## Generated function and module context

Confirmed module context: `game.dll` at base `0x6F000000` is detaching; the last traced HLE calls before the AV come from MSVCR80 `_decode_pointer` (`0x78132BD9–0x78132C46`, pinned in `config/symbols/msvcr80/functions.tsv`, generated in `game/generated/ios-126a-atomic/gen_msvcr80_000.cpp`). HLE traces do not record every lifted guest branch.

Static candidate, **not a confirmed fault callsite**: `game/generated/ios-126a-atomic/gen_game_178.cpp::f_6F7E12DF` (starts at line 22579; pinned `FUN_6f7e12df` in `config/symbols/game/functions.tsv`). Its detach path traverses a CRT exit-callback table, calls `_decode_pointer` through import `0x6F86D2E8`, then performs `call eax` at `0x6F7E1464`. The entry/CRT chain includes `f_6F7E15B8` and `f_6F7E14A2` (`___DllMainCRTStartup`). This matches the observed decode-before-fault sequence but does not prove that this indirect branch produced `0x35800000`.

Startup warnings that EncodePointer/DecodePointer exports are unavailable are relevant context only. MSVCR80 has a fallback decode path; their absence alone is not a root-cause demonstration.

## Identity

| Artifact | SHA-256 |
| --- | --- |
| Existing Mac executable | `d611b54e5604fd37725b8c8aa811d80870fbf54cbe3e2b317af957dcffcc8876` |
| `build/macos-baseline/x86recomp/librecomp_runtime.dylib` | `71adf4bbbd1bde318116b5d0f2322e1ad63747b7e17b9700daacc18db2c53a0d` |
| `game/ios-input-126a/game.dll` | `6d21bd9a0f9fbc8446f455c9e89ac994fed68174426fe608fcb9baefd4dec53c` |
| `game/ios-input-126a/msvcr80.dll` | `02bdde38e4c6bd795a092d496b8d6060cdbe71e22ef4d7a204e3050c1be44fa9` |
| Minimal traced reproduction | `153dcb37d20da9902b597444b28f463c0094e574d20ac7381fcf3ebb8ea79d29` |
| Original long-match log | `5d8d4091eedd33871244e568b575c800e5b939910004b65c13367e09506a8b7f` |

Executable UUID: `F3D61B8F-1557-36AC-A29D-31B11B4B4076`.

## Attempt to identify the exact branch

Read-only LLDB script `build/macos-shutdown.lldb` set a breakpoint on `recomp::hle::RaiseExecuteViolation`, then requested guest context and backtrace. The breakpoint resolved in `librecomp_runtime.dylib`, but `run` produced no application output and never reached it before the external watchdog stopped the attempt: `exit=-15 peak_threads=39 elapsed=90.09s`. Log: `build/macos-shutdown-lldb.log`. No useful guest registers/callstack were obtained, and no LLDB/debugserver/game process remained after cleanup. The cause of the debugger launch stall was not established; repeated attempts were avoided.

The next discriminating evidence would be the actual `Dispatch` caller VA, target, guest ESP/EBP and callback-table entry at the execute violation, using a working debugger or narrowly scoped tracing in a separately authorized runtime change. Then compare the same minimal Quit against a control runtime/native execution before assigning upstream ownership. Suppressing the warning, changing the exit code, or skipping detach would not establish a fix.
