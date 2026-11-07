# Touch worker task deselection

Native touch commands from a selection containing only locally owned workers
clear that selection after original command validation and raw world-event
dispatch return. Physical mouse input, heroes/mixed groups, Shift queues,
unsent commands and changed selections retain their original behavior.

The existing picker still routes contextual taps through the original right
handler. The new wrappers observe the original order packet serializers
`6F2C9890` (point, opcode 11), `6F2C9950` (object, 12), and `6F2C9AD0`
(complex target, 14). Original bodies execute in full. A target packet must
match the current picked object reference. Smart/harvest on resources or
destructibles and smart/repair on owned structures are candidates; original
ability qualification remains authoritative. Destructible smart orders cannot
independently distinguish every map-specific harvestable from attackable object.

Building placement additionally requires the original CBuildMode vtable
`6F941748` and a packet matching controller `+170`'s pending build order.
No packet means no deselection. Snapshot every selected worker pointer and
object-reference generation, then compare again after dispatch. Nested frames
are thread-local; exceptions unwind scopes without clearing a later selection.
Call the original `ClearSelection` (`6F3BBAA0`), preserving the full Ctx. Do not
inject ESC: it can cancel the new foundation.

Sources: pinned TFT 1.26a original instructions, local-only recon under
`build/debug-recon`. `harvest` at `6F92BB08` is registered with order `D0032`
by `6F229B4A–6F229B56`; smart is `D0003`, repair `D0038`.

Reproduce:

```sh
python3 -I tests/test_ios_touch_context.py
python3 -I tests/test_ios_worker_hooks.py
python3 -I tests/ios/worker_task_mutation_gate.py
python3 -I scripts/ios/prepare_worker_hooks.py game/generated/ios-126a-atomic
# Full validator command: build/player-name-validator-command.txt
python3 -I scripts/ios/record_lift_provenance.py game/ios-input-126a \
  --generated game/generated/ios-126a-atomic --mode adopted-cache
python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 \
  cmake --build build/ios-game --parallel 1
```

Host tests compile the production wrappers at O2/LTO with ASan/UBSan and a
controlled guest ABI. They do not replace actual optimized runtime or device
acceptance. Device evidence and exact current status are recorded at the start
of STATUS.md. This feature's test matches are not normal full-match acceptance.
