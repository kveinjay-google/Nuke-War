# Skill long press implementation

User-authorized design: short tap retains the original left click; a stationary 0.55-second direct finger hold on a command emits one right click. Applies to the original HUD and overhead command panel. Floating shortcut holds retain layout editing. Movement, multitouch, selection/page changes, settings and background cancel pending holds. No game ability state is synthesized.

- [ ] Add failing optimized model, owner-dispatch and Win32-message tests.
- [ ] Add bounded hold consumption; cache HUD state on the guest owner, never read game memory from the UIKit timer.
- [ ] Carry the mouse button through the existing validated popup lease and original HUD click helper; preserve RAII restoration.
- [ ] Wire UIKit timer and popup recognizer; verify real production UIKit with existing local fixtures.
- [ ] Run focused mutation checks, iPhoneOS compile/link, record evidence and make a scoped local commit.

No generated game code, resources, dependency versions or unrelated in-progress changes belong in this commit. Physical Moon Well autocast remains unverified until observed on the device.
