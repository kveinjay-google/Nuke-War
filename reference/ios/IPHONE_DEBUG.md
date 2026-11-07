# iPhone 17 Pro Max debug checkpoint — 2026-10-29

Only device `<DEVICE_UDID>` is authorized for current debugging. Leave Air and mini untouched. No push. Game data, generated code and captures stay ignored/local.

## Reproduction

```sh
REFROZEN_ACCEPTANCE_DEVICE_UDID=<DEVICE_UDID> bash scripts/ios/build_game_acceptance.sh
python3 -I tests/test_ios_sign_probe.py
bash -n scripts/ios/build_game_acceptance.sh
python3 -I -m py_compile platform/ios/game-acceptance/sign_and_verify.py
xcrun devicectl device process launch --device <DEVICE_UDID> --terminate-existing --timeout 20 org.refrozen.local.kevin.game -- -loadfile 'Maps/(2)BootyBay.w3m'
```

App: `build/iphone17-debug/ReFrozenIOS.app`, same executable runtime as current Air build, copied and re-signed separately. Profile UUID `<PROFILE_UUID>`, bundle `org.refrozen.local.kevin.game`, team267KQ4A3N4. Existing authorized extended-virtual-addressing capability retained; no new entitlement bypass.

Local evidence under `build/iphone17-debug/`: sign.log, install.json, data-copy.json, data-files.json, menu-launch.json, menu-frame.png, map-launch.json, map-frame.png, map-startup.log, map-interactive-launch.json. Menu and map frame contents visually reviewed; framebuffer capture excludes UIKit overlays and cannot prove touch delivery. Output2868×1320 with full-size present rectangle. Initial HUD500/150/5/12. Periodic capture was enabled temporarily at1800frames and disabled by relaunch; no unbounded capture process remains.

## Local block: XCTest driver connection

`first-native-routing.{log,xcresult}` failed after24s, runnerexit74 before connection, DTX driver channel refused, IDE disconnected. `native-routing-isolated.{log,xcresult}` failed after37s with same exit74/IDEdisconnection when no other xcodebuild process was running. Both bounded150–190s /128hostthreads; observed peak18threads. Zero test methods executed. Phone unlocked, DeveloperMode on, DDI usable/compatible. No matching game crash found in crash list. No evidence of authentication prompt yet. Do not repeat unchanged attempts.

Hypotheses: network transport/session compatibility; not proven. Requested user connect USB while preserving useful independent development. Next: inspect connection transport, retry once under USB with new result path, collect XCTest/device diagnostics if unchanged. Do not claim authentication failure without system evidence. Touch, layout/safe area and audible audio remain pending.

HUD host reader initially invoked an Air-specific test harness with an upright phone image: its deliberate lost-orientation negative assertion failed because upright pixels need no orientation metadata. This does not establish an OCR failure; standalone production-reader phone observation is recorded separately in map-hud-native-verified.log. Keep the failed log rather than claiming harness passed.

## Normal command chain observation (SDL hook, not UIKit acceptance)

A diagnostic text input was added only to the local signed App copy (not the executable), reinstalled without removing sandbox data. `point-input-{sign.log,install.json}`, `point-context-launch.json`. Input uses SDL logical window956×440, not the2868×1320 framebuffer. Initial attempt wrongly used pixels and produced no selection; retained `context-startup.log`, phone-worker.png. Production UIKit conversion already uses window coordinates; no runtime change was inferred from this harness error.

Correct input:15s native-tap469163;18s native-tap567120. Real picker hits peasant (`hpea`), selected-count3, then goldmine (`ngol`), `TOUCH_CONTEXT order=raw-original-right`. Reviewed phone-gather-points.png shows selected farmers and carrying gold; HUD500→620, wood150 and food5/12 unchanged. `phone-gold-evidence.json` accepted exact delta120 using original HUD OCR. This proves normal game command execution on the phone after injection at SDL; it does not prove real UIKit delivery, single-finger box selection or complete playability. Test script paused withF10 after66s. Menu/full-match/cold-save-load acceptance remains separate.

Local O2/LTO gesture/model, Foundation preferences, actual native touch-event and original enemy/context wrapper tests pass: touch-controls-host.log, touch-preferences-host.log, native-touch-event-host.log, touch-context-host.log. These do not replace device acceptance.

Tree follow-up uses native-tap469163 then10060 (logical points): picker hits `LTlt`, dispatches original right command; reviewed phone-lumber.png shows selected peasants carrying/chopping wood and HUD150→210. phone-lumber-evidence.json accepts exact lumber+60, unchanged500gold/5/12food. Initial F6 assessment was incorrect: the combined file-list tail omitted QuickSave. Later focused Save listing confirms Profile1/QuickSave.w3z with19:04 timestamp. phone-save-result.png remains normal world because quicksave returns directly to gameplay. Next bounded scripted attempt uses original F10/S save dialog, namep17 and Return; no memory/state manipulation.

Original F10/S save flow typedp17 (phone-save-name.png visually reviewed), Return returned to world (phone-save-complete.png). Focused save-files.json confirms Profile1/p17.w3z and QuickSave.w3z, both1.4MB. Both backed up locally with SHA256 in save-sha256.txt. Cold load attempt ends process and launches with `-loadfile Save/Profile1/QuickSave.w3z`; this is devicectl launch without debugger, not home-icon launch. Acceptance pending image/status observation.

## Cold process + original menu load — observed

Direct `-loadfile Save/Profile1/QuickSave.w3z` remained black with cursor after approximately four minutes (`cold-load-frame.png`, `cold-load-late.png`); not accepted. Do not infer that all load paths fail.

Separate fresh process13670 launched with **no game arguments**, terminate-existing true, no debugger (`menu-load-launch.json`). The finite SDL input script pressed S, L, Down, Return, then F10 at55s. Reviewed `phone-load-selected.png` shows original Load Single Player dialog with **QuickSave selected** (p17 also listed), Booty Bay metadata. Reviewed `phone-menu-load-result.png` at45s shows restored selected peasants carrying lumber, original world/HUD. Source saved state had500gold/210wood/5-of-12food; loaded result500/240/5-of-12. `phone-cold-menu-load-evidence.json` accepts exact wood+30. `menu-load-startup.log` confirms empty command line and later map controls/selection3.

This supports save → process termination → original menu load → continued gathering on this iPhone. It is SDL scripted input, not UIKit touch or SpringBoard icon launch; no complete match/long-duration save compatibility claim. Reproduce on a fresh no-argument launch using `1 focus in; 12 key S; 18 key L; 24 key Down; 27 key Return; 45 shot phone-menu-load-result; 55 key F10` (one event per line; selection assumes the reviewed two-save list). Both save backups remain local/ignored. Normal game currently paused by F10, periodic capture effectively disabled (interval1000000; finite named captures only).

19:22 local check: phone still localNetwork, no transport change; no unchanged XCTest retry. Read-only iphone-use status is offline/external/unconfigured and has no target UDID, so it is not used to operate this device. Next independent step: original Custom Game setup and opponent configuration; next UIKit attempt only after changed connection evidence.

## Normal original-UI match — active checkpoint 19:44

Fresh menu S/G reaches reviewed Custom Game lobby (`phone-custom-lobby-ready.png`): Booty Bay, WorldEdit team1/red/100%, medium computer team2/blue/100%, both Random. Attempt to select Human did **not** change the lobby; do not infer Human from diagnostic filenames. The normal Start button hotkey S launched **Orc** (`phone-normal-match-initial.png`,500/150/5-of-10). No `-loadfile`, cheats, memory writes or forced outcome. Opponent presence is proven by lobby configuration; actual opponent behavior/combat remains unobserved.

Normal commands in same process13680: peon selection/mine click yields500→530 (`phone-normal-gather.png`); select Great Hall/P produces population5→6 with gold505 after concurrent gathering (`phone-normal-train.png`, exact HUD delta report `phone-normal-train-evidence.json`). Select peon/B/O/place creates visible burrow foundation at375gold/110wood/6-of-10 (`phone-normal-burrow-foundation.png`), then completed burrow495/110/6-of-20 (`phone-normal-burrow-complete.png`). HUD check `phone-normal-burrow-evidence.json` accepts cap+10, concurrent gold+120. Actual placement differs from the intended diagnostic screen location; construction success does not certify placement accuracy or UIKit gestures.

The existing runtime supports TEST_INPUT_FOLLOW. Relative follow path was not read (no commands logged/no screenshot); explicit sandbox absolute path works. Local ignored `launch_diagnostic.py` uses `REFROZEN_TEST_INPUT_FOLLOW` pointing at the path returned by devicectl copy-to, never guessed across reinstalls. Local `phone-input-follow.txt` is append-only between polls; re-copy the whole file so consumed offsets remain valid. `follow-absolute-launch.json` identifies device/process/environment. No executable rebuild or runtime fix was made. Scripted input remains an SDL-level diagnostic.

At19:44 additional normal peon/mine/tree commands and B/B barracks attempt queued. Finite screenshots at+28s/+95s, F10 pause at+97s. Current source HEAD3894b5a, user-owned Hero/player-sequence modifications untouched. Next collect `phone-normal-barracks-{foundation,complete}.bmp`, review actual building/resources, then train troops if construction succeeded; if not, locate failure using picker/queue logs. Complete match, true UIKit and home-icon cold launch remain pending. App has million-frame periodic interval only; finite named captures, no host test/build process running.

## Barracks diagnostic follow-up — 19:53

The files named phone-normal-barracks-complete and phone-normal-barracks-finished-review do **not** show a completed barracks. First is a green placement preview; second has no barracks and no cost deduction (845gold/290wood/6-of-20). Preserve these failures. Re-entering B/B and using existing relative `goto 2100 750` plus click moved the camera into unexplored terrain: reviewed phone-barracks-cost-review.png explicitly says “必须先探测那里”, red preview,885gold/310wood. This establishes the attempt was rejected by the original placement rules; it does not establish a production UIKit fault. The goto helper repeatedly homes the cursor and can trigger edge scrolling.

PID13680 remains alive. Latest finite follow suffix unpauses, Backspace returns to base, captures phone-barracks-base-preview, taps700250, captures phone-barracks-base-placement, pauses F10 at+13. Collect and review these before another command. Device details still localNetwork; no unchanged XCTest bootstrap retry. User-owned test/script files remain untouched.

19:55 reviewed follow-up: Backspace returned to base but the native tap canceled placement into the build menu without cost (phone-barracks-base-placement.png,905/320). Re-enter B then bounded relative move(-300,-100)/click produced an overlapping preview with original “不能在那里进行建造” at935/330 (phone-barracks-relative-cost.png). Next B, relative move(+450,0), click succeeded: phone-barracks-clear-foundation.png shows real scaffold/progress bar at785/300/6-of-20. No code change, no resource/state bypass. Relative motion with small increments avoids the helper's edge-scroll side effect; production UIKit delivery remains unverified. Latest finite suffix unpauses at+1, captures completed building at+75, native-tap765220 at+77, G at+79, queue at+83, trained frame at+120, F10 at+122. Capture names are pending observations, not success claims.

20:00 new observations: phone-grunt-queue-review.png shows completed barracks1200/1200, original “训练中”, grunt icon and food9/20 at755gold/390wood. phone-grunt-trained-review.png shows blue enemy footmen attacking (not a verified living grunt); no claim of completed troop from its filename. Subsequent G/G/G queues troops: reviewed phone-defense-trained.png shows barracks949/1200, training queue and food4/10 after deaths/burrow loss,255gold/460wood. Actual opponent movement, combat effects, casualties and building damage now observed. Full match/normal settlement and native UIKit remain pending. Diagnostic delay left this match strategically behind; preserve genuine outcome without cheats or forced result. Latest finite follow suffix unpause then captures phone-battle-progress-{35,75,115,155}, pausesF10 at+157 (copied19:59:55). PID13680; same App/executable.

## First normal iPhone defeat → statistics → lobby — 20:06

Reviewed phone-battle-progress-35.png: barracks destroyed, blue units attacking burning Great Hall. Reviewed phone-battle-progress-75.png: original “你没能达到胜利”, WorldEdit annihilated, medium computer winner. No surrender, forced result, cheat or game-state mutation. Q reached reviewed phone-normal-results.png: original score screen, elapsed **0:12:07**, computer26694, WorldEdit3420 (unit2050,hero0,resource1370). This is a genuine normal short-match result via SDL scripted normal operations, **not** 30–60minute or UIKit/final Air acceptance.

Original S replay save produced Replay/phone.w3g (92KB); device listing replay-files.json; backup phone.w3g local/ignored. O returned to reviewed phone-postmatch-menu.png, original Custom Game lobby, bothRandom, medium computer, teams1/2. Same PID13680 remains interactive; no queued commands after postmatch-menu shot. No host build/test remains. Host O2/LTO touch model passes, peak1thread, plus5HUD tests pass. Next: preserve replay hash, prepare another normal match with deliberate race/control setup while native XCTest connection remains locally blocked; no unchanged bootstrap retry.

## Diagnostic tap motion fix — 20:15

After returning to lobby, native-tap310148/Home/Down/Return unexpectedly navigated map directories (phone-second-race-setup.png). Source comparison identifies the diagnostic omission: RFControls::movePointer emits SDL_TOUCH_MOUSEID motion before button, but native-tap parser emitted button edges only. New patch0045 aligns the diagnostic with this order, motion at t, native down t+.04, up t+.12; no production gesture/game logic changed. O2/LTO parser test first failed “native tap moves before two edges” (native-motion-red.log), then all assertions passed (native-motion-green.log); native envelope integration and gesture model also passed, peak1thread each.

Incremental full iPhoneOS build succeeded (native-motion-build.log),2jobs,23peakthreads,2.68s; compile_commands confirms actual -O2/-g/-DNDEBUG, arm64/iPhoneOS26.5, no LTO (native-motion-compile.json). vtool shows platformIOS/min16/SDK26.5. Patch reverse-apply check passed. Device validation of new hook pending; do not count old-App results as new-hook validation. Last installed App still old version; PID13680 currently map-selection menu, no pending script.

## New hook installed and menu targeting verified — 20:29

Commit66b7ada full App copied to build/iphone17-debug/native-motion/ReFrozenIOS.app, signed/profile verified and installed only on authorized iPhone. native-motion-verify.json confirms IOS platform,94560generated functions and registry map objects,175489792byte executable. Old signed App copy remains for rollback. Installation changed bundle UUID to4A355E83-A04A-4897-A184-6C03001B8332 and data UUID to6E82CA4A-0706-4F79-AFA3-E5647E7F8C14. First launch used stale follow path; no script ran. Corrected local launch_diagnostic.py from actual copy-to returned path and relaunched. Do not reuse earlier absolute paths.

Reviewed phone-motion-race-dropdown.png: native-tap310148 opens correct race dropdown, cursor at tap. native-tap280180 selects Human; reviewed phone-motion-opponent-dropdown.png shows Human selected and correct opponent dropdown after tap150166. This is device validation of corrected diagnostic motion/button chain, not real UIKit acceptance. Next suffix picks simple computer110208, captures phone-human-easy-lobby, S starts, phone-human-easy-initial at+23,F10pause+25 (copied20:28:36). Collect before choosing world coordinates. No host build/test running; user-owned Hero/player-sequence files untouched.

## Human match continuation — 20:38

New App PID13700 confirmed alive; only authorized iPhone operated, transport remains localNetwork. Reviewed phone-human-barracks-foundation.png shows genuine Human scaffold/progress bar,155gold/90wood/6-of-12. Reviewed phone-human-footman-queue.png actually shows completed barracks,445gold/120wood/8-of-12, with worker selected and rejected farm preview; it does NOT prove troop training. phone-human-farm-foundation.png similarly shows original invalid-placement message and235/90/8-of-12, not a successful farm. Diagnostic suffix failed to leave placement before selecting barracks. Preserve negative evidence; no production touch defect inferred.

At20:38:03 appended finite suffix: Escape twice, select barracks790225, F/F, capture phone-human-barracks-training-review; F8/B/F/place180220, capture phone-human-farm-clear-placement at22seconds, completion review60seconds, F10pause62seconds. Commands are ordinary SDL inputs, not UIKit. Follow file remains append-only at updated sandbox path recorded above. No build or XCTest retry launched, user-owned modifications untouched. Next collect and review the three named captures before claiming results.

20:40 reviewed phone-human-barracks-training-review.png: selected completed barracks1500/1500, original training label/progress and two footman queue entries,355gold/150wood/10-of-12. Reviewed phone-human-farm-complete-review.png: two actual red footmen outside barracks,555gold/180wood/12-of-12; no successful new farm. F8 recentered camera on idle worker, invalidating old world-to-screen placement assumptions. Next bounded suffix uses current reviewed view without another F8, B/F/place735275, captures east-foundation13s/east-complete48s,F10at50s (copied20:40:54). Production UIKit still unverified; no gameplay bypass.

20:42 reviewed phone-human-farm-east-complete.png: original “已完成：农场”, actual east farm,675gold/200wood/12-of-18 and two living footmen. This confirms normal build completion/cap+6 after placement735275 in reviewed camera view. New suffix selects barracks550210/F×3, selects footman450275 and commands760200; capture move21s/army60s,F10at62s. Verify before claiming movement.

20:51 reviewed phone-human-footman-explicit-move.png: selected footman now at east target760200, other troops remain near barracks,420/420health and18-of-18food. M then ordinary native target proves original move command; preceding unqualified selection-mode ground tap did not move, consistent with documented separate command mode. No production behavior modified. New bounded suffix selects/doubleclicks footmen,Ctrl1,A+minimap135403, captures selected/departure/route, F6quick save55s,F10pause62s. Capture and actual selected count/order remain pending.

21:06 current checkpoint: phone-human-army-route.png shows five selected footmen and their minimap position away from base; normal A+minimap targets and living-unit path traversal observed. F6 progress save backed up human-progress-QuickSave.w3z, SHA256 e987d4e51a43dbd1ec64ff536de51128a2456ef4b74bdf9f33b891f6be4d3d86. Group1 double key/ctrlC did not recenter camera in these captures; native minimap left tap did move camera. Do not repeat ineffective camera assumptions. phone-human-forward-combat.png shows creep corpses and damaged selected footman but no direct reviewed attack animation. phone-human-east-enemy-search.png later shows no selected troops and8-of-18food, consistent with all five dying; no crash/result. Easy computer behavior not yet observed.

Next queued at21:06:22: unpause/Backspace/F8, base-recovery capture11s, B/A/place760230, altar-foundation22s/completion70s,F10pause72s. Verify placement using actual frame, not capture name.

UIKit infrastructure read-only check still offline/external/no configured target/UDID; do not reconnect unknown endpoint. Isolated xcresult summary confirms runner13653 exit74 before connection, no actual test method executed; xcresult has no console log. Connection remains localNetwork; no unchanged XCTest retry.

21:19 correction: phone-human-altar-clear-complete.png explicitly says “已完成：兵营” and shows second barracks; previous foundation alone was not sufficient identity evidence. Do NOT count as altar/hero success. First cliff placement did show altar preview, but F10 returned to build submenu; subsequent B selected barracks before A. New suffix Escape twice before B/A; captures actual preview identity9s/foundation16s/completion85s,paused87s, copied21:19:27. Candidate point620240 chosen from latest reviewed open ground.

21:31 phone-human-altar-preview-identity.png does show altar ghost; phone-human-altar-verified-complete.png remains a placement ghost with red cliff tiles,2417gold/470wood/8-of-18, NOT completed altar. New finite retry chooses480250 from reviewed open ground between existing structures, foundation16s/completion82s/F10at84s,copied21:31:04. Repeated original invalid terrain rules are a placement-script limitation, not runtime success.

21:45 verified phone-human-altar-gap-complete.png explicitly says “已完成：国王祭坛”, completed structure and2897gold/510wood/8-of-18. Placement535265 succeeded after flat480250 failed due left barracks overlap. Follow suffix at21:45:56: select altar555250,A,capture hero-training13s,F1at70s,hero-spawn74s,F6at76s,hero-save-checkpoint83s,F10pause85s. Training/spawn/save remain pending until review. No game code changes or direct state manipulation.

## Hero and independent save checkpoint — 21:57

Reviewed phone-human-hero-spawn.png and phone-human-hero-save-checkpoint.png: actual level1 Archmage 麦那斯·唱魔者,450/450HP,285/285mana,one unspent skill point and town portal. Save checkpoint shows3227gold/550wood/13-of-18food. This confirms original altar training and hero creation in current new App; not UIKit or full-match acceptance. New local backup human-hero-QuickSave.w3z SHA25680a9e5e8f5d265c7f0625a5c9ce00f061b83bd4ee24447db2bd2066fe10d8b64; preserve older progress save separately.

21:57:08 finite follow suffix: Escape twice,F1,O,skill-menu10s,W,skill-learned16s,Escape,W,water-elemental25s,F6at28s,F10pause33s. Collect/review captures before asserting skill learned/summon. Only authorized iPhone operated; Air/mini untouched. Device inventory connected iPhone17ProMax. No host build/XCTest running; user-owned dirty files preserved.

21:58 reviewed phone-human-hero-water-elemental.png: actual blue summoned elemental next to Archmage, learned skill icon present, unspent point removed,mana163/285 versus285 before,450HP,3327gold/560wood/13-of-18. Normal O/W learning and W casting succeeded; SDL input only. Post-cast save backed up as human-water-elemental-QuickSave.w3z SHA256 a2ae70624f9b59393fdd294dacd8974d2723a66921ef4c306f6200e92565a091.

21:59 terminated PID13700 after save backup, preserved complete prior follow script as phone-input-human-match-preserved.txt, replaced follow only after termination. Fresh no-argument App launch via launch_diagnostic.py native-motion succeeded21:59:32. Original menu S/L/Down/Return queued; cold-load result45s,F10pause55s. Capture must be reviewed; this is process cold launch, not SpringBoard launch.

22:01 reviewed phone-human-cold-load-result.png shows initial Human500gold/150wood/5-of-12, no hero/buildings. The assumed Down selection loaded an older save, not current hero checkpoint; cold-load of new hero save remains UNVERIFIED. Preserve this negative result; next inspect original pause/load list instead of reusing selection offset. Current App alive and paused, finite pause-menu capture queued.
