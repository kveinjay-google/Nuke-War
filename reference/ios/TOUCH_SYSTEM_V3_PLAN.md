# Nuke War — complete racial touch system v3

Extend the accepted painted badges to the entire control family. User authorizes routine design choices; proceed without an additional approval gate.

| Race | Shared material language | Joystick / panel details |
|---|---|---|
| Human | Navy enamel, worn gold, steel | Heraldic disc, gold compass rim, blue corner insets |
| Orc | Blackened iron, crimson leather, bronze | Riveted travel well, tusk disc, leather corner bindings |
| Night Elf | Violet, moon silver, jade | Crescent disc, carved leaf rim, jade frame corners |
| Undead | Charcoal, bone, gunmetal, spectral teal | Ribbed rim, bone disc, cold metal frame |

Components: all 55 action controls and utility badges (existing v2 paintings); full joystick well and independent thumb; wide editor/minimap bars; palette frame, close and availability markers; settings frame/rows/crest; original-game command popup framing. Keep original game command imagery, callbacks, hit targets and gestures. Active/edit borders use the race accent; no cyan edit override, no pulsing effects. Preserve native caption shelves, bilingual labels, saved positions, below-upkeep utility clearance and keyboard hiding.

One original transparent 3×4 sheet supplies 12 component sprites. Runtime load requires inspected dimensions, bounded 12-entry component storage; displacement never creates raster variants. Stretch only panel centers with nine-slice caps. Preserve old assets and visible native fallback.

Validation: RED old joystick rendering against independently cropped source sprites; actual O2 UIKit rendering for all four races, resource dimensions, invalid indices, cache reuse, panel stretching, complete-set gallery zh/en; serial production fixture and real synthesized palette touches; exact mutation checks for crop/race/thumb/stretch/integration. Complete iPhoneOS build/link/sign check. No device installation or physical gameplay claim in this art-only request.


Implementation detail: compact button bars retain16pt caps; large panels protect
32pt corner regions (96 source pixels) so leaf/tusk/bone ornaments are entirely
outside the stretched center. RFChromePanel draws without additional subviews;
RFCommandPopup still owns exactly12 original game command buttons. UIView redraw
tracks bounds changes. Each panel keeps one resizable wrapper and shares the
bounded12 source components; joystick deflection does not create new images.

Reproduce serially (simulator fixtures are local game-derived data, never Git):

```sh
python3 -I tests/test_ios_touch_layout_ui.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/touch-layout-ui-A1D7923D-en-bridge/LayoutTest.app/PopupFixtures --language zh --production-bridge
python3 -I tests/test_ios_touch_layout_ui.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/touch-layout-ui-A1D7923D-zh-bridge/LayoutTest.app/PopupFixtures --language en --production-bridge
python3 -I tests/ios/touch_artwork_mutation_gate.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/touch-layout-ui-A1D7923D-en-bridge/LayoutTest.app/PopupFixtures --system
python3 -I tests/test_ios_touch_layout_ui.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/touch-layout-ui-A1D7923D-en-bridge/LayoutTest.app/PopupFixtures --language zh --production-bridge --palette-interaction
bash scripts/ios/build_game.sh --certificate build/ios-host-startup-observation.json
python3 -I scripts/ios/verify_game_app.py build/touch-system-delivery25/ReFrozenIOS.app --map build/touch-system-delivery25/ReFrozenIOS.linkmap --report build/touch-system-delivery25/link-verification.json
```

Do not run two fixtures on the same simulator concurrently. Full fixture has
45sec process timeout/32-thread ceiling; mutation coordinator150sec per case;
App builder1800sec/64-thread watchdog and2 compiler jobs. Signing uses the
existing local development profile; no certificate/key material enters Git.
Delivery25 is local-only and must not be treated as installed or gameplay-tested.
