# Contextual touch targeting — fixed-input investigation

2026-10-29; OBSERVED static evidence only. No physical device access, guest
writes, binary patching, re-analysis or regenerated game code.

Input `game/ios-input-126a/game.dll` SHA256:
`6d21bd9a0f9fbc8446f455c9e89ac994fed68174426fe608fcb9baefd4dec53c`.
Existing Ghidra 12.2 read-only database; REA recognized this identity but its
native decompiler provider was unavailable. Reused the project database rather
than changing the REA server or fixed toolchain.

| Observation | Evidence location (local, ignored) | Meaning / limit |
|---|---|---|
| CGameUI constructor 6F2FE9F0 sets global 6FAB4F80; stores a heap CSelectMode pointer from 6F37A200 at +214 | build/touch-target-static-third.log, fifth.log | Ordinary selection-mode object identity; not target classification |
| 6F2FB7E0 changes active mode at +1B4; 6F2F4200 compares it with an argument | fifth.log | Mode exclusion can be based on the game state rather than overlay appearance |
| CSelectMode RTTI/vtable 6F9409A8, dispatcher 6F383360 | build/selectmode-rtti.json, sixth.log | Dispatcher handles input and world-target notifications; neighboring raw vtable candidates are NOT all valid virtual entries |
| 6F37A3B0 clears a reference at select-mode +14, invoking reference-counted cleanup | eighth.log | A retained object exists; its lifetime and meaning must be established before reading it as a target |
| 6F37AEC0 / 6F37B2E0 call relationship predicates before 6F395EB0 | seventh.log | Hover feedback depends on more than selection count; no proof that feedback alone identifies harvestable resources |
| 6F395EB0 updates world-view +1AC and handles multiple feedback categories | eighth.log | Cursor category is not a documented gather/attack API |
| 6F38C680 forwards through another frame's virtual method; 6F62A9A0 registers observers | fourth.log, second.log | Rejected as direct target hit-test functions |

`UNRESOLVED`: exact world-coordinate hit-test, object type/resource eligibility,
relation to current local selection, HUD/modal exclusion and event ordering.
Do not turn every selected-unit tap into a right click. That would also affect
friendly selection, spell placement and menu input. No contextual auto-command
production behavior was added by this investigation.

## Reproduction

From the repository root (logs contain proprietary-derived output; keep local):

```sh
JAVA_HOME="$PWD/tools/jdk25/jdk-25.0.5+8/Contents/Home" \
GHIDRA_HEADLESS_MAXMEM=4G \
JAVA_TOOL_OPTIONS='-XX:ActiveProcessorCount=2 -XX:ParallelGCThreads=2 -XX:ConcGCThreads=1' \
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 180 --threads 96 \
 tools/ghidra_12.2_PUBLIC/support/analyzeHeadless \
 game/ghidra-ios-native-evidence/project game -process game.dll -noanalysis \
 -readOnly -max-cpu 2 -scriptPath scripts/ios \
 -postScript touch_target_evidence.java 6f37a200 6f2f4200 6f39b940 6f629a90 \
 > build/touch-target-inspector-check.log 2>&1
```

Inspector emits input SHA256, at most 128 incoming references (explicitly marks
truncation), 24 existing instructions, and a 20-second bounded decompilation
per distinct containing function. Missing analyzed function/instruction is
explicit, not an empty success. It never creates instructions/functions.
Verified command exit 0, 5.23 seconds, peak 37 JVM threads. JVM ceiling 96 is
specific to this bounded existing analysis service, not a native-game ceiling.
Next: inspect original instruction argument setup around target-reference
wrappers (Ghidra has ambiguous recovered signatures), then corroborate mode and
target samples during a bounded Mac game run before enabling automatic commands.

## Original-instruction corroboration and narrowed camera guard

Read-only ninth pass: build/touch-target-static-ninth.log, 4.66s, peak29 JVM
threads, maxcpu1/2GiB. Independent LLVM byte disassembly, starting at actual
function entries, is in build/touch-target-independent-verified/identity.json.
Earlier independent ranges starting mid-instruction are superseded.

Observed: 6F34D760 and 6F3797C0 read a source reference from ECX and write through
one stack output argument; they wrap 6F012CF0/6F038450. Type validation uses
6F010420/6F02A560, virtual +1C and 6F471910. These are reference/type conversion
paths, not proved coordinate hit-tests. Class tags 2b773364/2b773375 are observed;
class identity is corroborated by the named-native registration chains below. 6F30EEE0 depends on an implicit calling
convention; its decompiler signature alone does not establish enemy relation.
6F41B420 allocates lazily and is unsafe to call from UIKit as a read-only query.

Independent constructor instructions at 6F2FFD12 call 6F37A200; 6F2FFD52 stores
its resulting object pointer in CGameUI+214. Switch 6F2FB7E0 reads active +1B4.
The camera guard now requires these two nonzero pointers to match, with bounded
address arithmetic and identity rereads. It does not dereference mode objects,
call guest code, classify resources or issue auto-commands. Snapshot rereads do
not constitute guest-thread synchronization. Real in-game gesture validation is
still pending; host tests prove only the stated snapshot/handler contract.

## Named-native registration corroboration (2026-10-29, Mac static only)

The same fixed input hash above was used. PE-mapped, NUL-terminated native-name
strings and their incoming registration references identify these functions;
independent LLVM instruction decoding confirms the string/function argument
pairs to registration helper 6F455110. No native was called from UIKit.

| Native | Name string VA | Registration MOV EDX | Function VA |
|---|---|---|---|
| GetUnitTypeId | 6F9488D8 | 6F3D5F2E | 6F3C5910 |
| GetDestructableTypeId | 6F948CE0 | 6F3D5C72 | 6F3C47B0 |
| IsUnitAlly | 6F948024 | 6F3D66AE | 6F3C7A70 |
| IsUnitEnemy | 6F948018 | 6F3D66C2 | 6F3C7AD0 |
| IsUnitType | 6F947F7C | 6F3D6762 | 6F3C7E90 |
| GetOwningPlayer | 6F947E5C | 6F3D683E | 6F3C8190 |
| GetUnitAbilityLevel | 6F948360 | 6F3D63F2 | 6F3C7290 |
| GetResourceAmount | 6F948114 | 6F3D65D2 | 6F3C78B0 |

GetUnitTypeId resolves a handle through 6F3BDCB0 then reads object+30;
GetDestructableTypeId uses 6F3BE010 then object+30. Their conversion chains
through 6F038450/6F012CF0 corroborate observed tags 2b773375 as unit and
2b773364 as destructable. This establishes type conversion, not an event's
current world target or a safe cross-thread object lifetime.

IsUnitAlly resolves both handles, obtains the unit owner via virtual+EC,
then calls 6F41B420 and the relationship mask accessor 6F473170. IsUnitEnemy
calls IsUnitAlly and returns its Boolean inverse. Invalid handles therefore
also invert the ally result; handle validity must be checked separately.
Different owner IDs alone cannot implement this relation. The lazy accessor
remains unsuitable as a supposedly read-only UIKit query.

GetResourceAmount first validates the live agent, checks unit+5C bit17 via
6F277300, then tail-calls 6F26DDD0. That function calls 6F082470, passes the
result to 6F0787D0 with arguments 1/0/1/1, and reads the resulting object's
+6C only if nonzero. Resource quantity is not established as a direct unit
field. A positive quantity alone would not prove a selected unit can harvest
that target. IsUnitType dispatches 27 cases through the data table at
6F3C7FB4; worker semantics have not yet been mapped. Bytes from that table
shown as instructions by linear disassembly are data, not new control flow.

Local evidence (ignored, proprietary-derived):
- build/touch-target-native-verification.json (8/8 original PE name/argument/call pairs checked)
- build/touch-target-native-strings.json
- build/touch-target-native-registration.log and .asm
- build/touch-target-native-implementations.log
- build/touch-target-native-fields.log
- build/touch-target-independent-verified/native-identity.json and native-*.asm
- build/touch-target-resource-dispatch.log (read-only, 4.04s, peak29 JVM threads)

Additional independent ranges: 6F26DDD0..6F26DDF2 and 6F277300..6F277310,
with the exclusive stop address passed to xcrun llvm-objdump --disassemble.
Reproduce the final Ghidra pass using the command above with maxcpu1/2GiB,
120s watchdog and addresses 6f26ddd0 6f37aec0 6f37b2e0. The dispatcher
reinspection still has ambiguous recovered parameters; it does not settle
retained reference+14 freshness or event ordering. Next useful experiment is
bounded Mac sampling at the actual generated dispatcher on the guest thread,
binding the runtime's actual memory base rather than assuming its mmap hint.
Automatic gather/attack remains unimplemented pending that evidence.

## Actual generated dispatcher samples (2026-10-29, Mac only)

OBSERVED: source-bound current Mac full binary, real Booty Bay Human game,
FAULTABLE_MEMORY=OFF, 242 generated TUs O2/no LTO. The read-only LLDB sampler
stopped after 12 samples on the same guest thread. All samples have matching
mode/active/normal pointers. In six consecutive pairs, event+34 is first 1
with mode+14 empty, then 0 with mode+14 equal to the previous/current event+30.
Object+30 values include 6e676f6c (`ngol`, Gold Mine) and 68706561 (`hpea`, Peasant).
The next entering object is different after clearing. This corroborates the
retained hover-reference update, not a persistent coordinate hit-test or
cross-thread lifetime guarantee. Do not issue commands from this observation.
Worker eligibility, alliance and HUD/modal ordering still need implementation.

Committed tool: scripts/ios/touch_target_sample.py. In LLDB attached to the
owned normally launched game, with REFROZEN_SAMPLE_LOG set to a local file:

```text
command script import /absolute/project/scripts/ios/touch_target_sample.py
script touch_target_sample.install(lldb.debugger)
continue
thread backtrace all
process detach
```

Use synchronous continue so the callback owns its sample/stop boundary; keep
an external timeout. The parent of the debugger and game must stay alive and
must not poll/waitpid the game while debugserver temporarily owns it. Put that
parent under run_bounded.py (this diagnostic used 80s/96 combined threads),
not a watchdog whose immediate root is the attached game. Detach on failure;
do not terminate unrelated processes. Early root-attached wait/cleanup logs
are not normal-game exit evidence. POSIX parent ownership observed in ps:
attached target PPID changed to debugserver, restored after detach. The exact
premature wait status mechanism remains a hypothesis, not a runtime finding.

FindSymbols may return an undefined import before the actual runtime definition;
filter invalid/unloaded addresses. The original failure read ffffffffffffffff.
The corrected tool reads the loaded variable, not a hardcoded mmap base.
Every read is bounded; it never writes memory, evaluates expressions or calls
guest functions. It stops on error, 12 samples or 32 hits. Focused synthetic
regression and three standard mutation tests passed; these prove only the
sampling contract, not gameplay behavior or SEH.

Local receipts: game/attempts/host-touch-attached-v5-20261029/{identity.json,
samples.jsonl,debug.log,run.log}; build/touch-target-attach-v5.log (33.54s,
peak82 combined threads, debugger exit0, deliberate post-detach game SIGTERM).
Identity binds actual sampler hash. Earlier v2/v3/v4 receipts are diagnostic
history; v5 is the committed-tool run. Normal no-debug 500→560 mining evidence
belongs to host-current-linked-20261029, not the debugger samples.

## Worker category and select-event discriminator

VERIFIED static mapping from original common.j, PE table bytes, independent
LLVM decoding and matching generated code: War3Patch.mpq's Scripts/common.j
SHA2569cb04da1c75dd30025d96fec12b4302c2f6a1f1a8c864b66d6cf52c65ecde924
defines UNIT_TYPE_PEON as ConvertUnitType(16). Native IsUnitType's jump table
6F3C7FB4 entry16 points to 6F3C7FA5. Its call to 6F3B2EB0 maps ECX enum16
to mask0x10 using nine flag/enum pairs at 6F942888, then ANDs unit+248.
This establishes a worker-category flag without guessing unit rawcodes.
It does not establish current harvest abilities, alliances, resource depletion,
coordinate hit-testing, or safe cross-thread lifetime. No auto-command added.

Select-mode virtual dispatch6F383360 reads event+8 and maps 1a0066 to
6F37AEC0, 1a0067 to6F37B2E0. The existing sampler observed callback behavior
but did not sample this discriminator. These are engine events; their mapping
to SDL motion/queued tap order remains unresolved.

Local independent evidence: build/touch-target-worker-case.json (27 original
jump targets, nine flag/enum pairs, input identities), worker-case.asm,
worker-mask-helper.asm, select-event-dispatch.asm; generated
 gen_game_086.cpp around L_6F3C7FA5 calls the same helper and reads +248.
Read-only Ghidra logs touch-target-hit-producer-final.log and
 touch-target-worker-mask.log (5.08s/4.13s, peak29 JVMthreads each).
JDK is the existing tools/jdk25/jdk-25.0.5+8/Contents/Home; earlier wrong-path
launch errors are host configuration diagnostics, not failed analysis results.

## World-update hit production and current event discriminator (2026-10-29)

OBSERVED actual Mac guest stack, host-touch-attached-v5 debug.log: select enter
6F37AEC0 <- 6F383360 <- observer dispatch6F62A5D0 <- 6F62A7B0 <- 6F629A90
<- world update6F39B990 <- 6F39C010, through the engine loop. This does not
establish freshness immediately after user32 Send/DispatchMessage. SDL motion
posts WM_MOUSEMOVE; DispatchMessage calls Send. No post-world-frame hook exists
in current GameConfig. UIKit retained-reference reads cannot serve as the
synchronous coordinate query required by contextual commands.

VERIFIED original PE independent Xcode llvm-objdump plus matching generated
code: 6F39C010 takes ECX=world frame and one stack event argument (ret4), reads
float32 event+24/+28 and passes those unchanged as two stack floats to
6F39B990 with ECX restored. The temporary transformed coordinates used by
6F6054F0 are not those two original call arguments. The update can be gated by
world-frame+1C4 / +390. World-frame+240/+244 are an unclassified auxiliary field/retained target, distinct
from select-mode+14. 6F39B990 changes reference counts and emits enter/leave
notifications, so it is not a read-only query and cannot run on UIKit.

6F397900 is a coordinate-picker candidate: ECX=world frame, five stack args
(two float32 coordinates, query structure, mode flag, final flag), ret14.
It checks runtime/world bounds, invokes 6F6072E0 to form two vector outputs,
then 6F3965C0 with those vectors and the last three args. Query layout, output
ownership, coordinate normalization and safe guest-thread invocation still
need proof. No direct call or guessed pixel-to-float conversion added.

Local logs: build/touch-target-world-update.log (4.15s/peak29 threads),
build/touch-target-coordinate-picker.log (4.16s/peak29); independent original
bytes/instructions build/touch-target-{world-event,coordinate-picker}.asm.
Read-only Ghidra used fixed JDK25, -noanalysis -readOnly -max-cpu1, 2GiB heap,
external120s/96thread ceiling; generated sources and manifests unchanged.

Extended the bounded sampler with event+8. Red event-discriminator failed,
green9 checks PASS; standard IOS-TS1..4 KILLED4/4. Actual full-game Mac run
host-touch-event-kind-20261029 produced12 samples, all type1a0066, one guest
thread, zero read errors, matching gold-mine/peasant enter/leave pairs. This
confirms the observed event type, not input freshness or automatic commands.
Receipt binds sampler SHA; debugger exit0, deliberate post-detach gameSIGTERM
(-15); 34.20s/peak83 combined threads under80s/96 ceiling. All children ended.
No device accessed; no normal exit/full-match/SEH acceptance claimed.

## Bounded world-entry sampling and stale-reference proof (2026-10-29)

Added optional `install(lldb.debugger, "world")` to the same read-only tool.
Exact generated entry6F39C010 uses ECX as frame and stack+4 as its argument.
JSON keeps coordinate float32 bits, raw argument+08, raw frame+240 and target
reference+244; nonzero reference includes vtable and +30 identity. The default
select-entry behavior remains. Unknown phases reject before breakpoint setup;
12 samples /32hits and stop-on-error remain. No guest calls or writes.

Red world-event-abi and world-target-identity failures are saved. Final green13
checks PASS; standard IOS-TS1..7 KILLED7/7, including wrong world entry, swapped
coordinates and wrong target identity offset. build/touch-world-event-{green,
mutation}.log / mutation.tsv; build/touch-world-{event,target,field}-red.log.

OBSERVED actual pinned full Mac runtime: final receipt
 game/attempts/host-touch-world-identity-20261029/{identity.json,samples.jsonl,
 debug.log,run.log}, exact sampler hash verified. Twelve records, one guest
thread, no read errors;32.67s/peak80 combined threads, debugger exit0, deliberate
post-detach SIGTERM(-15), all processes ended. Row1 coords(.5,.5), target0;
row2 coords(.47,.415), target0; row3 same coords, reference0e070634 with vtable
6F931934 and +30=6e676f6c (ngol gold mine). This directly demonstrates the
reference can still be empty at entry with coordinates already at a real
pickable object, becoming valid only after the intervening world update.
It does not prove safe lookup at UIKit or automatic command behavior.

CORRECTION: frame+240 was previously described as a type; sampled value
107f73b8 is pointer-shaped, not a demonstrated enum. It is now recorded as
field_240, its semantic identity UNRESOLVED. World argument+08 is also raw:
ffffffff and400500ca occur here; do not apply select-event1a0066 semantics to
this argument. Earlier world-event/world-mine receipts used the provisional
field names; final receipt and current tool use neutral names. Initial8s
sampling only saw unchanged(.5,.5);16.5s attachment captured scripted motion.

Static picker follow-up build/touch-target-picker-query.log (6.06s/peak29):
6F6072E0 normalizes input against frame+130/+138 horizontal and+12C/+134
vertical bounds before ray formation. 6F3965C0 has mutable global scratch/list
and lazy initialization; its complex decompiler output has unsettled type
propagation, so its inferred C types/void return are not a safe ABI contract.
A direct "read-only" picker call is therefore not justified yet. The world
update remains the demonstrated owner of target reference transitions.


## Read-only owner and initialized alliance chain (2026-10-29)

VERIFIED against fixed input SHA256 6d21bd9a0f9fbc8446f455c9e89ac994fed68174426fe608fcb9baefd4dec53c:
actual observed unit vtable6F931934 slot+EC points to6F28B1D0, which returns
unit+58. Restrict the diagnostic to this vtable AND accessor; no general type
or ownership layout claim is made for other objects.

IMPORTANT indirection: original6F41B420 returns **[player+38]**, not player+38.
IsUnitAlly6F3C7A70 adds38 to that returned pointee. 6F473170 then reads
container+8/+C, resolves through6F03FA30, and reads resolved-object+78.
Thus diagnostic index/generation are pointee+40/+44. The original accessor
may allocate when player+38 is zero; our tool never calls it and returns unknown.
A zero alliance mask is valid, different from unknown. Native IsUnitEnemy
inverts IsUnitAlly; invalid input must not be called enemy by inversion alone.

Original6F03FA30 selects table+0C/+1C for nonnegative indices or+2C/+3C
for indices with sign bit set. It clears the sign bit, bounds-checks slot,
uses stride8, requires first word FFFFFFFE, and validates returned object+18
against generation. Independent original instructions explicitly clear the
sign bit before address arithmetic; the decompiler's apparent omission cannot
be used as the contract. Our read-only diagnostic rejects null/wrapping ranges.
It requires stopped guest threads; this is NOT concurrent lifetime protection.
Local ignored evidence: build/touch-target-{unit-owner-slot.json,unit-owner.asm,
owner-resolution.log,reference-resolver.asm,relation-mask.asm,player-relation.asm,
is-unit-ally.asm}. No proprietary instruction bytes are committed.

Implemented optional sampler phase `install(lldb.debugger, "relations")`.
29 synthetic checks PASS; standard IOS-TS1..7 + IOS-TR1..6 KILLED13/13.
Red/green and mutation receipts: build/touch-{reference,relation}* logs,
build/touch-reference-mutation.tsv. The first TR4 attempt was KILLED-OTHER
from missing synthetic poison addresses; added independently wrong embedded
fields to exercise the intended named failure, then reran all13 successfully.

OBSERVED full Mac BootyBay: game/attempts/host-touch-relations-20261029/
{identity.json,samples.jsonl,debug.log,run.log}; receipt sampler hash verified.
12 records, one guest thread, no read errors, local initialized mask8001.
The actual ngol gold mine has owner15 and the original alliance bit is true.
This proves resources cannot be classified solely as nonallied units. No
automatic attack/harvest dispatch is added; freshness/eligible gathering and
guest-thread ordering remain required. 30.72s/peak84 combined threads under
80s/96 watchdog, LLDBexit0 and deliberate gameSIGTERM(-15), all children ended.
This is diagnostic evidence, not normal exit/full match/iOS acceptance.


## Original picker entry/return sampling (2026-10-29, Mac only)

Implemented `scripts/ios/touch_picker_sample.py`, imported after the shared
`touch_target_sample.py` inside LLDB. It observes actual original calls to
6F397900; it never invokes a guest function, modifies guest memory, or evaluates
an expression. Ctx address is captured from native x0 at entry; native caller
unwind PC supplies a thread-scoped return breakpoint. Guest query data is read
while all target threads are stopped, before caller cleanup. One pending call
only; nesting/read/log failures stop immediately. Limits12samples/32entries.
This is a diagnostic lifetime window, not a production synchronization scheme.

Original byte disassembly from function starts is local in
`build/touch-picker-{caller-independent,independent}.asm`; read-only Ghidra
`build/touch-target-dispatch-order.log` exits0/4.56s/peak29threads. At original
6F39BC8F, call setup supplies ECX=worldframe and five stack arguments: x/y float
bits, query pointer, mode, final flag. Query+04 flags; +0C object pointer is only
interpreted for observed result1; +10/+14/+18 retain raw coordinate words.
Query+08 is deliberately **field_08**, not a proved handle/index: actual value
107f73b8 is pointer-shaped, matching the earlier world field240 ambiguity.
Other results are logged numerically, never assumed valid object pointers.

First actual run `game/attempts/host-touch-picker-20261029/` recorded4returns,
then stopped with `return without matching picker entry`. LLDB one-shot did
not reliably consume a return breakpoint on callback auto-continue. Added a
failing lifecycle regression and explicit callback breakpoint disable; retained
the failed run. Earlier output called query+08 reference_index; that name is
superseded by field_08 and must not be used as an ABI conclusion.

Final actual run `game/attempts/host-touch-picker-fixed-20261029/` binds both
sampler SHA256s to current files. 12returns, one guest thread, zero errors;
30.71s/peak78 combined debugger+game threads under80s/96 watchdog. Debuggerexit0,
game intentionally SIGTERM(-15), no residual owned process. Same coordinates
(.47,.415) produce flags212/mode1/final1/result1, flags0/mode1/final0/result2,
and flags35/mode1/final0/result1. The result1 object is vtable6F931934/rawcode
ngol. Thus querying with arbitrary flags is not equivalent to the actual world
update. Returns alone are not resource/attack eligibility proof.

Commands: `python3 -I tests/test_ios_touch_picker_sampler.py` (10checks),
`python3 -I tests/mutate.py --only IOS-PK1,IOS-PK2,IOS-PK3,IOS-PK4,IOS-PK5,IOS-PK6 --timeout 20 --tsv build/touch-picker-mutation.tsv`
(all6 KILLED). Initial PK1/PK3 were KILLED-OTHER on missing synthetic poison
addresses; completed fixture data and reran, preserving the named assertions.
Mac run: `python3 -I scripts/ios/run_bounded.py --seconds 80 --threads 96 python3 -I build/run_touch_picker_fixed.py`;
run-specific local launcher contains exact environment, inputs and LLDB commands.
No production App/runtime change or iPad operation. Next: prove actual world
query flags/eligible order classification and integrate on guest thread without
reentrancy or stale target use. Contextual auto-command remains unimplemented.


## Context-order path narrowing and sampler reinstall (2026-10-29)

Read-only Ghidra passes completed without analysis/database writes:
`build/touch-target-context-order.log` (3.59s/29 peak threads) and
`build/touch-target-order-eligibility.log` (3.85s/29 peak threads), each
exit0 under120s/48-thread watchdog with one Java CPU and4GiB heap ceiling.
Inputs and exact function requests are recorded in those local logs.

The decompiler candidate6F37AC00 checks selection-related state before
6F420C10; a zero result can reach6F339DD0, while a nonzero result takes a
feedback path. 6F420C10 iterates a linked collection, invokes6F279560,
short-circuits on zero and otherwise retains a minimum initialized toDD.
6F339DD0 repacks flags and delegates to6F2CBC10. These are *candidate*
semantics from decompilation, not independently validated production ABIs.
In particular, Ghidra argument counts differ between caller/callee displays;
never use those inferred prototypes to invoke guest code. Next useful trace
is6F279560/6F2CBC10 with original call setup and a normal right-click capture.
6F37A4F0 reaches6F3793F0, whose decompiled body constructs camera-like state;
it is not evidence for a generic harvest/attack dispatch. Event+28 values
must still be traced to their producer before assigning mouse-button names.

A newly reproduced diagnostic lifecycle defect: reinstall discarded handles
of previously armed LLDB breakpoints. Old callbacks could then execute against
new pending state. `install` now disables prior breakpoints before resetting.
The new regression failed before the fix and passes after it. Eleven checks
PASS; PK1–7 all standard KILLED with expected failure labels:
`build/touch-picker-reinstall-{red,green,mutation}.log` and mutation.tsv.
No App/runtime behavior changed. The previous real sampling receipt still
refers to the earlier sampler hash; it is not claimed as a real run of this
new reinstall change. Seven offline touch suites pass in
`build/offline-touch-final-regression.{json,log}`. No physical device calls.


## Normal right-click dispatcher: actual path (2026-10-29, Mac)

Important correction to the preceding candidate investigation: an ordinary
scripted SDL right click over the mine reaches **1A0064 → 6F381F30 →
6F381060**, with event+28=4. The previously investigated1A0065/6F37C150
path was not reached by these inputs. This observation does not assign all
button/release meanings for every other event class.

First direct6F37C150 diagnostic produced zero hits and its50s debugger deadline
expired; watchdog terminated the owned session, exit1/65.42s/81threads.
`game/attempts/host-touch-order-entry-20261029/` retains failure, input, logs,
and screenshots. `economy.bmp` shows the selected peasant at the gold mine;
repeated commands can interrupt gathering and this screenshot is not gold-income
acceptance. PID20792 was verified absent. No unchanged retry was performed.

Broader read-only dispatcher observation then captured12events/oneguestthread,
zeroerrors,28.68s/84threads under80s/96 watchdog:
`game/attempts/host-touch-dispatch-entry-20261029/`. The local throwaway sampler
read raw offsets from unrelated event classes too; those fields have no semantic
meaning and must not be used as object evidence. This led to the committed
`dispatch` phase in `scripts/ios/touch_target_sample.py`: observes6F383360,
reads coordinate/button/object fields **only** for1A0064/1A0065, otherwise
records only the common discriminator/mode. This tool remains read-only,
all threads stopped, with12sample/32entry limits; no guest calls or UI commands.

Actual final source-hash-bound run:
`game/attempts/host-touch-dispatch-typed-20261029/`,
`build/touch-dispatch-typed-real-bounded.log`:
12samples,1thread,0errors,28.86s/79threads; debuggerexit0, deliberate
SIGTERMgame-15. Four normal clicks record1A0064/button4, event+30=e070634,
vtable6F931934, rawcode6e676f6c(ngol). Coordinates+1C/+20 are world floats
(bitsC5F86C8F/45176AC2), **not** the normalized screen floats of the world
picker input. No stale-hover substitution, UIKit pointer retention, or production
automatic command is justified by this stopped-thread evidence. Receipt
started_utc is the metadata/attach timestamp, approximately15s after launch.
Exact ignored launcher/input/debug commands are retained in build/run_touch_dispatch_typed.py
and game/attempts/ios-mac-order-entry.input. Both source hashes match current
sampler files; game binary/runtime identities are retained from current Mac build.

Independent original instruction dumps:
`build/touch-order-{entry,eligibility,dispatch,wrapper}-independent.asm`.
6F381060 loads target from event+30, passes it and the event to6F37C660,
or falls back to6F37AC00 with event+1C/+20 floats when target is null.
Read-only Ghidra logs rightclick-actual4.50s/29threads and
object-order-actual3.60s/29threads exit0. The object branch performs selection
and target qualification via6F420DC0 or6F4212D0, feedback and flags before
6F339D50/6F339F00. This is the next actual path to trace, replacing speculation
about6F37C150. Wrapper6F339DD0 supplies register ECX/EDX and stack arguments
to6F2CBC10; decompiler void prototype is wrong. Original instructions and
current generated code agree; no lift regression found here.

Regression32checks PASS; TD1–3 plus existingTS1–7/TR1–6 standard mutations
16/16 KILLED, build/touch-dispatch-{sampler-red,sampler-green,all-mutation}.log
and all-mutation.tsv. Initial full mutation run reportedTS7 INVALID because
its old pattern appeared twice after adding dispatch parsing; scoped its
world-specific replacement and reran all16 to expected named failures.
Picker11check regression PASS. Production App/runtime unchanged, no physical
device operations; contextual automatic commands and optimized SEH remain open.


## 2026-10-29 Object qualification ABI and callback ownership

VERIFIED original PE disassembly: `build/touch-rightclick-button-independent.asm`
starts at the function entry6F381F30. Event+28==4 calls6F381060; value1
continues to object selection. This is the same typed event, with different
button semantics; changing every selected tap would also change friendly selection.

VERIFIED original call setup at6F37C7D5..6F37C7E5:
ECX=ESI (the selection container), stack+4=command global6F92EDD8,
stack+8=local player slot, stack+0C=0, stack+10=target object.
The alternative6F4212D0 receives the same register/stack layout, but its last
argument points to the constructed target representation. Both have four
stack arguments, not merely the apparent recovered prototype. Independent
entry6F420DC0..6F420E80 includes ret10 and confirms the selection collection
at ECX+1F4, node+8 unit, node+4 next, initial resultDD, early return0 and
otherwise minimum status. The loop calls6F279630; the alternate decompilation
calls6F2798D0. These are capability checks per selected unit, not an enemy test.

Local evidence: `build/touch-object-qualification-caller.asm` (ignore its first
two bytes: chosen range begins inside the preceding instruction; call setup
from6F37C7A2 onward is independently decoded),
`build/touch-object-qualification-loop.asm`, and read-only
`build/touch-target-object-qualification.log` (exit0,7.27s,37JVMthreads).
Initial Homebrew objdump path was absent; final commands used Xcode
`xcrun llvm-objdump -d --start-address=... --stop-address=...` against the
same isolated PE. No input, analysis database or generated file was modified.

UNRESOLVED production boundary: preserve native-tap provenance through queued
Win32 delivery, exclude box drags/HUD/targeting modes, and consume the actual
current event target on its owning guest thread. Mutable picker calls on
UIKit and stale hover references remain rejected. No automatic order added.

VERIFIED diagnostic lifecycle: target sampler now retains installed breakpoint
handles and disables old callbacks before resetting counters. Synthetic red
failed target-reinstall-retires-breakpoints; green33checks and standard
TD1–4/TS1–7/TR1–6 17/17KILLED; picker11checks regressionPASS.
`build/touch-target-reinstall-{red,green,all-mutation,picker}.log` and
`build/touch-target-reinstall-all-mutation.tsv`. Existing Mac sample receipts
bind the pre-change sampler; this lifecycle fix does not relabel those as a new run.


## Native tap to guest queue boundary (3217e83)

OBSERVED in pinned patched runtime: SDL button handling invokes Post; Post
constructs Msg with hwnd/msg/wparam/lparam/time/ptx/pty only. TakeMessage copies
that value; PutMsg writes exactly the existing 28 guest bytes; DispatchMessageA
reads guest MSG then invokes Send/CallGuest. Thus clicks0/1 is currently lost
at Post, despite being retained through native SDL emission. Do not infer that
3217e83 makes completed-tap provenance available to guest handlers.

A correct carrier must cover queue filtering, PM_NOREMOVE/repeated peeks,
removed messages, guest MSG copies/edits, interleaved physical mouse, nested
SendMessage and reentrant message loops, and per-thread reset/lifetime. A map
keyed only by coordinates or timestamp can confuse identical successive inputs;
a single global last-touch flag can leak across threads/messages. Do not alter
wParam/lParam or append bytes to guest MSG as an undocumented shortcut. The
current-pointer picker remains guest-thread-only and cannot run from UIKit.
Next implementation requires a focused queue/dispatch fixture before wiring
original event eligibility and normal-mode commands.

## Actual normal smart-order object qualification (2026-10-29)

OBSERVED current read-only sampler `touch_picker_sample.install(debugger,
"qualification")` records original6F420DC0 entry and return. Four stack args
and ECX are decoded independently from the original caller, not Ghidra's
incomplete prototype. Qualification phase stops after4 completed calls; the
original picker retains12. No target writes, expression execution or guest calls.
16 synthetic checks PASS; QA1–4 plusPK1–7 standard11/11 KILLED. Red and green
logs `build/touch-qualification-{red,final-green}.log`; mutation results in
`build/touch-qualification-final-mutation.{log,tsv}`. Target sampler33 checks
alsoPASS. No production App/runtime change.

Actual fixed Mac game, Human BootyBay, normal F8 selection and right clicks:

| Target rawcode | Observed vtable | Command | Qualification return |
|---|---|---|---|
| hpea (friendly peasant) | 6F931934 | D0003 | DC (220) |
| htow (own town hall) | 6F931934 | D0003 | DC (220) |
| ngol (gold mine) | 6F931934 | D0003 | 0 |
| LTlt (tree) | 6F92EAF4 | D0003 | 0 |

All four calls on one guest thread, no read errors. Source hashes verified
against actual receipt `game/attempts/host-touch-qualification-targets-20261029/identity.json`;
rows in samples.jsonl. External bound80s/96threads; actual29.15s/80peak,
debuggerexit0, game deliberatelySIGTERM-15 after detach. This is a diagnostic
run, not a normal completed game. Reproduce with retained ignored launcher
`build/run_touch_qualification_targets.py` and input
`game/attempts/ios-mac-qualification-targets.input`. Screenshot selected.bmp
visually reviewed before choosing those normal target coordinates.

Control run `host-touch-qualification-signals-20261029` captured4goldmine
calls, all0 (29.75s/84threads). First attempt
`host-touch-qualification-20261029` stopped on runtimeSIGUSR2 and captured no
qualification records; it is not a pass. Second/control and target run explicitly
pass SIGUSR2 to runtime without stopping; no game signal handler was changed.

VERIFIED independent original caller continuation in
`build/touch-object-qualification-status.asm`: at6F37C80A tests status, zero
branches6F37C86B; nonzero plus global6FAB4258==0 instead calls ground-order
6F37AC00 at6F37C831. A nonzero status must not be simplified into an object
command. The observed DC/0 split supports using original capability checks,
but is not a complete classification of every friendly/enemy, depleted resource,
spell/ability or mixed selection case. Production smart-tap remains unresolved.


## 2026-10-29 Normal-click boundary and distinct event layouts

VERIFIED read-only `click` diagnostic observes original6F381F30 and records
CGameUI active+1B4 / normal+214 separately from receiver ECX. The mask1
selection branch exists in generated code, but this alone does not prove that
normal left input reaches that entry.

OBSERVED `game/attempts/host-touch-left-right-click-20261029/` captured four
button4/class1A0064 records (ngol, LTlt, hpea, htow), all on one guest thread
with active==normal==receiver. No left record was captured. Debugger timed out
at55s, outer watchdog exit1 at65.81s/82threads; owned game cleaned up and
receipt hashes unchanged. This is an incomplete diagnostic, not a gameplay pass.
Input parser independently checked: `click left` creates SDL_BUTTON_LEFT.

VERIFIED independent original PE disassembly `build/touch-event65-target.asm`
shows6F37C18D `mov eax,[edi+38]`, with EDI the event and +28 the button mask.
Thus class1A0065 cannot use class1A0064's +30 target field. The sampler now
selects the target offset by class. A deliberately different valid object at
+30 detects this mistake: `build/touch-event65-red.log` fails the new check,
`build/touch-event65-green.log` passes all39 checks. This corrects diagnostic
interpretation only; no App/runtime or generated game changes.

Standard focused mutation gate `tests/ios/touch_sampler_mutation_gate.py`
passes32/32 KILLED, including CL1–4 plus TD/TR/TS/QA/PK regressions; source
and scratch restoration identities retained in build/touch-click-sampler-mutation/.

Read-only Ghidra inspection completed6.46s/29threads, using existing project,
-noanalysis/-readOnly/max-cpu1/2GiB heap and fixed game.dll SHA256.
`build/touch-left-event-static.log` covers6F3980D0,6F3983E0,6F39C010,6F38EEA0.
6F3983E0 constructs1A0064 or1A0065 according to original selection context,
not simply left vs right. Do not equate event class with mouse button.
Production contextual gather/attack and reliable touch provenance are UNRESOLVED.

OBSERVED broader dispatcher follow-up `host-touch-typed-left-right-20261029`
completed25.33s/81threads, debugger0, controlled gameSIGTERM-15, hashesunchanged.
12 records include class1A0066 near scripted left input; only the last is
class1A0064/button4/ngol. No class1A0065 observed. Sampling ceiling reached
before later alternating targets, so this does not establish all left paths.
It supplies a new candidate selection event, not permission to translate
class1A0066 directly into a right command.


### Hover candidate rejected as proof of left click

OBSERVED `host-touch-left-selection-20261029` completed26.81s/77threads,
debugger0, controlled gameSIGTERM-15, receipt hashesunchanged. Diagnostic
starts sample counter at8 solely to stop after4 records (not12 actual rows).
All4 records are1A0066/ngol, +34 toggles1/0, receiver stays normal but active
mode differs on one row. An earlier launcher syntax error exited before game
start; retained build/touch-left-selection.log, fixed run in *-fixed.log.

Independent original disassembly build/touch-left-selection-original.asm
confirms6F37AF3C tests event+34 and6F37AF49 reads event+30. Read-only
Ghidra build/touch-selection-producer-static.log (4.37s/29threads) shows
6F39B990 constructs class1A0066 when the picked/retained target changes,
sets +34=0 on leaving and +34=1 on entering. Therefore these records are
consistent with hover transitions; they do NOT prove original left-click
selection or provide a safe point to convert a touch into smart command.
This supersedes any interpretation of this run as confirmed left input.

The stopped main thread stack is6F37AEC0←6F383360←6F62A5D0←6F62A7B0
←6F629A90←6F39B990←6F39C010←6F5FDA20←6F5FE570…GameMain. No
DispatchMessage/WndProc frame in this observed target-notification stack.
It rules out a temporary WndProc flag as sufficient for THESE notifications;
the actual raw click stack still needs separate evidence. Do not generalize
this to every button path or use stale hover as a current click target.


## 2026-10-29 Raw button path confirmed separately from hover

New supported `install(debugger,"button")` observes original6F3983E0.
Class400500C8 records button+14 and normalized coordinates+24/+28, as
independently decoded in the original handler. No retained hover reference
is attached. Other classes do not read button/coordinate fields.

VERIFIED actual current sampler in fixed full Mac game:
`game/attempts/host-touch-raw-buttons-verified-20261029/` records12 rows,
exactly alternating masks1,4 six times, one guest thread, no errors and no
hover field.44.99s/80threads, debugger0, controlled gameSIGTERM-15; receipt
binds actual script/binary/game hashes and reports unchanged. Earlier ignored
prototype `host-touch-raw-buttons-20261029` also captured12 (44.82s/79threads),
but its retained world target was not a freshly resolved click result. Use
the supported phase for future evidence. No physical device operations.

Raw click stack:6F3983E0←6F5FAAD0←6F5FFF20←6F62A5D0←6F62A7B0
←6F629A90←6F62C370←6F632460←6F630F60←6F631490…GameMain. This
observed path is also outside DispatchMessage/WndProc, so delivery must
account for the original guest input-event queue; a transient HLE callback
flag is insufficient. Full raw-event ownership/copy/lifetime is unresolved.

43 host checks PASS; new RB1 button offset, RB2 unrelated event read,
RB3 incorrect entry all KILLED, complete focused gate35/35 KILLED.
Evidence build/touch-raw-phase-{red,green-final,mutation-verified}.log. Initial
new-test setup retained a mock symbol changed by the previous install test;
fixed explicit mock-base initialization. First mutation rerun correctly
reported INVALID TS5 because its replacement matched both coordinate reads;
resolved ambiguous diagnostic formatting and reran all35. No INVALID counted
as a kill. App unchanged; no contextual smart command implemented yet.


## Original input ring ownership and candidate sidecar (2026-10-29)

OBSERVED original Win32-to-guest path:6F6C6720 peeks/gets a standard MSG,
translates/dispatches it, then obtains a queued internal record through
6F6C60B0.6F6C6AA0 maps mouse down to kind9, mouse up to kind13 and calls
6F6C6040. Thus the absence of WndProc on the later raw-button stack does
not imply DirectInput is the source of this observed path.

Original ring head6FAD1488/tail6FAD148C index16slots, stride20 from6FAD1490.
6F6C6040 advances tail modulo16; collision advances head, discarding oldest.
6F6C60B0 copies five words then advances head, or returns0 when empty.
6F6C6130 rewrites a selected word in queued records; the observed path stamps
word4 before dequeue. Do not use whole-record byte equality or timestamps as
an input identity. Independent original bytes/instructions are local
build/touch-button-ring-original.asm (xcrun llvm-objdump); Ghidra logs
build/touch-button-{consumer,producer,platform,platform-queue,ring,enqueue,ring-time,wndproc}-static.log.
The first attempt at /opt/homebrew/opt/llvm/bin/llvm-objdump failed because that
path does not exist; xcrun llvm-objdump succeeded. No analyzed database writes.

OBSERVED Mac full game, Human BootyBay:
game/attempts/host-touch-ring-trace-20261029/{identity.json,samples.jsonl,correlation.json,debug.log,run.log}.
Three read-only original-entry breakpoints observe enqueue6F6C6040,
dequeue6F6C60B0 and raw6F3983E0.28rows,11enqueue/dequeue pairs with identical
slot and first4words; all11timestamp words change; six raw presses1/4/1/4/1/4
match their immediately preceding dequeued down record on one guest thread.
Release slot15 wraps to0. No full-ring overflow or physical/touch interleaving
was exercised by this run. Wrapper exit0,30.42s,80peak session threads,
debugger0, controlled gameSIGTERM-15, input/binary/script hashes unchanged.
Local replay: python3 -I scripts/ios/run_bounded.py --seconds 80 --threads 96
python3 -I build/run_touch_ring_trace.py. This is a diagnostic, not normal match acceptance.

CANDIDATE platform/ios/game/TouchQueueProvenance.h is a fixed-size native sidecar,
not yet connected to SDL, Win32 dispatch, generated entries or the App. Explicit
native tokens accompany exact ring slots; no coordinate/time lookup and no guest
memory writes. All insertions overwrite metadata, including unknown/physical and
nonbutton inputs; overflow invalidates discarded head; consume is one-shot;
first4words bind the payload while word4 may be stamped; invalid indices reset;
queue lifetimes/threads must have separate instances and explicit reset.
Missing callbacks, reset or reentrant ownership are not solved by this component.
Actual native-token minting, message copy policy, nested dispatch scope and guest
hook lifetime still require integration tests before deployment.

VERIFIED candidate host test14checks at-O2/-flto with ASan/UBSan,10s/8thread
external watchdog; IOS-TQP1–6 standard mutants6/6KILLED, including timestamp,
consume-once, overflow, physical overwrite, edited payload and reset.
Logs build/touch-queue-provenance-{red,green}.log and touch-queue-mutation.log;
replay tests/test_ios_touch_queue_provenance.py and tests/ios/touch_queue_mutation_gate.py.
This is not evidence that production smart-tap or optimized runtime SEH passes.

VERIFIED iPhoneOS SDK arm64 iOS15 target compiles the same candidate test TU at-O2/-Werror; build/touch-queue-provenance/iphoneos-compile.json records exact command. Compile only, not executed or linked into App.

## Nested synchronous dispatch context candidate (2026-10-29)

TouchDispatchProvenance now provides queue/thread-owned lexical scopes. Every
nested callback, including unknown physical input, supplies an explicit token;
zero masks the outer scope. Return and synchronous C++ unwinding restore the
previous token. Context and scope cannot be copied; scopes cannot be moved.
24 host checks pass at O2/LTO with ASan/UBSan, including identical payloads in
touch/physical/touch ring order; all nine TQP mutants are KILLED. iPhoneOS
arm64 iOS15 O2 compile passes. Not App integration or guest SEH acceptance.
The actual GuestResume type uses C++ throwing and runtime Resume catches it;
these tests do not link/call Resume or exercise a signal-induced unwind.

First mutation run exceeded its 16-thread session limit (20 observed) and was
stopped. Xcode ld_classic keeps the focused test's O2/LTO link bounded; final
serial gate peak9 total threads,11.58s. Its deprecation warning is retained.
Production App linker unchanged. One candidate mutant originally failed to
compile due to an unused private field; corrected to retain the field use,
then rerun to obtain the intended runtime assertion failure (not counted as a
kill from the compiler error). Logs build/touch-dispatch-{red,green-final,
mutation-classic,mutation-final}.log; scratch identity.json confirms source
unchanged and restoration. Host runner and standard gate commands unchanged.

## Native input identity transport (2026-10-29)

0041/0042 now carry an explicit completed UIKit tap through SDL, native Win32
queue metadata, exact exported MSG buffer snapshot and DispatchMessage into a
runtime-owned thread-local callback scope. Ordinary nested callbacks mask it;
return/unwind restores the prior scope. Full-runtime generated scalar fixture
with O2/LTO verifies handler masking and GuestResume continuation lifetime.
This does not connect the generated game's 16-slot ring or authorize commands.
Snapshot equality cannot detect writes restored before lookup. Fresh picker,
selected-unit eligibility, modal exclusions and ring ownership remain required.


## Original qualification bodies and side effects (2026-10-29)

VERIFIED host O2/LTO with ASan/UBSan executes locally extracted original
6F420DC0 plus original 6F3332B0/6F3332D0. Eight controlled selection cases
confirm DD for empty/all-null, minimum nonzero rejection, and first acceptance
returns zero (any accepting selected unit, not all selected units). The actual
helpers increment/decrement CGameUI+288; they are not proven mutex operations.
Tests check final UI counter, guest FS exception-list head, preserved registers,
and callee stack cleanup. They do not exercise fault-driven unwind.

VERIFIED original 6F279630 with controlled ability lookup/virtual callbacks:
11 cases cover ownership comparison, exact callback arguments, DC/DD/zero,
signed fields +40/+3C/+44, and two-ability traversal. DC writes global
6FAB4258=1. A later ability returning zero leaves this write intact; success
therefore does not imply absence of side effects. Existing nonzero global state
also remains intact on acceptance. Calling this function speculatively and
restoring only this global is not established safe: real ability callbacks may
have other effects. No speculative production qualification call was added.

ABI clarification: use raw argument offsets until their semantic roles are
proven. At 6F279630 entry, stack+4/+8/+10 are forwarded to virtual +260 as
callback args 1/2/3 followed by literal 3; stack+0C is compared with virtual
+A0's return. The earlier normal caller observation that stack+8 contains a
local-player-derived value is retained, but calling that slot the per-ability
ownership comparison is incorrect. Neither this fixture nor decompiler proves
the semantic name of the +A0 return. Test values deliberately separate +8 and
+0C (0 and 2) so a swap cannot silently pass.

Commands (local proprietary generated cache required):
```
python3 -I tests/test_ios_touch_qualification_body.py
python3 -I tests/test_ios_touch_qualification_capability.py
```
Logs: build/touch-qualification-body-original-ui.log (34 assertions),
build/touch-qualification-capability.log (84 assertions); bounded test processes
peak 1 thread, under 1 second each. Original game bodies remain ignored under
build/, never in tracked source. These tests stub callees, not full-game
eligibility/SEH acceptance. Production source and signed App unchanged.

Independent Ghidra 12.2 read-only decompile of the four functions confirms the
same branches, argument forwarding, global write, and counter operations:
build/touch-qualification-current.c and
build/touch-qualification-current-decompile.log. First attempt lacked JAVA_HOME
and failed before opening the project; corrected to the existing pinned
tools/jdk25/jdk-25.0.5+8/Contents/Home, no tool upgrade or reanalysis.


## Combined generated path and original smart-order boundary (2026-10-29)

The capability fixture now includes actual generated aggregation and UI counter
helpers in the same TU. A two-selected-unit case (first DC, second zero) proves
acceptance with the earlier global write retained across the complete chain.
95 checks PASS at O2/LTO+ASan/UBSan; bounded child 0.82s, peak1 thread.
Log build/touch-qualification-capability-integrated.log supersedes the earlier
84-check run for this test. First combined compile missed two forward
declarations; fixed declarations, no generated body or production change.
iPhoneOS arm64 iOS15 SDK compilation of this exact fixture at O2 also PASS:
build/touch-qualification-capability/iphoneos-compile.json. Compile only;
not iPhoneOS runtime execution or full App qualification.

Original PE independent instruction decoding confirms 6F381F30 reads event+28:
4 dispatches to 6F381060 before the left-selection reference path; 1 enters
left selection. 6F381060 reads event+30: nonzero sends target plus event to
6F37C660; zero forwards event+1C/+20 floats to 6F37AC00. Local evidence:
build/touch-command-{button,right}-independent.asm;
build/touch-command-single-path.{c,log}. The initial 6F37C620 request was not a
function; exact original CALL destination 6F37C660 was used subsequently.

Read-only decompile build/touch-command-object-path.{c,log} shows the original
object path resets 6FAB4258 before qualification, clears it for DD, and tests
both status and flag before ground fallback. It retains/releases a target
reference through guest SEH cleanup and constructs command modifier flags.
Thus the eventual touch command should reuse the complete original object
path once, rather than reproduce only qualification or reset its side effect
out of context. Target classification and correct entry ownership remain
UNRESOLVED; no automatic command behavior is claimed from this audit.


## Native contextual object routing implementation (2026-10-29)

Production boundary: original raw world handler 6F3983E0, fresh picker return
6F39864B only. Downstream 381F30/37C150 aliases were experimentally ineffective
for native left taps and have been removed, including their manifest entries.
Never call qualification speculatively. The original picker runs exactly once;
its successful result supplies request+0C. Read-only bounded selection checks
identify an owned worker/resource or an owned selection/enemy relation. Normal
selection mode and native callback token are mandatory. Friendly taps, physical
mouse taps, and modal targeting preserve the original selection path.

Crucial original cached state: 39850F computes EBX=(button==4) BEFORE picking.
Changing only raw event+14 sent the farmer to ground (gold stayed500).
The accepted resource transform sets raw button4 AND EBX1 before original
398761/39873B/398754 continue, preserving original object qualification,
references, ability dispatch and guest SEH. RAII restores the raw event and
nested source frame on return/exception. No victory/resource state is modified.
Air evidence: cached-branch test04 showed gold500→550, mine12500→12450,
and a visible +10 delivery. Fresh worker/mine picks and translated token are
in `build/air-context-cached-branch-startup-mid.log`.

Tree follow-up: all tested initial canopy/trunk coordinates returned ground2.
398536 adds request+4 bit20 for left selection, unlike original right input.
A bounded candidate clears that bit only during the original picker call for
an owned native worker in normal mode, and restores it on return/unwind.
Independent read-only decompilation: `build/touch-context-tree-picker-decompile.log`.
This still requires a real destructible pick and increased lumber on Air.
First tree runner was killed during a45s idle observation (test now captures
in9s intervals). Second tree attempt lost device communication at~17s; CoreDevice
subsequently reports Air unavailable. No tree or enemy attack acceptance claimed.

Reproduction / regression:
```
python3 -I tests/test_ios_touch_context.py
python3 -I tests/test_ios_touch_target_bridge.py
python3 -I tests/ios/touch_context_mutation_gate.py
```
Optimized classifier plus actual production wrapper, stub original callee:
O2/LTO/ASan/UBSan PASS; these are not complete generated/runtime SEH tests.
Tree regression failed before the mask fix then passed;9/9 mutations KILLED.
Final clean fresh lift11modules HARDPASS; local adoption compares all cpp after
normalizing only removed alias definitions079/080. Tables unchanged; provenance
resealed in adopted-cache mode. Game-derived generated sources stay local.


## 2026-10-29 original camera path

OBSERVED: original TFT middle-button drag pans proportionally/inversely. True
Mac map with SDL window2, 120 motion samples of1px/60Hz, scene displacement
approximately120px; game/attempts/camera-middle-oracle-window/run.log and shots.
Earlier background/window1 attempts were invalid and are not acceptance.
Implementation uses ordinary native touch mouse envelope button2 (not completed
contextual tap) and coordinates; relative SDL motion is emitted while middle
held. Removes arrow masks and120ms timer. Single→multi releases/rebases, pinch
releases before wheel, cancellation releases once. No generated camera hook.
Host O2/LTO test PASS,14/14 mutations KILLED; new iPhoneOS App linked/signed.
UNVERIFIED: Air smoothness, actual tree gathering/enemy attack; Air unavailable.


## 2026-10-29 complete left/right tree filter difference

OBSERVED in full Mac runtime/generated game: native owned worker selection,
left request3/flags236; previous clear20 gives216 and original picker returns
2/ground at visible canopy and trunk samples. Actual physical right after goto
returns request3/flags212 and original LTlt object/vtable6f92eaf4. Evidence
context-tree-pick-mask-mac/run.log. Earlier pointer+delayedclick was invalid
because the original cursor had recentered; retained, not accepted.

Change limited to existing native-worker normal-mode scope: clear24 instead20
only inside original picker; RAII restores original flags. Original 398536 and
subsequent bVar3&&bVar8 branch add selection-only20/4. No resource writes.
Regression stub oracle updated to independently recorded236→212; red failed
native worker tree picker includes destructibles, green PASS. CTX10 restores
old mask20 and is KILLED; total10/10 KILLED. Trace fixture now initializes query
word3 (new diagnostic initially exposed missing mock word; not a runtime crash).

VERIFIED Mac actual gathering: context-tree-full-filter-mac,70s/35threads,
selected farmers→native tree tap→chopping→lumber150 to210. Viewed worker,
chopping and resource screenshots. Test ends through watchdog, not match end.
Air remains offline; Mac results do not prove iOS harvesting or touch UX.

Final gold regression under full filter fix: context-gold-full-filter-mac,52s/35threads, original ngol pick and TOUCH_CONTEXT, gold500→650 screenshot viewed. Final trace capped64 rows. Final iPhoneOS App rebuilt/link/sign PASS; Air install remains blocked by unavailable device.


## Own-building contextual worker command (2026-10-30)

The previous filter rejected every target with owner==local slot, including
unfinished human buildings. A native worker tap must route to the original
right command; original game abilities determine assist construction or repair.
No building progress, ability qualification, order queue or victory is changed.

Pinned original IsUnitType enum2 (STRUCTURE), table6F3C7FB4, dispatches to
6F3C7ECA; this pushes0 and calls6F26DE50. That function checks unit+5C
mask0x10000; argument0 skips its optional visibility/state restrictions.
Independent original PE decoding: build/worker-assist-structure-{dispatch,original}.asm.
Generated gen_game_086 / gen_game_054 implement the same loads and call.
The new own-building rule requires validated local selection with a worker,
a fresh unit target, owner==slot and structure bit16. Other own units stay
left selection, as do heroes clicking buildings; physical mouse and modal
spell targets keep their existing paths. The normal right handler remains
responsible for rejecting unsupported faction/ability/dead/finished targets.

Tests: build/worker-assist-{red,green,mutations}.log. The first green attempt
exposed a fixture setup error (previous nonworker case left category0); the
fixture now explicitly restores worker category before the building case.
15/15 focused mutations KILLED, including three new building guards and the
foreground display-wake predicate. These are boundary/host tests, not proof
of real game construction progress or optimized guest SEH correctness.

Air acceptance: build/assist-placed.png shows the initial altar builder and
four idle workers. After selecting a different idle worker and tapping the
unfinished altar, build/assist-worker-joining.png shows that selected worker
beside the altar raising his hammer, with idle count reduced to three.
Resources and building progress follow normal gameplay. This validates human
construction assistance on the installed O2 app; other factions remain untested.
