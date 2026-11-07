# Inventory and hardware touch support

User-authorized continuation of camera follow. Preserve normal TFT logic: no item/gold/state writes.

- Copy actual CGameUI info panel inventory geometry on the guest presentation owner. Validate hero/item identities, slot index and geometry again when dispatching. Reject stale, hidden, empty or targeting state.
- Finger tap on occupied inventory slot arms the original right-click drop cursor. Next ground tap finishes with the original left click; a shop target uses the same original selling command. Hold (550 ms) then drag to world releases a single right-slot / left-target transaction. Early drags, second fingers and lifecycle cancellation do not use or drop anything. Existing six inventory shortcuts remain item-use controls and are explicitly labeled Use.
- Physical mouse and keyboard retain SDL delivery. Either device hides shortcuts by default, leaving the settings gear and direct finger input. Settings can explicitly restore shortcuts with hardware attached. No inference of actual Bluetooth delivery from host fixtures.
- Promote the existing chat/Return control to default visible Input. The original game creates its chat field and the existing field hook opens the native keyboard; the generic focused-text composer stays in settings.
- Actual shop acceptance must record a purchase (gold and inventory before/after), a sale (gold and item removal), and invalid/too-far behavior on the real game. No PASS until observed.

Validation: independent gesture/reader/dispatch fixtures, mutation tests, pinned SDL keyboard/mouse regression, UIKit zh/en, full iPhoneOS link, and actual Mac gameplay. Latest instruction reserves the iPad for the user: no device control, installation or real Bluetooth tests.
