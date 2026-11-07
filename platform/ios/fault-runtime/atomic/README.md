# Combined aligned atomic fixture

This independent target embeds one self-authored PE with eight real x86 atomic
operations, lifted by the real host lifter into five functions. Each launch
selects one operation and one mode. It links the complete static runtime and HLE
libraries, including opaque ARM64 atomic assembly. It does not use the game PE or
generated game code, and it does not change the scalar fixture's target or ID.

Build and verify without signing or device access:

```sh
bash tests/ios/build_atomic_runtime.sh
```

The host stage runs 112 cases against a Release runtime. iPhoneOS uses runtime
Release `-O3`, dispatch/HLE/process `-O2`, generated `-O2`, ThinLTO, exception and
frame flags. `atomic-build-manifest.json` binds the PE, generated C++/table,
expected values, generator, entry point, runtime sources and configured flags.
The post-build check rejects source drift, missing atomic symbols, undefined
boundary calls and a simulator binary. `build-report.json` binds the executable
hash and reports `device_run: false`.

For a separately authorized device run, sign and install
`build/ios-atomic-runtime/ReFrozenAtomicRuntime.app` with a profile matching
`org.refrozen.local.kevin.atomicruntime`. This fixture has no workers and does
not require the game's Extended Virtual Addressing profile. Keep device access
exclusive. Launch sequentially, terminating the prior process, with arguments:

```text
--atomic-operation=inc32 --fault-mode=0
```

Operations: `inc32 dec32 xadd32 xchg32 cmp32 cmp32fail cmp64 cmp64fail`.
Modes: `0 1 2 3 4 5 16 17 32 33 65 97 128 129`.
There must be 112 separate launches because guest ExitProcess calls `_Exit`.
Modes 128/129 explicitly use host `mprotect(PROT_READ)` and test physical
read-only faults; this does not establish guest VirtualProtect enforcement.

Each launch atomically replaces `Documents/atomic-OP-mode-N.json` with a pending
record before running guest code. Completion records contain the same embedded
build metadata, operation, mode, exact fault gate, counters, register/flags and
memory results, unique run ID and device metadata. Collect Documents into a
fresh directory and validate against the exact build manifest:

```sh
python3 -I tests/ios/check_atomic_reports.py /absolute/path/to/collected/Documents \
  --manifest build/ios-atomic-runtime/atomic-build-manifest.json
```

The collector rejects missing/duplicate cases, pending/stale reports, mixed
builds/devices, incorrect results or counters, duplicate run IDs and absent
optimization flags. Synthetic collector regression tests are separate from
physical-device evidence:

```sh
python3 -I tests/ios/test_atomic_reports.py
```

Scope is aligned 32/64-bit opaque atomics only. Unaligned/8/16-bit atomics,
cross-page semantics, arbitrary raw HLE accesses, complete guest-register fault
context, performance and whole-game SEH acceptance remain excluded.
