# iPad native bring-up

User-approved architecture: host-only lifting; precompiled, signed ARM64 game;
REFROZEN_DYNAMIC_MODULE=OFF. No game bytes or generated game code in Git.

1. Lock upstream and all 22 original runtime patches. Audit memory, main-thread
   stack switch, SEH and graphics before changing runtime semantics.
2. Add a resource-independent iPad landscape probe with an ordinary unique
   bundle identifier. Compile the actual upstream platform source against iOS.
   Exercise 4 GiB reservation, bounded physical touches, page protection,
   decommit and release; measure footprint separately from virtual size.
3. Build SDL3 from source with iPhoneOS SDK (never Homebrew SDL binaries).
   Exercise Metal, audio and touch on the main thread, retaining diagnostics
   in the sandbox. Preserve Xcode and standalone-launch results separately.
4. Introduce only evidence-backed platform fixes with focused tests. Preserve
   main-thread UI, guest exception/callback semantics, and static registrars.
5. Reproduce macOS with matching 1.26a player files before lifting/building
   the game target. Match deployed data hashes to compiled input hashes.
6. Menu -> Booty Bay -> 10 minute play -> full offline match -> cold save/load
   -> DotA 6.78c AI 1.4e. Never infer later gates from earlier results.

Execution is inline; use at most two build workers while other Mac tasks run.
No network gameplay, distribution, push or remote changes are authorized.

Tests: raw VM invalid ranges and zero-on-recommit first; actual upstream VM
4 KiB sibling page semantics; iOS SDK compilation and device reports. Native
runs require external watchdog and a process-specific thread ceiling.
