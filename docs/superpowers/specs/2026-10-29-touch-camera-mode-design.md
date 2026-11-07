# Camera gesture mode guard

Scope: preserve single-finger camera movement with no selection only in the
pinned TFT normal selection mode. Existing HUD bounds, explicit command mode and
box-selection exclusions remain. Double-finger camera and pinch are unchanged.

Read CGameUI global 6FAB4F80, its active mode pointer +1B4 and stored normal
selection-mode pointer +214. Require nonzero identical pointers, then reread all
three identities. Fail closed on missing/wrapped/changing state. This is a
bounded defensive snapshot, not synchronization with guest execution. Do not
call guest functions or dereference the mode object. Fixed-input constructor and
mode switch evidence establish offsets; this does not classify world targets.

Alternatives: leaving selection count as the sole condition steals placement
input when no units are selected; guessing cursor categories risks commands on
friendly/HUD targets. The narrowly scoped read-only mode check avoids both.

Authorized under the existing touch design and direct-execution instruction.
Validate negative snapshots, normal mode, source integration, optimized host
execution, standard mutation kills and full iPhoneOS build/link/sign. Physical
gesture behavior remains unverified in this offline phase.
