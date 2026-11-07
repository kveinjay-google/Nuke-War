# iOS synthetic touch delivery — patch 0036

## Observed failure and source evidence

User reported that the unlocked Air could not be controlled by finger touch.
Scripted follow-file mouse events worked; those bypass SDL touch synthesis and
are not evidence that real touch works. No device operation was performed for
this focused investigation or host gate.

Pinned SDL 3.4.18 `src/events/SDL_touch.c` sends an absolute synthetic mouse
motion before the first touch button. `SDL_mouse.c` updates its internal absolute
position, but drops nonrelative motion for a relative-mode window unless
`SDL_HINT_MOUSE_RELATIVE_WARP_MOTION` is enabled (default false). The runtime
`ClipCursor` and `AttachClip` enable relative mode. Thus patch 0029's iOS absolute
motion handler never sees these events. SDL's following mouse button still
contains its current absolute x/y, but the old runtime button path ignored them
and used guest `g_mouse`, possibly just recentered by `SetCursorPos`.

## Change

Patch 0036 sets the warp-motion hint before SDL video initialization, only on
iOS. SDL then preserves the synthetic absolute motion and zeros its relative
increments while the window is in relative mode. The existing absolute mapping
handles motion; physical relative mouse motion remains unchanged.

Both iOS touch button edges map their own x/y through `ClientPoint` and the same
origin/clip transform as motion. They also refresh `g_real`/inside state used by
`SyncedCursorPos`, allowing a repeated tap with no motion after guest recenter.
Physical buttons retain the existing virtual-cursor coordinates. Button raw
input is still emitted; no new relative movement is synthesized.

## Verification

Run `python3 -I tests/test_ios_touch_chain.py`. The fixture builds the pinned real
SDL source as a static dummy-video host library if absent, with two build jobs
and a 300-second/32-thread external watchdog. Each fixture execution has a
15-second/64-thread watchdog. Its private runtime mouse switch cases and the
iOS hint statement are extracted verbatim from production source; instrumented
window mapping, guest message queue and raw-input sinks avoid needing a guest
image. SDL synthesis, relative-mode filtering, event queue and mouse position
are real SDL code, not mocked. This is deliberately not the full HLE/window
lifecycle or a UIKit finger-event test.

Before implementation the real event-chain gate failed with `FAIL touch motion
survives relative mode` (`build/touch-chain-red.log`). After implementation it
passes relative-mode touch delivery, coordinate-bearing buttons, same-point
repeat after recenter, sync-target refresh, drag/release, zero relative deltas
for touch in relative mode, ordinary relative mouse deltas, physical button
position preservation and a tap without relative mode
(`build/touch-chain-green.log`; final rerun `build/touch-chain-final.log`).

Run `python3 -I tests/ios/touch_chain_mutation_gate.py`. This invokes the actual
`tests/mutate.py` coordinator with a focused adapter: immutable SDL archive is
reused, source handler cases compile for every test, no full runtime rebuild.
Baseline, catalog replacement, expected failure classification, restoration and
TSV writing use the standard coordinator unchanged. Four catalog mutants were
KILLED: hint disabled, button mapping skipped, physical button misclassified,
and touch sync target not refreshed. No build error or timeout counted as a
kill. Evidence: `build/touch-chain-mutants-final.log`,
`build/touch-mutation/results.tsv` and individual test logs. Runtime source was
never mutated by this gate; only its scratch copy was changed.

Resource preflight: 18 CPUs/64 GiB, 58% memory free, no swap, startup free 110 GiB.
SDL build used two jobs (8 measured total threads, 8.80 seconds); mutation gate
used one compiler at a time (4 measured peak threads, 3.75 seconds). Device
acceptance, UIKit touch delivery and the signed iOS build are owned by the main
session and must be recorded there separately.

Independent read-only review found one wrapper issue: the mutation coordinator
return status was discarded. It now propagates through `sys.exit`; an injected
coordinator failure verified exit 1 (`build/touch-chain-wrapper-exit.log`), and
the complete four-mutant gate was rerun successfully after that correction.
The configured production macOS `user32_window.cpp` object also compiled in an
isolated output path (`build/touch-chain/object.log`, 1.15 seconds/2 threads).
