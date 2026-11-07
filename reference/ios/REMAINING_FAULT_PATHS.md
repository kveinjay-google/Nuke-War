# Remaining atomic / CriticalSection fault paths

Read-only source audit against `6f52e7b`, branch `port/ios-native`, 2026-10-28.
Scope: patches 0030–0033 and their uncovered callers. No runtime change, build,
game run, or device operation was performed for this audit. The parent reports
67 strict HLE Interlocked cases passing on Air; that result does not cover the
paths below. `whole_game_seh_accepted` must remain false.

## CriticalSection serialized-VM gate added in 0035

The audit below records the pre-fix state. Patch 0035 now preflights all 24 bytes
for Initialize, InitializeAndSpinCount, Enter, TryEnter and Leave before mutation
or host locks. It captures arguments before guest callbacks, delivers synchronous
write AVs through guest SEH, rechecks the complete range after repair, and keeps
the global HLE signal guard. Delete remains host-map-only.

The focused mutation gate additionally verifies fail-closed behavior when a
repair handler revokes an earlier page. The real lifted fixture passed 216 Mac Release cases across eight operation
states, three placements (within page, across 4 KiB and actual host-page edges),
committed controls, READONLY/NOACCESS/decommit repair and GuestResume, and nested
real Interlocked faults. The same runtime passed 67 existing Interlocked cases.
See [CRITICAL_SECTION_FINDINGS.md](CRITICAL_SECTION_FINDINGS.md) for evidence and
limits. A later 360-case rerun adds 144 first-page crossing controls, repair,
GuestResume and nested-fault cases: `build/hle-critical-section-first-page-verified/report.json`.
All passed after rebuilding the runtime against current headers; generated code
uses -O2/thin-LTO. This closes first-page protection in these serialized layouts.
Concurrent VM changes, fully inaccessible host-page cases, malformed
pointers and contention are not established by this matrix.

## Original priority 1 audit: CriticalSection HLE

`tools/x86recomp/src/runtime/hle/kernel32.cpp:828–928` retains raw guest pointers.
Initialization uses `memset(...,24)`; Enter, TryEnter and Leave use builtin
atomics plus ordinary recursion-field accesses. None calls
`EnsureInterlockedAccess`. Delete only erases a host map and does not read the
guest structure. `CsField(cs,off)` also adds its offset in 32 bits before GPtr,
so malformed high addresses can wrap.

This is a concrete game dependency, not just an unused export. Pinned generated
code contains EnterCriticalSection calls at Game `6F6E428C`
(`gen_game_156.cpp:830`), Storm `15001175` (`gen_storm_000.cpp:685`), msvcr80
`781323F9` (`gen_msvcr80_000.cpp:7917`), ijl15 `60049110`
(`gen_ijl15_006.cpp:40211`), and war3 `00413C21` (`gen_001.cpp:32531`). These are
static call-site evidence, not proof of a faulting runtime invocation.

Two distinct failure mechanisms follow from source:

- GuestMemory::Protect (`guest_memory.cpp:77–84`) updates guest metadata while
  host memory stays RW. Raw HLE accesses can therefore bypass guest READONLY or
  NOACCESS protection without any signal. Decommitting a 4 KiB guest page can
  likewise leave it host-accessible while a sibling in its host page is live.
- A genuinely inaccessible host address reached under HLE depth is rejected by
  `dispatch.cpp:269–272`, before guest SEH dispatch. Lazy settlement runs first;
  lazy success must not be mistaken for general HLE fault acceptance.

Enter increments LockCount before owner/recursion accesses (`858`, `861–872`);
TryEnter can claim LockCount before writing owner (`884–887`). A structure
straddling a protection boundary can thus be partially mutated. Leave also
changes several fields before semaphore handoff. Any repair must validate its
whole required access range before mutation, capture arguments before callbacks,
recheck after repair, and avoid delivering guest callbacks while holding host
map/semaphore locks. A preflight alone does not solve concurrent VM changes.
Removing the global HLE signal guard would expose unrelated host-library and
host-lock frames and is not a justified repair.

Existing `tests/test_win32.py:306–319` checks committed initialization, recursive
TryEnter, another-thread failure and later acquisition. It does not cover the
protection/fault paths above. Normal gameplay success cannot fill that gap.

## Priority 2: unaligned atomic fallback

`faultable_atomic.h:16–61` selects opaque EH-preserving assembly only for
naturally aligned 32/64-bit operands. Unaligned operands retain C++ builtin
load/exchange/CAS; the source explicitly marks their EH/alignment behavior
unaccepted. `lifted.h:408–410` forms AtomicPtr from dynamic guest addresses, so
the aligned fixture does not prove all dynamic callers select the opaque path.
No claim about a particular emitted ARM64 instruction is made here: this audit
did not compile or inspect matching unaligned disassembly.

The relevant hazards are natural-alignment requirements, loss of the opaque
exception boundary, and operations crossing guest/host pages. A lock used only
by unaligned operations would not coordinate overlapping aligned operations.
Splitting a write into plain stores could introduce partial updates and lose
x86 atomic semantics. Any eventual supported implementation needs a coherent
overlap policy, complete range validation, and register/flags commit only after
successful completion. Concurrent decommit/protection remains separate work.

## Minimal real lifted PE fixtures

Reuse `tests/ios/hle_interlocked_generate.py`, its real fs:[0] handler, manifest
resume sites, and bounded host runner. Import the actual kernel32 functions;
test callbacks may inspect results but must not implement replacement imports.
Keep each fault case in a separate process so an expected current rejection is
recorded as failed evidence, never relabeled as a passing acceptance test.

1. Start with aligned committed CS controls: Initialize and spin-count variant;
   Enter/free, Enter/recursive, TryEnter/free and recursive; Leave/recursive and
   final release. Check LockCount, RecursionCount, OwningThread and untouched
   surrounding sentinels. Preserve normal Windows API preconditions.
2. After valid initialization, protect/decommit relevant pages, then exercise
   each operation with handler repair versus GuestResume unwind. Check exact AV
   kind/address against a defined fixture contract or Windows oracle, exception
   count, no return on unwind, HLE-depth restoration, and no partial mutation.
   Do not invent Windows guarantees for malformed CS pointers.
3. Place an aligned 24-byte structure across a 4 KiB boundary so LockCount is in
   the first page and owner/recursion in the second (for example cs=base+4088).
   Repeat across the actual host-page boundary. Independently vary READONLY,
   NOACCESS and decommit of either page; include a decommitted guest page with
   a committed host-page sibling to expose metadata bypass. A fully inaccessible
   host page is a separate case, not a substitute for these metadata cases.
4. Add nested scalar and real Interlocked faults in the CS filter; make a later
   repair revoke an earlier page to test complete revalidation. Assert no host
   lock is held across filter execution. Run contention only after scalar gates:
   two threads, explicit deadline, acquisition/handoff counts and clean join.
5. For lifted atomics, extend the existing eight-operation matrix with 32-bit
   offsets 1/2/3 and 64-bit offsets 1–7, then guest- and host-page crossings.
   Separate committed semantics from repair/unwind. Compare matching and failed
   CAS, memory/sentinels, flags and destination registers. Keep malformed
   address-wrap probes in a no-allocation validation gate.
6. Only after single-operation semantics are established, add a bounded overlap
   test mixing aligned and overlapping unaligned addresses. Use two workers and
   an external timeout/thread watchdog; preserve logs and stop on a breach.

The first useful deliverable is red evidence for the metadata-protected aligned
CS cases. That targets an ordinary imported API and avoids conflating malformed
unaligned CS inputs with supported game behavior. All native execution must use
the repository's bounded runner and the shared Mac resource budget.

## Actual unaligned red evidence — 2026-10-28

The fixture now supports `--offset 0..7` and selected `--mode` values without
changing the reservation base or repair range. Offset-specific output directories
preserve the aligned evidence. Mode 256 commits RW before entering the guest
operation and expects zero faults. Invalid guest filters save the delivered code,
access kind and address for the host oracle; an invalid record is still FAIL.

At offset 1 all eight operations pass committed semantics and fail GuestResume
fault classification: INC/DEC/XADD/XCHG/CMP32 match/mismatch/CMP64 match/mismatch.
The actual record is `C0000005`, access 0, address `20000001`; expected access is 1
for these x86 RMW instructions. This is failure evidence, not acceptance.
INC32 continue mode 0 also fails the same record check. Runtime HLE depth is 1
at Finish. See `build/atomic-offset1-matrix-report.json`, the per-operation logs,
and `build/atomic-offset1-inc32-detail.log`.

Optimized IR at `build/ios-atomic-boundary/inc32-offset1/guest-o2.ll` shows the
fallback `load atomic ... seq_cst, align 4` and `cmpxchg ... align 4`, alongside
the separate opaque aligned calls. The compiler is still given an aligned typed
atomic pointer on the fallback path. This observation neither proves general
unaligned atomicity nor establishes safe cross-page behavior.

Reproduce a failure (expected nonzero until fixed):

```sh
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 180 --threads 32 /opt/homebrew/bin/python3 -I tests/test_ios_atomic_runtime.py --prototype --lto --operation inc32 --offset 1 --mode 256 --mode 1
```

Next candidate must preserve RMW write-fault classification and an EH call edge
without treating committed arithmetic as proof of overlap/cross-page atomicity.
Do not simply route unaligned operands into aligned LDAXR/STLXR assembly or
remove the filter's access-kind assertion. No production runtime change yet.

## Scoped synchronous preflight candidate 0039

The opt-in unaligned 32/64 fallback now calls a potentially throwing runtime
boundary before each load/exchange/CAS. It validates the host pointer belongs to
the guest reservation, checks the complete operand for guest RW, dispatches write
AV synchronously, rechecks every page after repairs and settles lazy mappings
outside locks, using the existing CS/Interlocked contract. The atomic algorithm
and raw-HLE signal guard are unchanged. The aligned assembly path is unchanged.

`/opt/homebrew/bin/python3 -I tests/test_ios_unaligned_atomic.py` passed 432/432
host cases: eight operations, offsets 1/3/7, fourteen original modes plus four
guest READONLY/NOACCESS repair/GuestResume modes. Report binds source and runtime
hashes at `build/unaligned-atomic-preflight/report.json`. Negative control using
the previous boundary header still fails with the original read-kind record:
`build/atomic-preflight-red-isolated/inc32-offset1/prototype-lto-1.log`.
Aligned112 and CS focused regressions also passed. Generated code is O2/LTO;
actual hle.cpp command has O3 followed by O2 (effective O2), ThinLTO, Apple Clang
21.0.0. All39 patches replay from the pinned base and match live patched files.

This supersedes only the observed page-metadata write-classification defect for
the tested serialized within-page cases. The fallback still has typed LLVM
atomics with alignment assumptions; the committed controls on this Mac do not
prove portable unaligned atomicity. Cross-page/overlapping concurrent atomics,
concurrent VM changes, accurate full guest-register fault context and physical
execution remain separate gates. This patch is not whole-game SEH acceptance.

## Cross-16-byte committed operand — 2026-10-28

The fixture now accepts bounded offsets 0..0x3ff8, keeping its 8-byte result
read inside the original 16 KiB reservation. No runtime logic was changed.
A real lifted INC32 at offset 15, precommitted RW (mode 256, expected no
exceptions), times out under the 15-second watchdog. A matching unaligned
offset-11 control passes. Both use actual -O2 / -flto and the same full runtime.

The sample captures f_00401100+164 / _sigtramp repeatedly; the optimized
instruction at that offset is LDAR w0,[x20], after the synchronous permission
preflight. This is a committed-address alignment failure, not evidence that
0039 fixed all unaligned atomics. Actual signal code was not instrumented.
The output directory retains its old cacheline name; only a 16-byte boundary
was isolated, not a measurement of the hardware cache-line size.

```sh
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 180 --threads 32 /opt/homebrew/bin/python3 -I tests/test_ios_atomic_runtime.py --prototype --lto --operation inc32 --offset 15 --mode 256 --out-root build/atomic-cacheline-boundary-red
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 180 --threads 32 /opt/homebrew/bin/python3 -I tests/test_ios_atomic_runtime.py --prototype --lto --operation inc32 --offset 11 --mode 256 --out-root build/atomic-16byte-boundary-control
```

Evidence: build/atomic-cacheline-boundary-red.log, its sample.txt and
optimized-disassembly.txt, and build/atomic-16byte-boundary-control.log.
The first command is expected to fail on the current implementation.
A candidate must coordinate aligned and overlapping atomics; a private lock
around only the unaligned path or a memcpy fallback would not prove this.
No cross-page, contention, physical-device or whole-game acceptance follows.

## First-signal classification — 2026-10-29 (Mac only)

OBSERVED: LLDB at the actual generated `f_00401100+164` stops on
`EXC_BAD_ACCESS code=257`, `LDAR w0,[x20]`, x20=`0x702000000f`.
With Darwin Mach interception disabled for this bounded test only, a breakpoint
at the production FaultHandler entry records x0=10, siginfo.si_signo=10,
si_code=1 and si_addr=`0x702000000f`. The current SDK independently defines
SIGBUS=10 and BUS_ADRALN=1; compiled offsetof values are 0/8/24.
This establishes an alignment signal, superseding only the earlier unknown
signal-code claim. It does not establish recovery, cross-page atomicity or an
iOS hardware result. No runtime source or production exception behavior changed.

Reproduce using the already built failing fixture (not a repeated 15s loop):

```sh
/opt/homebrew/bin/python3 -I scripts/ios/inspect_atomic_fault.py \
  --fixture build/atomic-cacheline-boundary-red/inc32-offset15 \
  --out build/atomic-boundary-diagnostic-final
```

Script binds binary/guest-fixture hashes, SDK constants/layout and LLDB command;
stops at the first handler and kills only the test. `report.json` explicitly says
recovery_verified=false. `lldb.log` includes the real generated + runtime stack.
The first debugger launch exceeded its initial 32-thread limit and was stopped;
measured symbol-parsing use37–42 justified a48-thread diagnostic ceiling with
35s timeout, distinct from game workers. Initial Mach-only stops are retained
in `build/atomic-boundary-siginfo.log`; successful BSD classification is in
`build/atomic-boundary-diagnostic-final/report.json` and `lldb.log`.

BLOCKED scope: current unaligned typed-atomic implementation is unsafe for this
operand; further permission retries cannot repair alignment. No private lock or
memcpy shortcut was accepted. A future implementation needs one protocol for
aligned/unaligned/overlapping guest atomics and HLE accesses, plus ordinary access
interaction, fault delivery outside locks and concurrent VM changes. Existing
within-page serialized 432-case results retain only their stated scope. UI,
startup validation, packaging and Mac baseline tasks remain independent.


2026-10-29 read-only instruction check: the retained offset15 failing fixture
contains actual x86 `lock inc [0x2000000F]` at00401110, confirmed in
build/atomic-cacheline-boundary-red/inc32-offset15/lifted/gen_000.cpp and the
self-authored generate_atomic_fixture.py operation definition. The hypothesis
that this is merely an unlocked INC incorrectly strengthened by the lifter is
FALSIFIED for this reproduction. No rerun of the unchanged crashing case was
performed; no relaxed ordinary read/write replacement is justified by this
check. Existing whole-game optimized SEH failure remains unresolved.
