# Real lifted CriticalSection fixture

Run from the repository root:

```sh
python3 -I tests/ios/hle_critical_section_host.py --out build/hle-critical-section-fixture
```

Requires the existing host lifter and faultable Release runtime. Every actual CS
operation is an imported kernel32 HLE call. Reports bind the executed dylibs,
fixture, host executable and source hashes. Each phase has a 90-second external
watchdog and 64-thread ceiling. Default: 360 cases, zero unimplemented lift sites.

Layouts 0–2 preserve the original 216 cases; 3/4 protect the first 4 KiB guest
page of the structure crossing a guest/host page boundary (144 additional cases).
Use Python 3.12 or later for the existing loader fixture syntax. Rebuild the
runtime when its headers change before compiling this host fixture.

For the fault contract, red evidence, matrix and explicit coverage limits, read
`reference/ios/CRITICAL_SECTION_FINDINGS.md`. Passing is host-only serialized-VM
coverage; whole-game and concurrent-VM acceptance remain false.

Focused mutation-compatible gate:

```sh
python3 -I tests/test_ios_critical_section.py
```

It requires committed/cross-page repair/GuestResume success, then an adversarial
handler that revokes the earlier page. That process must abort with the exact
lost-access diagnostic before returning to mutation. A build failure or timeout
is not accepted as a successful fail-closed oracle. `CS_GATE_RUNTIME` selects an
isolated runtime directory and `CS_GATE_OUT` selects its evidence directory.
