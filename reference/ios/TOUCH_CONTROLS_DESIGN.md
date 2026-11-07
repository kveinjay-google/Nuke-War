# Native iOS touch controls

## Scope and chosen design

The user authorized the technical choices and implementation without approval
round trips. This design applies the brainstorming and planning skills within
that authority. It covers a UIKit overlay and deterministic gesture model;
runtime integration and signed-device verification remain separate work.

Three approaches were considered: always showing a keyboard (too much coverage
and poor touch targeting), an emulated mouse trackpad (precise but indirect),
and direct game gestures with configurable action buttons. The third approach
is chosen: direct single-finger selection/commands, two-finger camera movement,
and compact, collapsible dark-gold stone/wood control clusters. Important
controls use at least 44-point targets. Background imagery remains the game.

The transparent overlay only hit-tests visible controls, its settings panel and
edit handles. Empty space passes to the underlying SDL view. A recognizer on
the SDL UIWindow observes only gameplay touches, delays their delivery and
cancels the underlying SDL touch stream once owned, preventing duplicate mouse
input. UI touches are excluded. SDL_TOUCH_MOUSEID identifies
native absolute mouse events through the existing 0036 mapping; no platform code directly calls guest functions.

## Actions and gestures

Selection mode: tap emits left click; a single-finger movement beyond 8 points
holds left mouse at the original anchor, moves it, and releases at the end for
box selection. Command mode uses the right button for tap/drag. Two fingers
cancel/release any current mouse hold, then pan the camera with bounded arrow
key presses from centroid motion; returning within a dead zone releases keys.
Cancellation, app resignation, settings, collapse, edit and uninstall release
all held buttons, arrows and keys. Gesture recognition is separate from hit
routing, so the overlay has no opaque full-screen event catcher.

Actions include A/S/H/P, F1, Space, Escape, F10; groups 1–5 and a Ctrl-latched
assignment control; Q/W/E/R; inventory keypad 1/2/4/5/7/8. A Shift queue toggle
supports ordered commands. A/S/H/P and abilities use normal SDL keyboard
press/release. Bindings are editable from settings using a validated named-key
picker. Buttons display only the translated action name. Internal bindings remain configurable; touch controls never print keyboard shortcuts. Control-group assignment
uses Ctrl only around the next group key, then releases it.

## Settings and layout

A small persistent gear and collapse tab remain inside the safe area. Settings
show current modes and gesture instructions, scale (0.75–1.5), opacity
(0.35–1), handedness, visibility for command/group/skill/item clusters, binding
picker, layout edit and reset. Editing is a distinct mode: action buttons
never emit game input; drag changes normalized safe-area anchors and saves on
end. Done exits edit; Cancel/input lifecycle cannot leave keys held. Left-hand
mode mirrors placement. Persistence uses a versioned NSUserDefaults dictionary
containing validated finite normalized anchors, bounded scale/opacity, group
visibility and known bindings. Unknown/malformed fields fall back to defaults.
Reset removes only this controls preference namespace.

## Components and integration

`TouchControlsModel.h` is UIKit/SDL-independent geometry and gesture logic.
`TouchControls.h/mm` owns the UIKit overlay, settings, persistence and SDL event
bridge. Root adds mm to the iOS target and calls `RFInstallTouchControls()` once
before synchronous guest startup; installation polls SDL windows every 0.5 seconds and attaches
on the main thread once a UIKit window exists. It reattaches if the SDL window
is recreated. No Entry.mm or CMake changes are made by this implementation.

## Implementation and verification plan

1. Add host tests first for tap, drag threshold, command buttons, pan transition,
   cancellation and normalized safe-area/clamp/mirror geometry; observe failure.
2. Implement the deterministic model, then UIKit rendering and event bridge.
3. Implement settings, key editing, layout edit, persistence and lifecycle release.
4. Compile the Objective-C++ files for the real iPhoneOS SDK without linking the
   game. Run bounded host tests, inspect placement math, and obtain independent
   read-only review. Root integrates and owns device interaction.

Self-review: modes have explicit ownership and release paths; settings/edit
cannot leak actions into the game; stored values are bounded; default controls
remain inside safe areas; no unsupported full-match acceptance is asserted.

## Completed host validation and integration contract

The public C API is `RFInstallTouchControls()` / `RFUninstallTouchControls()` in
`platform/ios/game/TouchControls.h`. Add `TouchControls.mm` to the iOS executable,
compile that source with `-fobjc-arc` (weak delegates and timer captures), and
call install on the UIKit main thread before `rf_game_main`. Existing UIKit and
Foundation links suffice. No runtime patch is needed: events use
`SDL_TOUCH_MOUSEID`, correct window ID, SDL view logical points, zero motion
relative deltas, and complete down/up pairs. Window-local positions use UIKit
`convertPoint` into SDL's root view controller view, then normalize its actual
bounds against `SDL_GetWindowSize`, rather than device screen pixels.

Model tests: `python3 -I tests/test_ios_touch_controls.py`; the bounded process
passes tap ordering, right command, box anchor/drag, cancel, multi-touch pan,
slow movement accumulation, no trailing click after pan, extra-touch bounds,
shared-key ownership, invalid-key bounds, safe-area clamps, mirroring and
nonfinite preferences. Real iPhoneOS SDK arm64/ARC object compilation passes;
this compiles the UIKit implementation without building or launching the game.

Independent read-only review found slow-pan threshold loss and premature key-up
for duplicate remapped bindings. Both were reproduced/covered and fixed: pan
keeps its accepted reference until displacement crosses the threshold; the pure
model tracks key-owner reference counts, with only first/last SDL edges.

Focused mandatory mutation command:
`python3 -I tests/ios/touch_controls_mutation_gate.py`. It uses the standard
coordinator's baseline, exact-once mutation, classification, restoration and TSV
logic with a platform-model scratch copy. Five mutants target right-button
selection, drag cancellation, slow-pan accumulation, shared-key release and
left-hand placement; all must be KILLED. Evidence lives in
`build/touch-controls-model-final.log`, `build/touch-controls-mutants-final.log`,
`build/touch-controls-mutation/results.tsv`, and
`build/touch-controls-compile.log`. UIKit gesture delivery, visual fit on the Air,
and complete-match usability require root's separate signed-device acceptance;
none is asserted by host tests.

## First-device automation and clutter review

All action controls expose `rf.touch.<actionID>`; fixed entry points are
`rf.touch.settings`, `rf.touch.collapse`, `rf.touch.edit.done`,
`rf.touch.edit`, `rf.touch.scale`, and `rf.touch.opacity`. Settings close/reset,
cluster tabs and group switches also have stable IDs. Binding metadata is
separate from AX identifiers, so remapping does not break locators.

Review of `build/ios-air-crucible-system3.png` showed the original minimap and
command/stat HUD occupy the lower quarter. Initial visibility is now 11 basic
and battle controls; the six inventory, four skill and six group controls start
hidden. Three small upper-left tabs (`rf.touch.group.2/3/4`) reveal one optional
cluster with a single tap and hide other optional clusters. Settings may still
explicitly show several groups. Menu/Escape were moved above the lower minimap
and Shift above the lower command grid. Saved user-edited positions and explicit
visibility choices are respected. Full-size or edited layouts can still cover
game content by user choice; device screenshots remain the layout acceptance
source. SDK strict compilation passed after the AX/default visibility changes.

## Actual game input timing correction

Air test05 proves a tap sent only at contact end selects stale guest hover: the
first click after TownHall only highlights Peasant; second click selects it.
Model now emits absolute Move on first contact begin, keeping button-down
deferred until tap/drag is decided. Same test first-click now selects Peasant.
Ctrl assignment holds its modifier from arming until number touch release;
cancel releases number before Ctrl, preserving separate KeyHolds owners.
Menu/Escape/item/skill targeted actions select left-click mode. Root verified
Farm completion6/18, training, number recall, minimap and ordinary menu return
in test04d; source and exact artifact evidence in STATUS.

## Collapsed overlay keeps surface controls

Visibility is independent of gameplay gesture acceptance. Hidden buttons do not
disable tap/box/pan; modal settings and editing still block the game. Actual old
Air screenshot retained hero when tapping TownHall; fixed same input selects
TownHall on first tap. RED/GREEN model test plus ninth causal mutant and device
test09 cover this regression; evidence in STATUS.

2026-10-28 follow-up authorized UX fixes (in progress): default race theme
follows actual local player via read-only pinned1.26a player lookup; legacy manual
preference migrates to auto, explicit manual selection remains. Next: contextual
resource/enemy orders; selection-dependent pan; inverse camera and pinch;
individual icon visibility and persistent layout editing. Actual device evidence
required before declaring each complete. Current normal match paused after worker
production sequence; preserve process until checkpoint review.

### Individual layout editing (implemented 2026-10-28)

Settings → Edit Layout reveals all action icons, including disabled groups. Drag repositions an icon; a tap toggles individual visibility. Hidden icons remain as translucent previews while editing, so users can restore them. Pan recognition takes precedence over taps. `hiddenIcons` and normalized `positions` share the existing versioned NSUserDefaults dictionary; changes save immediately and Done saves again. Fixed Settings/Done controls remain reachable. Chinese and English instructions are included. Air M4 cold process restart test passed (see STATUS checkpoint).


## 2026-10-28 quieter touch controls

All action and utility buttons use one central symbol above an opaque 18-point
bottom label strip. No bitmap atlas, corner badge, duplicate emblem or shortcut
is drawn on these buttons. Skill/item numbers identify actual slots rather than
keyboard keys. Human blue/gold, Orc iron/crimson, Undead violet/plague-green and
Night Elf dark teal/moon-jade surfaces follow the existing race observation.
Normal borders are one point; active controls use two points without colored glow.
The existing normalized layout, hidden controls and bilingual preferences survive.
The hardware keyboard policy uses GameController GCKeyboard, polled on the existing
main-thread refresh: connecting releases held inputs and disables the touch
recognizer as it hides the overlay; disconnecting restores it only in a map.
Physical keyboard connection requires device verification; host policy tests alone
are not evidence of accessory detection.

### Native text entry checkpoint (2026-10-30)

The map settings “操作与显示 / Controls and display” page exposes “输入文字（存档名等） / Type into game”. First focus the original game text field. Native UIKit composition accepts a committed value and queues ANSI WM_CHAR bytes to the existing guest window. Cancel sends nothing; Insert does not press Return; Backspace sends one character8. Reject empty, >128 UTF-16 units, controls and lossy codepage conversion (936/1252). Menu-only replay naming remains pending.

Reproduce host checks with `python3 -I tests/test_ios_touch_text.py`, `python3 -I tests/test_ios_native_text_event.py`, and `python3 -I tests/test_ios_text_mutations.py`. The latter compiles each production fixture with shared mutation registry/scratch machinery without unrelated LLVM/lifter prerequisites. All four intended assertions kill their mutants. Full App build: `python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 cmake --build build/ios-game --target ReFrozenIOS --parallel 2`. Device tests must separately verify focused save field, cancel, insertion, backspace, save/cold-load and Chinese DBCS behavior; host tests do not establish those results.


### Keyboard and finger coexistence — current correction

Connecting a hardware keyboard hides the virtual overlay but retains direct
finger selection, contextual taps and camera gestures. RFGameGesture now sets
UIKit allowedTouchTypes to Direct only; indirect mouse/trackpad events remain
on the SDL pointer path. Previously keyboard presence disabled the recognizer
entirely. Existing native-modal and overlay filtering remains in force.
Host model and actual initializer-boundary tests pass under O2/LTO; these do
not prove real mixed-device behavior. Air installation currently fails storage
preflight, so mixed keyboard/finger hardware acceptance remains unverified.
