# Nuke War touch artwork v2 — 2026-11-05

Goal: replace generic SF-symbol game buttons with original painted fantasy
command badges, while keeping the installed touch interaction and saved layout.
User authorizes routine design/implementation decisions; no extra review gate.

Design: dark quiet inset, worn material bevel, one large recognizable object,
reserved lower label lane (native Chinese/English text, no extra hotkey caption).
Human: aged gold/royal blue; Orc: black iron/crimson/leather; Undead: cold bone,
charcoal and restrained spectral teal; Night Elf: moon silver, violet and jade.
No constant glow/pulse, small edge highlights only. Prefer painted readability
over either oversized ornament or flat system glyphs. Four original 6×6 atlases
share semantic indices. Narrow buttons retain a lower native label; wide editor
utilities compose a small badge beside text. Keep hit areas, dragging, auto theme,
keyboard hiding, position persistence and upkeep clearance unchanged.

Alternatives considered: continue vector glyphs (too generic); reuse old ornate
8-category atlas (repeats images and lacks label room); selected 36 independent
command paintings per race with one shared semantic mapping for all controls.
Hero/group/skill/item ordinals remain labels, not duplicate keyboard hints.

- [x] Generate and inspect Human master, then 3 consistent racial atlases.
- [x] Integrate bounded/cached atlas crops, full action/utility mapping, native
  labels with non-overlapping image area, wide-button treatment, joystick skin.
- [x] Verify resource packaging, all mappings and four distinct themes; actual
  O2 UIKit zh/en visual render and affected exact mutation checks. Preserve
  palette hold/scroll semantics and utility safe placement.
- [x] Build complete iPhoneOS O2/noLTO App and verify linkage/signature. Save
  preview and evidence; locally commit only original artwork/source/docs/tests.

No generated game code/data is part of these art assets. No full-gameplay or
physical legibility acceptance follows from simulator snapshots. No TestFlight
upload is requested. Do not replace user layouts or delete old art files.

## Observed delivery

Original four 1254×1254 sheets, 209px cells, were visually inspected and
integrated; actual O2 UIKit preview: `build/touch-artwork-delivery24/preview-zh.png`
and `preview-en.png`. All55 actions and utilities map to the36 semantic tiles;
aliases retain native ordinals. Every race/tile has distinct pixels. Utility
rows and the analog stick use the same palette. Old art remains untouched.

RED: `build/touch-art-red.log` fails “painted commands replace generic system
glyphs”. GREEN: final serial zh/en complete production UIKit checks and actual
Chinese XCTest palette gestures pass. Eight exact art mutants are KILLED;
`build/touch-artwork-mutation/identity.json` proves original sources unchanged
and isolated mutants restored. One attempted overlapping pair used the same
simulator; its logs are excluded in the receipt and replaced by serial runs.

Build24 complete O2/noLTO iPhoneOS App linked94560 guest entries and static HLE;
all four bundled PNG hashes match the manifest; development signature verifies.
Build peak24threads/3.14sec. Existing contentEdgeInsets deprecation and duplicate
FFmpeg archive link warnings remain nonfatal. No physical device was accessed,
no installation or TestFlight upload this turn. Air's existing App/data stays.

### Reproduce

```sh
python3 -I tests/test_ios_touch_layout_ui.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/touch-layout-ui-A1D7923D-en-bridge/LayoutTest.app/PopupFixtures --language zh --production-bridge
python3 -I tests/test_ios_touch_layout_ui.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/touch-layout-ui-A1D7923D-zh-bridge/LayoutTest.app/PopupFixtures --language en --production-bridge
python3 -I tests/test_ios_touch_layout_ui.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/touch-layout-ui-A1D7923D-en-bridge/LayoutTest.app/PopupFixtures --language zh --production-bridge --palette-interaction
python3 -I tests/ios/touch_artwork_mutation_gate.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/touch-layout-ui-A1D7923D-en-bridge/LayoutTest.app/PopupFixtures
bash scripts/ios/build_game.sh --certificate build/ios-host-startup-observation.json
python3 -I scripts/ios/verify_game_app.py build/touch-artwork-delivery24/ReFrozenIOS.app --map build/touch-artwork-delivery24/ReFrozenIOS.linkmap --report build/touch-artwork-delivery24/link-verification.json
python3 -I scripts/ios/sign_probe.py --app build/touch-artwork-delivery24/ReFrozenIOS.app --profile '$HOME/Library/Developer/Xcode/UserData/Provisioning Profiles/<PROFILE_UUID>.mobileprovision' --identity <SIGN_IDENTITY> --device-udid <DEVICE_UDID> --allow-extended-virtual-addressing
```

Run simulator commands serially. Delivery24 was copied from the completed
build/ios-game App and linkmap before setting CFBundleVersion24 and signing;
it is a local development artifact, not distributable game data.
