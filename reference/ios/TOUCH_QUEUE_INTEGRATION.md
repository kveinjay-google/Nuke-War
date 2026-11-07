# Native touch queue integration — 2026-10-29

## Implemented boundary

The fixed lifter's existing `replace` manifest directive retains the four original
TFT 1.26a function bodies with `_lifted` names. Direct calls and the generated
function table still use the project wrappers. No lifter/runtime dependency was
upgraded. The wrappers call the original functions and do not change guest
registers, game memory, selection, orders or return values.

| Address | Role |
|---|---|
| 6F6C6040 | Observe insertion into the original shared 16-slot ring |
| 6F6C60B0 | Observe removal; associate exact outputs with the active pump |
| 6F6C6720 | Bind the dequeued record to one pump activation |
| 6F631490 | Consume the candidate once within a lexical callback scope |

Shared bookkeeping tracks queue base, guest thread, expected head/tail and
operation tickets. Unexpected changes, ownership switches, overlapping operations
and exceptions discard eligibility. Guest accesses and original function calls
are outside the bookkeeping mutex. Timestamp changes are allowed in the ring;
pump and dispatch output snapshots must match exactly. Dispatch additionally
requires the known caller return address, stack activation and contiguous output
addresses. Unknown callbacks mask any outer token and restore it on return.
Process entry resets the sidecar; epoch checks also reject pending records held
on other host threads after reset. Nested pump unwind clears nested candidates.

Tokens are provenance evidence, not command authorization. Snapshot matching does
not detect writes subsequently restored to identical bytes. Fresh target picking,
selection capabilities, modal exclusions and the normal game command path must
still be implemented before enabling automatic harvest/attack.

## Verified without physical devices

- `tests/test_ios_touch_game_queue.py`: 108 assertions at O2/LTO with ASan/UBSan;
  includes repeated stack-preservation checks. The two actual owner-generated
  ring bodies run unchanged. Pump and final dispatcher are test shims; this is
  not a complete game/runtime SEH test.
- Seven compiled behavior mutations are killed by their expected runtime
  assertions. Payload mutation removes both redundant snapshot checks. The first
  single-check payload mutation survived because the other check still rejected
  it; that run is retained and is not reported as seven successful kills.
- Existing self-authored generated leaf/nonleaf replacement fixture passes all
  25 full-runtime scalar fault-prototype cases at O2/LTO, with actual guest SEH,
  Resume and ExitThread cleanup. This verifies the replacement mechanism, not
  these four game's functions under every fault, nor whole-game exception safety.
- Fresh full 11-module structural audit: HARD PASS; reachable unimplemented 0,
  documented-unreachable 744 sites / 10 functions. The validator now recognizes
  retained `_lifted` bodies and attributes their markers to the correct function;
  all original structural checks remain enabled.
- Two independent fresh lifts produce identical 242 C++ files. Compared with the
  prior atomic cache, only four definition names in gen_game_140.cpp and
  gen_game_153.cpp change; table.cpp is identical. Original cache files were
  preserved in game/generated/ios-touch-queue-before-20261029 before adoption.
- Full iPhoneOS App and Mac executable compile/link using existing caches.
  iOS Mach-O platform 2, 94,560 public generated entries, all eight observer/original
  symbols and the wrapper object are present. Existing authorized extended-VA
  profile signing and deep/strict verification pass. No device was queried.
- Mac Booty Bay normal-input diagnostic renders the actual map and selected
  peasant; captured gold increases 500 to 540. The read-only LLDB attach stalls
  and times out after 55 seconds, so no internal queue trace is claimed. Outer
  watchdog exits 1 at 65.53 seconds / 46 session threads; game is deliberately
  terminated (-15). This is a diagnostic, not a full match or clean-exit pass.

Evidence: build/touch-game-queue-{final-source,mutations-integrated,
runtime-regression,lift-repeat,ios-final-build,ios-final-link,ios-final-sign,
mac-final-build,mac-smoke}.log; build/touch-game-queue-{generated-identity,
repeat-identity,symbols}.json; game/attempts/host-touch-ring-wrapped-20261029/.
The initial Mac run above used the diagnostic cache's unoptimized wrapper;
this was detected from actual compiler commands, not the build-type name.
The wrapper is now explicitly O2. Final independent (no debugger) O2 run:
game/attempts/host-touch-ring-o2-20261029/; all three screenshots present,
selected peasant and gold 500→540 visually verified, external watchdog exit0,
44.23s/36 session threads, deliberate game termination -15. Receipt binds final
binary, source, input and compile database hashes. This is still not a full match.
Both targets' three affected TUs are actually O2/no LTO; exact commands in
build/touch-game-queue-compile-config.json. build_game.sh now always exports the
current compilation database; its old stale file was not accepted as evidence.

## Reproduce

Run from the repository root; game data and generated code stay local/ignored:

```sh
/opt/homebrew/bin/python3 -I tests/test_ios_touch_game_queue.py
/opt/homebrew/bin/python3 -I tests/ios/touch_game_queue_mutation_gate.py
/opt/homebrew/bin/python3 -I tests/test_validate_replaced_body.py
/opt/homebrew/bin/python3 -I tests/test_ios_lift_preflight.py
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 120 --threads 32 \
  /opt/homebrew/bin/python3 -I tests/test_ios_fault_runtime.py \
  --wrapped-functions --native-touch --prototype --lto --thread-exit \
  --output-dir build/touch-game-queue-runtime-regression
# Use a NEW output path. Third argument explicitly supplies the retained analysis.
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 16 \
  bash scripts/ios/lift_local.sh game/ios-input-126a \
  game/generated/ios-touch-queue-new game/generated/ios-126a-atomic-symbols
bash scripts/ios/build_game.sh
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 \
  cmake --build build/macos-baseline --target refrozen --parallel 2
/opt/homebrew/bin/python3 -I scripts/ios/verify_game_app.py \
  build/ios-game/ReFrozenIOS.app --map build/ios-game/ReFrozenIOS.linkmap \
  --report build/touch-game-queue-ios-final-link.json
```

The build script validates/stamps the existing adopted generated cache. A fresh
output is not silently selected over that cache. Signing uses the existing local
profile/certificate through scripts/ios/sign_probe.py with explicit App and
extended-VA opt-in. Keys, profiles and generated game bodies are not committed.

## Next executable work

Prove original fresh picker/target capability and modal rules on the owning guest
thread; use the token inside the exact dispatched record rather than a global
last touch. The unaligned cross-16-byte atomic SIGBUS and whole-game optimized
SEH gate remain unresolved independently. iOS cold launch, revised touch UX,
normal full match, cold save/load and specified DotA AI full match still require
physical-device acceptance in a later authorized device phase.
