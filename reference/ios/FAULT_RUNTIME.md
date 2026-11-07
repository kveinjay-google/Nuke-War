# Optimized Darwin fault runtime evidence — 2026-10-28

Branch `port/ios-native`. Additive patch `0025-darwin-faultable-memory-boundary.patch`.
This is an opt-in correctness path, not whole-game/iOS SEH acceptance.

## Root cause and actual compiler settings

VERIFIED: Apple clang 21.0.0 (clang-2100.1.1.101), arm64 Darwin.
`tests/test_ios_fault.py --optimize` is unchanged and still fails with uncaught
`ProbeFault` / SIGABRT. `build/fault-runtime/FaultProbe-O2.ll` marks the local
faulting write `nounwind`; its caller has `call`, not an exception edge.
Frame pointers alone cannot restore a catch the optimizer removed.

The existing Mac baseline runtime is Debug (`-g`, no optimization); generated
objects nevertheless use `-O2 -g0 -fno-strict-aliasing -fnon-call-exceptions
-ffp-contract=off -fno-fast-math -fno-omit-frame-pointer
-mno-omit-leaf-frame-pointer`. That baseline has no LTO flags.

A separate `build/macos-fault-release` was configured Release, arm64,
`CMAKE_INTERPROCEDURAL_OPTIMIZATION=ON`, `RECOMP_FAULTABLE_MEMORY=ON`.
Its runtime defaults use `-O3 -DNDEBUG -flto=thin`, with explicit final `-O2`
overrides on dispatch/stall/HLE/process hot paths; generated fixture code
uses `-O2 -flto`, including ordinary compiler-visible exception handling.
Runtime build: 348 steps, exit 0, 21.59 s, peak two measured process-group
threads. The final mapping-cleanup rebuild: exit 0, 3.11 s, peak two threads.
Builds used two jobs, external 1800 s / 32-thread bounds. This is host evidence.

## Implemented opt-in boundary

`RECOMP_FAULTABLE_MEMORY` makes lifted `Rd`, `Wr`, `RdF80`, and `WrF80`
call `rf_faultable_copy(void*, const void*, size_t)` through `MemoryCopy`.
The implementation is a framed Darwin arm64 assembly byte-copy loop with
DWARF unwind information. Its implementation stays opaque to LLVM even at
LTO; its declaration has no `noexcept`/`nounwind`. This supplies a real
potentially throwing call boundary at each covered memory operation.

The flag defaults OFF. Existing generated files need recompilation, not
relifting. The assembly has memcpy's nonoverlap contract and preserves the
AAPCS64 nonvolatile state it uses. No guest page permissions, fault filters,
or continue/unwind decisions are bypassed. Byte-copy performance has NOT
been accepted; the implementation deliberately prioritizes a testable ABI.

VERIFIED IR: generated-original.ll infers a nonthrowing leaf;
generated-boundary-lto.ll retains invokes to rf_faultable_copy. Logs and IR
are under `build/fault-runtime` and are ignored/local.

## Real lifted/runtime tests

`tests/test_ios_fault_runtime.py` assembles a synthetic owner-created x86 PE
with Apple's integrated assembler (ELF text extraction), runs the pinned real
`recomp_lift`, and links its actual generated functions against the real
runtime. No proprietary game bytes are used. Final fixture: five functions,
zero unimplemented instructions. It installs a real guest fs:[0] record;
its generated guest filter checks STATUS_ACCESS_VIOLATION, two parameters,
exact primary address `0x20000000` and read/write access kind (0/1), plus
exact nested address `0x21000000` and write kind 1 only in nested modes.
VirtualAlloc/VirtualFree are real runtime HLE operations.

The tested path is FaultHandler -> RaiseAccessViolation -> DispatchException
-> CallGuest -> generated filter. Continue commits the reserved page and
retries the original access. Unwind executes a manifest resume site, throws
GuestResume, is captured in the signal handler, redirects outside the signal
handler via RedirectToCall, reaches the generated owner's catch, and resumes
through the real Resume/Dispatch loop. The continuation marker, exact fault
count, nonleaf callback count, and HLE-depth restoration are checked.

VERIFIED: 25 cases pass with generated `-O2 -flto` and the Release/LTO runtime:

- Leaf/nonleaf, direct/indirect, write/read, continue/unwind (16 cases).
- A real HLE import calling back with CallGuest, continue/unwind (2 cases).
- A generated guest filter that itself faults, repairs the nested page, then
  continues or unwinds the outer write/read fault (4 cases).
- Two successive GuestResume deliveries into the same owner, including a
  nested-filter variant; Resume's catch-loop runs the continuation again
  after a real decommit and second fault (3 cases).

Negative control with the boundary OFF still aborts for direct leaf unwind,
including nested variants (modes 1,9,33,41). The unchanged original isolated
fault reproducer remains failing. These failures are not waived.

Reproduce after building the dedicated Release runtime:

```sh
/opt/homebrew/bin/python3 -I tests/test_ios_fault_boundary.py
/opt/homebrew/bin/python3 -I tests/test_ios_fault_runtime.py --lto \
  --runtime-dir "$PWD/build/macos-fault-release/x86recomp"  # negative control
/opt/homebrew/bin/python3 -I tests/test_ios_fault.py --optimize  # original negative control
/opt/homebrew/bin/python3 -I tests/test_ios_stack.py
```

`test_ios_fault_boundary.py` additionally tests zero-length copy, sizes 0–128,
16 alignments, untouched surrounding bytes, and copies ending immediately
before protected guard pages, at `-O2 -flto` with a watchdog.

## Real cleanup defect found and fixed

VERIFIED failing test first: callback unwind mode 17 reached its continuation
with HLE depth 2 instead of 1. CallGuest restored its enclosing import depth,
but CallThunk's manual decrement and watchdog-state restoration were skipped
by GuestResume. `ImportState` RAII now restores depth and watchdog fields on
normal and exceptional exits. Mode 17 now passes. See callback-cleanup-red.log
and full-release-lto-final.log.

RunOnMainThread now owns its mmap with a scoped deleter, so an exception that
leaves RunOnStack cannot skip munmap. The synchronous stack prerequisite
runs the production stack_ios.S with `-O2 -flto`: same pthread, stack bounds,
three C++ destructor scopes, escaping throw, and mapping release across three
iterations. Release is checked with mach_vm_region; Darwin mincore can report
success for an unmapped hole and is not used as proof. This synchronous test
establishes assembly unwinding/RAII, not a device RunProcess exception test.

Mutants IOS-F1 (replace the opaque boundary with memcpy) and IOS-F2 (omit
HLE depth restoration) are registered. Their corresponding negative controls
have been observed, but the repository's full scratch mutation runner has
NOT been run for them; its hardcoded old LLVM/dependency paths and unbounded
Ninja invocation need environment adaptation before safe use on this machine.
No mutation milestone is signed off here.

## Strict physical Air fixture result (2026-10-28)

VERIFIED: root signed, installed and ran each of the 25 modes as a separate
process on the physical Air. All reports pass the strict collector, including
exact primary/nested address and access kind, fault count, continuation/touch
count, main-thread execution, five linked generated functions and HLE depth 1.
The guest's real ExitProcess terminates each launch after atomic report writing.

- Build ID: `fad2286786bbab435147155620e067cabc19630b347dd240efaf70efefd4cc2e`.
- Self-authored fixture SHA256: `23c23c76587aef18e7f6519cc41a4c1c4223c159777d88d0f7aef29e9204d1d7`.
- Reported device/OS: iPad, iPadOS `26.6.2`; compiler Apple clang
  `21.0.0 (clang-2100.1.1.101)`, iPhoneOS arm64 / SDK 26.5 / deployment 16.0.
- Actual flags are mixed: runtime defaults `-O3 -DNDEBUG -flto=thin`;
  dispatch/HLE/process append final `-O2`; generated objects append final `-O2`
  with ThinLTO, non-call exceptions and non-omitted frame pointers. The embedded
  manifest records the actual configured flag strings, fixture hash and source
  snapshot. Post-build verification compared that snapshot with the sources.
- Raw local evidence: `build/device-air-fault-runtime-strict/`; aggregate:
  `build/ios-fault-runtime/air-strict-summary.json`. These ignored evidence
  artifacts are not committed. Later source changes do not redefine this binary.

Recheck the preserved reports without rebuilding or accessing the device:

```sh
python3 scripts/ios/check_fault_runtime_reports.py build/device-air-fault-runtime-strict \
  --expected-build-id fad2286786bbab435147155620e067cabc19630b347dd240efaf70efefd4cc2e
python3 tests/test_ios_fault_reports.py
```

The collector requires that exact build ID and consistent compiler, OS/device
metadata and actual optimization flags across the reports; rejects pending,
wrong-build and mixed reports; and validates all expected mode counters. Its
host regression accepts a complete matrix and rejects seven corrupted variants.
The ordinary device-model string is not a device serial number; root's launch
and copy evidence establish the physical Air used. Result remains
`whole_game_seh_accepted: false`. Raw HLE faults, atomic correctness, unaligned
and cross-page atomics, arbitrary nested unwind, live-register precision,
performance and long-session resource behavior are outside these 25 modes.

## Signal-stack ownership correction (patch 0032, 2026-10-28)

The old `InstallSignalStack` allocated 16 MiB without checking mmap/sigaltstack,
saving the prior alternate stack, or releasing its mapping. InitDispatch's
handler setup installed once on the main pthread, then RunGuestThread installed
again on that same pthread; every worker/service installed another independent
mapping. pthread exit does not unmap these process-level anonymous mappings.
The red test linked the old actual Release runtime and observed different
addresses on two installs, failing before it restored/freed both test mappings
(`build/ios-tests/signal-stack-red.log`). RSS depends on touched pages; the
leak was a 16 MiB reservation per install, not necessarily 16 MiB resident.

`ScopedSignalStack` now owns only its new mapping and saves the old configuration.
Repeated Install on the same owner is idempotent. Main ownership surrounds
InitDispatch and RunOnMainThread on the original UI stack. iOS worker/service
ownership surrounds RunWithGuestHostStack on the ordinary pthread bootstrap
stack; desktop workers own it at their entry. Global handler setup and inner
RunGuestThread no longer perform duplicate naked installs. The alternate signal
stack belongs to the pthread and remains independent of the switched 256 MiB
host stack. Nested fault delivery borrows it without constructing another owner.

Close requires fault depth zero, no SS_ONSTACK, and a local SP outside the owned
mapping. It restores the old enabled configuration, or disables the alternate
stack if it was previously disabled, before unmapping. It never frees the old
external stack. Query/restore failure or a foreign replacement retains the
mapping; an unmap failure remains retryable. The noexcept destructor diagnoses
an unsuccessful Close and deliberately leaks that mapping instead of freeing
memory the kernel might still use. No teardown is attempted inside FaultHandler.
Darwin's actual SS_DISABLE syscall needs a nonzero valid size: size zero returned
ENOMEM on this Mac despite its manual saying the size is ignored. The disabled
restore uses null address and the production size; its address is never mapped.

VERIFIED on Mac at O2/LTO: `tests/test_ios_signal_stack.py` covers normal return,
three sequential joined pthreads, C++ unwind across production stack_ios.S,
external old-stack restoration, repeated Install/Close, nested SA_NODEFER signal
handlers rejecting active cleanup, and query/allocation/install/restore/release
failure injection. It uses a 20-second/8-thread watchdog with at most two test
threads alive. `tests/test_ios_fault_runtime.py --prototype --lto --thread-exit`
also passes all 25 real lifted/runtime modes: real guest ExitThread is caught by
RunGuestThread, RunProcess returns, prior altstack is restored, and mach_vm_region
confirms the owned signal mapping was released after nested/GuestResume paths.
Evidence is `build/ios-tests/signal-stack-{green,real-runtime}.log`.

This is host lifecycle evidence; physical-device cleanup, pthread cancellation,
uncaught host exceptions, and process-abort paths are not accepted by these tests.
Real ExitProcess uses `_Exit`, bypasses C++ cleanup and lets process termination
reclaim mappings; the earlier physical 25-mode ExitProcess matrix is therefore
not a signal-stack destructor test. Whole-game SEH remains unaccepted.

## Remaining exclusions / acceptance blockers

VERIFIED: the strict full-runtime scalar fixture completed all 25 physical Air
launches; see the build-bound evidence below. This closes only that fixture
gate, not whole-game exception correctness.

UNRESOLVED by this scalar fixture: generated atomic accesses and their
ordering/unaligned semantics. The separate atomic boundary work has its own
implementation and validation gate; inclusion of atomic source bytes in this
build ID does not mean its 25 scalar modes execute or accept atomic operations.

UNRESOLVED: HLE GuestMemory read/write and raw/bulk guest pointers are separate
paths. FaultHandler intentionally rejects guest delivery while HLE depth is
nonzero; callback transitions are now tested, arbitrary HLE memory faults are
not silently converted into guest faults by this patch.

UNRESOLVED: physical-device signal-stack restoration/release (host lifecycle
coverage above), all nested-unwind combinations, exact live guest
register context (the runtime still uses last-spilled registers), performance,
and long-session/device resource behavior. Existing signal dispatch calls
complex runtime/guest code from the handler; this work does not establish
POSIX async-signal safety for arbitrary interrupted host library states.

## Raw generated atomic audit and bounded implementation plan (2026-10-28)

Historical pre-implementation audit. This source/generated-code audit does not close the
Release atomic exception gate or establish whole-game SEH correctness. It does
not block a separately authorized, bounded startup observation: that observation
must retain the pending atomic/raw-HLE exclusions and cannot promote a startup
result into exception-correctness acceptance. The original optimized path's
known failure remains a negative control; an opaque scalar-copy fixture passing
does not validate raw atomics.

The current local `game/generated/ios-126a/*.cpp` contains 87 static atomic
instruction sites (not runtime invocation counts), identified by AtomicPtr use:

| Generated instruction path | Sites | Current emission / helper |
| --- | ---: | --- |
| Locked read-modify-write CAS loop | 61 | `tools/x86recomp/tools/lifter/emit.cpp:664–669` |
| Memory XCHG, with or without explicit LOCK | 9 | `emit.cpp:2030` |
| Locked CMPXCHG | 3 | `emit.cpp:2178`, `lifted.h:415` CasSeen |
| CMPXCHG8B | 14 | `emit.cpp:2170`, `lifted.h:423` Cmpxchg8b |

There are 73 uint32_t sites and 14 uint64_t sites; no uint8_t/uint16_t atomic
sites were found in this generated game. Module counts are war3 10, game 9,
Storm 7, Mss32 47, msvcr80 6, ijl15 6, and Msseax2 2. AtomicPtr in
`tools/x86recomp/src/runtime/lifted.h:407` only casts the guest pointer.
The generated builtins and inline CasSeen/Cmpxchg8b therefore bypass MemoryCopy
and its opaque potentially-throwing call. These findings describe this local
cache and must be recounted after relifting or emitter changes.

The next bounded implementation should first replace the physical accesses
with opaque assembly entry points for atomic load, exchange, and strong
compare-and-swap returning the observed old value. Their declarations must
remain potentially throwing under LTO. Keep the existing generated arithmetic
and flags calculation: commit flags and XADD's returned register only after a
successful update; preserve CMPXCHG accumulator/failure behavior and CMPXCHG8B's
ZF-only flags change and EDX:EAX failure result. Preserve each width and seq_cst
ordering. Use complete frame records/CFI and retain strong-CAS retry semantics.
The implemented CAS also attempts an old-value writeback on mismatch, preserving
the x86 write-cycle/read-only-fault behavior and clearing the exclusive monitor
through STLXR rather than an early mismatch return. Conservative barriers can be
used initially; performance optimization requires separate measurements.

Two semantic prerequisites prevent an aligned-only implementation from being
accepted as the complete atomic solution:

- A host exclusive RMW can fault on its initial read, but the guest instruction
  is a write access for exception-record purposes. Classify the atomic PC range
  and operation rather than blindly using the host ESR WnR value. A continuing
  handler must retry the operation; GuestResume must unwind through an ordinary
  EH call edge without prematurely committing flags or destination registers.
- ARM64 exclusives require natural alignment, while these x86 instructions can
  address unaligned memory. Raw AtomicPtr does not prove dynamic alignment.
  An unaligned slow path must coordinate with overlapping aligned atomic
  operations, handle the full operand range before any write, and avoid partial
  stores on a cross-page failure. A lock used only by the unaligned path cannot
  provide that coordination. The precise slow-path/memory-mapping design remains
  open; rejecting or omitting these cases is an explicit remaining limitation.

Use self-authored PE instructions lifted by the real host lifter, not hand-written
replacement C++ functions. The meaningful test matrix is:

- LOCK INC/DEC/XADD, implicit/explicit-lock XCHG, LOCK CMPXCHG and CMPXCHG8B;
  cover the game's 32/64-bit widths and any additional advertised 8/16-bit API.
- Exact old-value returns, successful/failed compare, carry/overflow and preserved
  flags, accumulator subregister behavior, and 64-bit register pair results.
- Uncommitted and read-only operands, handler repair-and-continue and GuestResume;
  check exact address/access kind/count and unchanged state before completion.
- Direct leaf, indirect call and real HLE callback paths; nested handler fault
  and a second fault after recovery, with HLE-depth restoration assertions.
- Aligned, unaligned and cross-guest/host-page operands; failed cross-page writes
  must not leave partially modified memory.
- Small bounded competing-thread cases for lost updates and overlapping widths,
  plus a seq_cst ordering test. Use at most four workers, external timeouts and
  process-thread monitoring; do not use resource exhaustion as a negative test.

Retain the original optimized failure as a negative control, then validate the
new boundary with Release runtime, optimized generated code and ThinLTO on the
physical device. Bind reports to that build and fixture. Neither this plan nor
its site census constitutes an implementation, a build result, or device PASS.

### Aligned atomic host implementation (patch 0031)

Patch 0031 supplies opaque potentially-throwing ARM64 entry points for naturally
aligned 32/64-bit RMW load, exchange and strong CAS, with frame records/CFI and
conservative seq_cst barriers. The atomic PC range is classified as a guest write
even when its first host load faults. The emitter and CasSeen helper use these
entry points; the existing generated game cache has not been relifted, so its
direct RMW/XCHG builtins do not yet use the new emitter.

`tests/test_ios_atomic_boundary.py` passed both builtin and boundary primitive
variants plus 112 real lifted PE cases (eight operations × fourteen modes) with
Release runtime, optimized generated code and ThinLTO. Cases include successful
and failed compares, flags/register results, continue/unwind, HLE callbacks,
nested/second faults and explicit host read-only mapping repair. The original
optimized XADD fixture remains a failing negative control. Evidence is under
`build/ios-atomic-boundary/`, including `host-report.json` with runtime SHA256.

This is aligned host evidence only. Unaligned and 8/16-bit operations retain
the prior builtin fallback; cross-page atomic semantics, overlapping unaligned
coordination, exact full guest-register fault context and physical device
acceptance remain unresolved. Read-only fixture cases use host mprotect; they
do not establish guest VirtualProtect enforcement. MemoryCopy and patch 0025
are unchanged by this atomic work.

### Scoped worker stacks and signal-stack ownership (0030 / 0032)

Patch 0030 uses a normal pthread bootstrap and production RunOnStack with the
existing 256 MiB host stack capacity, a low guard page, explicit mapping ownership
and syscall diagnostics. Patch 0032 replaces repeated unowned alternate-signal
stack installation with ScopedSignalStack: restore the previous stack before
unmapping, retain mappings on failed restoration, and reject close while active.
Main and worker scopes live on the original native stack. Failures are reported,
not silently ignored. Darwin disabling uses a valid stack size; null plus zero
was independently observed to fail with ENOMEM.

Fresh host checks at -O2/-flto passed on 2026-10-28:
`python3 -I tests/test_ios_host_thread_stack.py` and
`python3 -I tests/test_ios_signal_stack.py`; logs
`build/ios-root-host-stack-resume.log` and
`build/ios-root-signal-stack-resume.log`. They cover normal return, C++ unwind,
previous signal-stack restoration, guarded active close, injected syscall
failure and mapping release. The real runtime thread-exit fixture also passed
25 modes (`build/ios-tests/signal-stack-real-runtime.log`); this is host evidence.
Fresh fixed-base application of patches 0001–0032 matches all 193 live tools files
byte for byte (`build/patch-chain-check-v5-report.json`).

The complete Air game includes both changes but is still blocked before menu:
ordinary signing permits ten cumulative 256 MiB mappings, nine active at the
observed peak; attempt eleven fails ENOMEM, later signal-stack allocation also
fails. RSS is approximately 255 MB. These observations do not establish physical
memory exhaustion or a fixed iOS stack limit. Official extended virtual addressing
with a matching project-specific profile is the next isolated experiment. Neither
host checks nor successful App linking establish whole-game SEH or playability.

## Current evidence superseding historical atomic/cache blockers — 2026-10-28

Atomic generated cache has been relifted (242cpp,94,560functions,11moduleHARDPASS) and fulliOSApp linked/deployed. Air strict112aligned atomic fixture reportsPASS: build/ios-atomic-runtime/air-strict-full-summary.json. Fullgame actual Human-medium Booty match reached13:16 normal defeat/score and menu; no fullSEH acceptance follows. Patch0033 real HLE Interlocked synchronous RW preflight retains global fault gate;67host casesPASS plus25ExitThread regressions. See tests/ios/hle_interlocked_fixture/README.md for red/green evidence. Device HLE tests, unaligned/cross-page atomics, other raw HLE accesses and whole-gameSEH remain unresolved.
