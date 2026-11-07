## 2026-11-05 HUD / minimap implementation update

The previous rendering-boundary section below is historical. The GPU compositor,
saved Hide lower HUD switch and detached movable minimap are now implemented.
Details, commands and acceptance boundaries: [HUD_CONTROLS.md](HUD_CONTROLS.md).
Local optimized/sanitized and Chinese/English UIKit checks pass; physical GPU,
continuous joystick movement and detached-map navigation await an unlocked Air.
Development build11 is installed over the existing bundle without removing data;
its launch request was explicitly rejected with `Locked`.

# View controls — 2026-11-04

Authorized inline implementation; retain pinned dependencies and the current build.

## Behavior

- Saved follow intent stays on while inspecting the map. Panning, the camera
  stick and minimap navigation suspend execution until another unit pick or
  Follow action. Zoom does not unlock. Absolute mode remains exact; buffered
  mode uses elapsed-time damping, with no 16 ms cutoff that skips 15 ms frames.
- Project the selected model's stable, unanimated body geometry through the
  current world transform and camera. Animated bones/visibility effects must
  not move the command panel. Update UIKit position at display cadence, while
  keeping expensive command pixel captures limited to four per second.
- Auto-hide overhead commands after three seconds without interaction (default
  on, saved switch). Snapshot refresh is not interaction; holding a command
  must keep it visible. Picking even the same unit opens a fresh activation.
- Hide lower HUD is independent of shortcut visibility. Keep the original
  minimap available as a separate movable view, save its position, and map its
  input back to the original game. Preserve command availability and targeting.
  Do not use ShowInterface: its hide path clears the active input controller.

## Execution and evidence

- [x] Follow exploration/cadence: failing production bridge vectors, fix,
  optimized tests and exact scratch mutation kills.
- [x] Stable body roof/display cadence and idle timeout: failing deterministic
  model/bridge/UI tests, fix, optimized/sanitized tests and scratch mutations.
- [ ] HUD/minimap: locate original render/input boundaries before implementing;
  keep original bytes/generated code local. Verify rendering and event mapping.
- [x] Chinese/English settings/help, separate-process preference persistence,
  production UIKit fixture, complete O2 iPhoneOS build and link verification.
- [ ] Record actual device evidence separately; no claim of smooth physical
  gameplay based solely on synthetic boundaries or simulator tests.

Base source: 7a39bb5; current changes recorded in the local commit/receipt. Previous receipts remain historical evidence. Missing
../game-port-knowledge checkout observed; repository-local evidence retained.

## Rendering boundary still open

HUD hiding/detached minimap is NOT implemented in this change. Confirmed from
local original disassembly: CGameUI+3f4 is CMinimap (6F36F8D0, vtable6F9401E4),
whereas +3f8 is TimeOfDayIndicator. Navigation now samples the actual minimap
frame; hit testing suspends follow without changing the original input event.

ShowInterface(false) is not a safe implementation: 6F3B3810 -> 6F2FD5C0 ->
6F2FC0F0 clears UI+1b4 (active input controller). The overhead command atlas
also comes from the original rendered HUD. Next implementation must split
world rendering and HUD composition, preserve command sampling/input, and
remap an independently moved minimap. Do not mask/crop away functioning controls
or report a settings-only switch as implemented. Local original evidence:
build/minimap-actual-constructor.asm, hud-hide-original.asm, hud-ui-constructor.asm.

## Latest verified checkpoint

Development10 (same org.refrozen.local.kevin.game) signed and installed to Air.
No device launch attempted after lockState again reports passcodeRequired=true;
physical Altar placement and follow feel remain pending. No data deletion.
Follow26 / popup36 / UIKit7 exact mutation kills with final source identity;
English final UIKit, actual display-link, separate-process preferences and native
SDL event checks retained. Logs/compile flags/artifact hashes:
build/view-controls-delivery10/receipt.json. O2/noLTO complete runtime/game App,
94560 functions, platform2 and static registrars checked. Rebuild explicitly with
--certificate build/ios-host-startup-observation.json to retain scoped launch stamp.

Device next: unlock Air, launch normally, load Orc map, select Altar of Storms
through multiple roof-effect cycles, move selected hero with Buffered mode and
inspect camera/panel cadence; also test manual pan/minimap and same-unit refollow.
These checks have not been represented as passed.
