# 2026-11-05 Touch polish

Goal: proportional smooth camera stick, content-fitted detached minimap, and
thumb-reachable Warcraft touch controls informed by MOBA control grouping.

Preserve saved layouts, bindings, input semantics and game data. No version or
generated-code changes. Left stick navigates; right command arc and adjacent
skills/items provide distinct visual hierarchy. Race color stays in the rim;
labels have their own region. Press feedback replaces persistent bright glow.

- [x] Add O2/LTO boundary tests for proportional stick, elapsed-time integration,
  diagonal speed, owner thread, cancellation, targeting, scratch/RAII restoration.
- [x] Publish coherent analog input from UIKit; integrate only on original guest
  UI polls using original camera getters/setter, stop immediately on release.
- [x] Establish minimap content bounds from original rendering metadata, test
  wide/tall/square crops and inverse click mapping, adapt detached frame size.
- [x] Refine default clusters and artwork; add explicit recommended-layout
  action preserving all existing preferences unless that action is tapped.
- [x] Run affected optimized production tests and exact mutation checks; inspect
  zh/en simulator screenshots. Build full O2 iPhoneOS app with two jobs, verify
  static symbols/platform/signature, install same bundle on authorized Air.
- [x] Observe normal-map stick, map navigation and layout; save evidence and
  limitations, update current status and commit verified changes locally.

Acceptance distinguishes deterministic runtime boundary tests, simulator UI,
full application link, and physical play. Smooth input is not a 60-FPS claim.

## Reserve palette follow-up

Resize the centered palette to about56% of safe width/46% of safe height,
with caps740×340pt and usable phone minimums. Direct icon drags own their
pan; scroll the gaps between icons. A top-level preview stays visible outside
the clipping scroll view. Drop outside the palette adds only that action at
the physical drop position (including left-handed layouts); drop a screen
action into the palette hides it. Dropping back into the palette or cancelling
an add leaves preferences untouched. Preserve utility exits and custom layouts.
Save successful drops immediately; restore position on cancelled screen drags.
Validate production UIKit at O2, exact mutations, zh/en and responsive geometry;
then rebuild/sign/install the same bundle without deleting application data.

Execution results: camera35/HUD15/transport8exact kills; UIKit22exactkills across
identical-source records. RealO2 zh/en UI and fullO2/noLTO App linked/signed and
installed as22. Air normal map, physical remove/add, editor close/reopen and
fitted-minimap navigation observed. Continuous-motion smoothness remains
subjective/unmeasured; no fixed FPS or match acceptance.

## Palette scroll/drag distinction — 2026-11-05

User correction: gaps are too small to be the scrolling surface. Ordinary
vertical motion starting anywhere in the reserve grid must scroll, even if
the finger crosses its border. Addition requires holding an icon still for
0.35 seconds (10-point pre-recognition movement tolerance), then dragging it
outside the palette into safe screen space and releasing. Holding and dropping
inside, or cancellation, changes nothing. Short palette taps no longer toggle
visibility. Existing screen-to-palette removal and saved positions remain.

Use UIKit long-press recognition instead of immediate pan recognition, with
the scroll pan waiting only until the hold fails or succeeds. Movement before
the hold fails it naturally and transfers ownership to the scroll view. A
recognized hold cancels button touches and retains drag ownership. Restrict
this hold to the visible layout editor; other gameplay long presses retain
their existing policy. Preview supplies the armed-state feedback.

- [x] Reproduce immediate-pan failure in production UIKit before changes.
- [x] Add real XCTest scrolling from icon surfaces (both directions and across
  palette borders), no tap toggles, hold/drop inside, hold/add outside and
  existing removal checks. These are simulator UI evidence, not game acceptance.
- [x] Implement hold arbitration and update Chinese/English guidance.
- [x] Run exact affected mutations and production UIKit zh/en; build and sign
  the full O2/noLTO app, preserve data when installing on authorized Air.
- [x] Save evidence and a local source commit; distinguish physical observations
  from simulator results.

Verification: old immediate-pan implementation fails real XCTest on the first
icon-started upward swipe; current production UIKit passes both directions,
short tap, hold/drop inside, hold/add outside and screen removal. Full exact
UIKit registry: 27 KILLED, production bytes unchanged, scratch restored.
`build/palette-hold-delivery23` contains complete O2/noLTO iPhoneOS App,
platform2/94560/staticHLE verification, development signature and successful
same-bundle Air install plus independent process launch. New physical game
gestures not claimed. English final deterministic UIKit and actual-touch XCTest both PASS;
local source commit and delivery receipt recorded at close.
