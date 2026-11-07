# Five-page launcher implementation plan

**Goal:** Deliver Home, Resources, Help, About, Licenses with existing safe import behavior.
**Architecture:** RFGameImportController owns existing import controls; LauncherPages.inc owns navigation and informational presentation. LauncherLegal holds offline notices. CMake packages legal resources with the real game App.
**Tech stack:** Objective-C++ UIKit, CMake, Python simulator harness.

- [x] Add behavioral UIKit assertions for initial Home, Import navigation, all five pages, ready state and state preservation. Run the existing simulator runner and observe the missing-page assertion.
- [x] Extract current viewDidLoad content to a resources view; add persistent navigation, minimal Home, scrollable bilingual Help/About and indexed offline legal reader. Bind Home to the real start gate and busy state.
- [x] Collect full license files from retained dependency sources; record origin hashes and host/runtime scope. Include them through CMake and the simulator fixture, with no dependency downloads or builds.
- [x] Run `python3 -I tests/test_ios_game_import_ui.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --language zh --out build/launcher-pages-pad-zh`, then English and phone variants serially; inspect actual UIKit page renders.
- [x] Run `python3 -I tests/ios/game_import_ui_mutation_gate.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034`, extend source copying for new resources. Verify existing transactional behavior survives navigation.
- [x] Bounded `cmake --build build/ios-game --parallel 1`, link audit, sign fresh copy and package personal IPA. Update STATUS, LAUNCHER, coverage and ignored recovery log. Selectively stage only this task; review staged list, commit locally.
