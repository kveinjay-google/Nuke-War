# Air M4 audio distortion — 2026-10-28

## Confirmed cause and fix

Real TFT sound goes through generated guest Miles → winmm waveOut → SDL
3.4.18 → CoreAudio, not the host mixer. The original waveOutWrite copied
whole buffers immediately. Miles subsequently updates queued future PCM:
`build/audio-buffer-stopped.log` records approximately 8.6 KB changed in
8832-byte buffers. Playing those snapshots created periodic discontinuities.
Neither captured menu nor map PCM clipped; sustained underrun counters were
already stable in the original implementation. This distinguishes the primary
cause from volume clipping or continuous starvation.

Patch0038 retains buffer ownership and reads upcoming PCM on the existing
service thread. Queue depth is two physical output periods converted to input
frames plus16 resampler-history frames. Completion requires submission and
consumption; reset clears SDL and aligns submission sequence. No guest code
runs on the CoreAudio callback. One-period experiment fixed seams but caused
small recurring shortages; two periods plus history removed steady growth.
Capture/diagnostics are opt-in; capture is capped60seconds/device, local only.

## Objective device evidence

Air UDID `<DEVICE_UDID>`, iPad16,8/iPadOS26.6.2.
Booty Bay map SHA256 remains
`3180a12a1df1cbacc3c11da9260e35fff2a3fe53314f63155e5f0735b2408b9e`.

| PCM metric | Original | Two periods + history |
|---|---:|---:|
| Largest100 jumps located at8832-byte seams |100|1|
| Mean seam jump |136.47|44.46|
| Mean ordinary sample jump |26.24|44.02|
| Clipped samples |0|0|

`build/audio-pcm-comparison.json` contains full results. Content/time differs;
this demonstrates removal of seam concentration, not a subjective improvement
percentage. Actual speaker listening, Bluetooth/routes and interruptions remain
unverified. Screenshot from `air-audio-map-after-20261028b.xcresult` was visually
reviewed: actual terrain/peasants/HUD. Its startup logs show request count
233→2577 while short requests56 and missing bytes210560 remain unchanged
(initial no-data startup only).

## Reproduce and regression

```
python3 -I tests/test_ios_wave_stream.py
python3 -I scripts/ios/analyze_audio_pcm.py \
 build/audio-map-captured-stopped.pcm build/audio-after-one-period.pcm \
 build/audio-after-two-periods.pcm --block-frames 2208 --prefix-frames 2 \
 --output build/audio-pcm-comparison.json
python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 64 \
 cmake --build build/ios-game --target ReFrozenIOS --parallel 2
```

Host regression compiles production winmm at-O2 against actual SDL3.4.18,
with shim guest memory/dispatch: queued mutation delivery, completion ownership,
reset, reuse and close rejection. Original eager copy fails; fixed passes.
Eager-copy and stale-reset mutants both fail cleanly (2/2 killed):
`build/wave-stream/mutations.json`. Test watchdog10seconds/thread ceiling16;
observed1thread. This does not replace full generated-game execution.

Final full App build/sign/install evidence:
`build/audio-final-build.log`, `audio-final-sign.log`,
`audio-final-signed-link.json`, `audio-final-install.json`.
App: `build/ios-game/ReFrozenIOS.app`; Mach-O iPhoneOS platform2,94560
functions retained. Final acceptance runner build also passes.
`REFROZEN_AUDIO_DIAGNOSTICS=1` enables queue counters;
`REFROZEN_AUDIO_CAPTURE=1` selects unique sandbox tmp PCM via Entry.mm.
Run test `ReFrozenGameAcceptance/AudioAcceptanceTests/test22AudioMapDiagnostics`
on the fixed Air UDID using the existing xctestrun. It launches real Booty Bay,
waits for map controls, observes45seconds and retains a screenshot.

First final-source test (`air-audio-map-final-20261028a`) exited120 mid-run;
not accepted. Second final-source run `air-audio-map-final-20261028b.xcresult` PASS,
60.30seconds/peak22hostthreads. Final screenshot exported under matching
`-attachments/` and visually reviewed: real terrain, peasants and HUD.
`build/audio-final-air-startup-b.log` latest launch requests233→3046,
short57/missing214320 unchanged after startup. Final-source60second capture
`build/audio-final-air.pcm`, analysis `build/audio-final-pcm.json`:
1/100largest jumps at seams, mean seam29.90 versus ordinary29.12,
max seam448, peak4592, zero clipped samples. This confirms the installed
final source retains the fix without expensive investigative snapshots.
No full-match, save/load or whole-game SEH acceptance is implied.

Follow-up installed-App input/menu sequence
`air-audio-player-actions-20261028a.xcresult` PASS40.22s/21hostthreads.
Actual resumed screenshot reviewed: selected peasant, gold500→550 and map
HUD after menu/Escape. This proves the App survived the normal player sequence;
it does not independently prove physical speaker quality or waveOutReset calls.
