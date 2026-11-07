# Launcher artwork

Original bitmap assets generated with the built-in imagegen tool, 2026-10-31.
No game assets were copied. Native UIKit supplies all labels, controls and SF Symbols;
text is not baked into the paintings.

- `frozen-citadel.png`: wide hand-painted high-fantasy frozen citadel at right,
  quiet midnight-blue space at left, restrained antique gold, no text or logo.
- `app-icon-master.png`: silver frost-forged shield with luminous cyan ice crystal,
  antique gold edge and navy stone; original emblem, no letters or existing logo.
- `AppIcon*.png`: deterministic `sips -z` resizes of the icon master for iPhone
  60pt @2x/@3x and iPad 76pt/83.5pt @2x. System applies the corner mask.

Generation records: imagegen outputs `exec-8ca7e2af-6c2e-4ca1-a4da-4735432898c9`
and `exec-4ee52efd-1243-4c09-a8cc-d24cc8aaaa54` in this task's local generated-images
folder. Neither painting contains proprietary game data.
