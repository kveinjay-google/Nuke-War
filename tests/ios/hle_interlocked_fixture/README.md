# Real HLE Interlocked guest-SEH gate

From the repository root, after building the host Release runtime:

```sh
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 \
  cmake --build build/macos-fault-release --target recomp_runtime --parallel 2
/opt/homebrew/bin/python3 -I tests/ios/hle_interlocked_host.py \
  --out build/hle-interlocked-fixture
```

The runner requires the existing real lifter at
`build/host-tools/lifter/recomp_lift` and host Release runtime at
`build/macos-fault-release/x86recomp` (`--runtime-dir` overrides it).
The host runtime is a dylib; iOS static archives cannot link into this macOS test.
The runner does not rebuild runtime/game or operate a device. Test compilation
is serial; every generation/compile/test phase uses an external 90-second,
64-thread sampled process-group watchdog. Resource snapshots precede compilation;
stop and investigate any watchdog breach.

The owner-authored PE is lifted into five real functions with zero unimplemented
instructions. It reserves a 16 KiB-aligned page at `0x20000000`, installs a real
`fs:[0]` record, and calls real kernel32 imports: InterlockedIncrement,
InterlockedDecrement, InterlockedExchange, and InterlockedCompareExchange.
Both matching and mismatching comparisons run. No test replacement implements
those imports. Filters check AV code, parameter count, exact address and write
kind. Continue repairs through real VirtualAlloc; unwind reaches the actual
manifest resume / GuestResume path.

67 cases run in separate processes: two scalar handler/continuation controls,
then each of five operation variants in thirteen modes: committed, uncommitted
repair/GuestResume, PAGE_READONLY repair/GuestResume, PAGE_NOACCESS
repair/GuestResume, nested real Interlocked fault repair/GuestResume, nested scalar filter
fault repair/GuestResume, and nested filter
fault plus PAGE_READONLY repair/GuestResume. Nested filter faults use a second
uncommitted page at `0x21000000`. Finish checks exact fault count, invalid-record
marker, handler count, continuation state, returned value, final memory, and HLE
depth 1. Unwind checks that the operation did not return. These are naturally
aligned 32-bit cases with no concurrent VM changes.

## Red evidence and correction

Before patch 0033, the expanded fixture produced 7 passes (five committed cases
plus two scalar controls) and 50 failures. Twenty uncommitted cases reached the
existing HLE fault rejection before entering the guest handler. Protected cases
instead performed the update without guest AV, because GuestMemory::Protect
changes the guest page table while host pages remain RW; Finish rejected this.
The original narrower InterlockedIncrement fixture also preserved both HLE
rejections. These reports remain **failed**, not expected-abort fix passes:

- `build/hle-interlocked-red-original/`
- `build/hle-interlocked-red-expanded/`

Patch 0033 synchronously validates committed and RW permission for the whole
four-byte operand before any atomic update; raises guest write AV explicitly;
rechecks after handler repair; and refuses unhandled/unrepaired access. Lazy
pages settle before the atomic. ImportState and GuestSyncPoint remain scoped
across dispatch/unwind. The global signal HLE-depth gate is unchanged. All API
arguments are captured before callbacks so handler changes cannot alter the
pending operation's operands.

After the bounded Release runtime rebuild, all 67 cases pass:
`build/hle-interlocked-green-final/report.json`. That report binds runtime and
fixture hashes, exact commands, actual configured runtime compilation metadata,
source snapshots, and per-case logs. Before/after library hashes must match
during each matrix. Runtime build evidence is
`build/hle-interlocked-runtime-build.log`. The unchanged real ExitThread scalar
regression also passes all 25 modes (`build/hle-interlocked-scalar-regression.log`).
Fresh fixed-base application of patches 0001–0033 matches all 193 live tools
files byte for byte (`build/patch-chain-check-v6-report.json`). This is host
evidence only.

## Remaining limits

Unaligned builtin behavior, overlapping unaligned/aligned atomic coordination,
cross-page atomic semantics, concurrent decommit/protection races, host-only
mprotect faults, arbitrary raw HLE accesses, and physical-device acceptance
remain unresolved. The new preflight does not claim synchronization with VM
changes or precise guest register/EIP reconstruction. CriticalSection HLE still
uses separate raw pointers/atomics. Do not remove the global HLE-depth guard:
other HLE paths can hold host locks or call host libraries.

`whole_game_seh_accepted` remains false even when this narrow host gate passes.
The ordinary fatal reporter writes test-specific crash reports under the
fixture's Application Support directory; no game files are changed.
