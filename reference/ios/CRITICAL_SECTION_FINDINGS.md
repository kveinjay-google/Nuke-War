# CriticalSection guest-access gate (0035)

Mac host evidence, 2026-10-28. No iOS/Air claim. Whole-game SEH remains unaccepted.

Patch 0035 adds a full 24-byte read/write metadata preflight before mutation in
InitializeCriticalSection, InitializeCriticalSectionAndSpinCount,
EnterCriticalSection, TryEnterCriticalSection and LeaveCriticalSection. The helper
uses the existing Interlocked guest-SEH mechanism, validates 64-bit range end,
rechecks every page after a repair callback, and settles lazy memory before raw
access. Arguments are captured before callbacks; no CS map/semaphore lock is held
when the callback runs. DeleteCriticalSection only edits the host map and is
unchanged. The global HLE signal guard remains enabled.

## Reproduction and verification

`tests/ios/hle_critical_section_generate.py` constructs a PE with real kernel32
imports, fs:[0] handler and manifest GuestResume continuation, then runs the real
lifter. Host callbacks inspect state and restore the fixture page after repair;
they do not replace any CriticalSection API. The lifted PE has zero unimplemented
instructions. Runner compiles at O2/ThinLTO against the Release faultable runtime,
records hashes, and bounds each phase to 90 seconds and 64 process threads.

Before the runtime edit, four committed controls passed, while three protected
crossing cases failed because no guest handler ran. Evidence:
`build/hle-critical-section-red/report.json` and individual logs. One example is
Enter on READONLY second guest page at CS 0x20000FF8: faults=0, seen=0.

After the fix, all 216 cases passed in
`build/hle-critical-section-final/report.json` (final runner, resource precheck):
eight operation states × three
placements × nine modes. Operations cover both initializers, free and recursive
Enter/TryEnter, final and recursive Leave. Placements are within a page, across
4 KiB, and across the actual host page. Modes cover committed controls,
READONLY/NOACCESS/decommit repair versus unwind, and nested real Interlocked
faults. Checks include exact fixture AV record (write=1, first invalid byte),
handler count, readable pre-mutation snapshot, final fields and sentinel bytes,
no API return on GuestResume, nested state, and restored HLE depth.

The exact fault address is a declared valid-structure fixture contract, not a
native-Windows oracle for malformed pointers. Decommitted inaccessible bytes
cannot be compared before repair; intact checks cover readable committed bytes.

Executed runtime SHA-256: `1cd6adaf38fa84ac49998d72a7cf1e8719102055e038cd35bc4db42709d76de4`.
The final 216-case rerun recorded unchanged runtime hashes.

The same rebuilt runtime passed all 67 existing Interlocked cases in
`build/hle-interlocked-after-cs/report.json`. Runtime rebuild used two jobs,
1800-second external timeout; peak measured process threads=2. A fresh archive of
pinned upstream ad1b16b plus patches 0001–0035 reconstructed all 193 files
byte-identically to the live source. No source-tree reset was used.

Commands:

```sh
python3 -I tests/ios/hle_critical_section_host.py --out build/hle-critical-section-final
python3 -I tests/ios/hle_interlocked_host.py --out build/hle-interlocked-after-cs
```

## Unaccepted scope

Preflight does not close concurrent VirtualProtect/decommit between check/use or
while Enter waits. This matrix is serialized and does not establish contention
behavior, a wholly inaccessible host page, first-page protection in crossing
layouts, or malformed pointer behavior. A focused added test now verifies that
a repair handler revoking the earlier page fails closed with the expected
CriticalSection lost-access diagnostic before mutation.
Those are separate cases; unaligned atomic fallbacks remain unresolved. Do not
remove the global HLE guard or infer whole-game acceptance from these results.

## First-page extension (2026-10-28)

`build/hle-critical-section-first-page-verified/report.json` records 360/360 PASS,
including 144 new cases protecting the first guest page at guest/host crossings.
Generated code: -O2/thin-LTO; real kernel32 imports; runtime hashes unchanged
through execution. The earlier first-page coverage limitation is superseded for
these serialized layouts only. Whole-game SEH remains unaccepted.

Reproduce after rebuilding the current runtime headers:

```sh
/opt/homebrew/bin/python3 -I tests/ios/hle_critical_section_host.py --out build/hle-critical-section-first-page-verified
```
