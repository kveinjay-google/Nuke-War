# Air XCTest initialization investigation

Read-only investigation, 2026-10-28. No device connection, installation, launch,
settings change, test execution, or game operation was performed for this review.
The Air remains owned by root's HLE fixture matrix. STATUS was not edited.

## Established failure boundary

The existing `build/ios-game-acceptance/air-first-20261028T1734.xcresult`
records Air `<DEVICE_UDID>`, iPad Air 11-inch (M4), iOS 26.6.2
(23G90). Xcode is locally 26.6 (17F113); the build/test SDK recorded is iPhoneOS
26.5. Different SDK/device patch versions alone do not establish incompatibility.

`air-first-action-log.json` records successful runner launch and resume. Runner
PID 14715 printed `Running tests...` at 01:36:19.950459+0800 and initialization
failure at 01:37:20.100318+0800: **60.149859 seconds**. Error domain
`com.apple.dt.XCTest.XCTFuture`, code 1000, description `Timed out while enabling
automation mode.` Neither `test01HomeIconColdLaunch` nor
`test02BootyBayWorkerTouch` started. The test tree has only `System Failures` and
the runner initialization error. The summary's `totalTestCount: 1` counts that
synthetic failure node, not one executed acceptance method.

The original command already supplied a 180-second default **test execution**
allowance and an outer 600-second watchdog. Those did not replace the roughly
60-second automation initialization deadline. Raising either alone would repeat
the same untested condition rather than address this evidence.

Exported diagnostics contain only stdout/stderr repeating the timeout. The
referenced Session log and partial devicectl diagnostics ZIP under Staging are
absent from the finalized bundle. No available testmanagerd/AX daemon trace
establishes whether authorization, automation-service readiness, accessibility,
transport, or another device state caused the wait.

## Runner configuration inspected

- The generated `.xctestrun` correctly has `IsUITestBundle`,
  `IsXCTRunnerHostedTestBundle`, and `UseUITargetAppProvidedByTests` true.
- `TestHostBundleIdentifier` is
  `org.refrozen.local.kevin.gameacceptance.xctrunner`; no game application product
  dependency or `UITargetAppPath` is present. The tests explicitly select the
  separately installed game.
- The runner executable is arm64 only (`xcrun lipo -info`). The original
  destination omitted `arch`; xcodebuild warned about four matching destinations
  and selected arm64e in the result. This is a concrete variable available for a
  controlled retry; it is **not evidence that arm64e selection caused the hang**.
- The actual signed runner entitlements contain the expected application/team
  identifiers, keychain group, and `get-task-allow: true`. Launch succeeded.
  This neither proves testmanagerd automation authorization nor demonstrates a
  missing entitlement. Do not add private entitlements based on this timeout.
- The UIKit launch-screen message was a warning preceding the timeout, not a
  recorded termination reason.

## Local pymobiledevice3 evidence and limitation

Installed executable: `$HOME/hermes-agent/.venv/bin/pymobiledevice3`,
package version **10.9.0**. Sources under the matching Python 3.11 site-packages
were inspected without running any device command. `--help` commands only were
used.

`services/dvt/testmanaged/xcuitest.py` uses two testmanagerd connections plus
Instruments process control; it initializes control/main sessions, launches the
runner, calls `authorize_test(pid)`, waits for the reverse XCTestDriverInterface,
and starts the test plan. `dtx_services.py` selects capability-based session
initialization for iOS >=17 and `_IDE_authorizeTestSessionWithProcessID_` for
>=12. RSD service name is `com.apple.dt.testmanagerd.remote`; >=17 runner
configuration uses `/System/Developer/Library/PrivateFrameworks/` and
`XCTestManagerVariant=DDI`.

This is an available **different host orchestration path**, with useful debug
milestones. It still uses XCTest automation and the same device services;
it is not a proven workaround for the Air's timeout. Presence of >=17 branches
also does not certify compatibility with this physical iOS 26.6.2 installation.

A host-only configuration experiment using fake app paths and product_version
26.6.2 confirmed a trap for this external-App runner:

```text
TestConfig(runner_app_info=..., target_app_info=None).to_xctestconfiguration(...)
productModuleName = WebDriverAgentRunner
initializeForUITesting = True
targetApplicationBundleID = None
targetApplicationPath = /whatever-it-does-not-matter/but-should-not-be-empty
XCTestBundlePath = /offline/Runner.app/PlugIns/ReFrozenGameAcceptance.xctest
```

`productModuleName` is overwritten to the runner's actual module only when
`target_app_info` is present in the installed implementation. The CLI additionally
exposes no test-selection option; its `--timeout` applies to waiting for test-plan
completion after startup, not every preceding handshake. Therefore do not
blindly run `developer dvt xcuitest <our-runner>` and treat its behavior as a
clean comparison. A custom TestConfig must explicitly preserve this runner's
module/external-App semantics and select one test, and the whole operation needs
an external timeout. The offline experiment does not prove that the default
module value necessarily causes a device failure.

## Proposed bounded next observation (not executed)

After root finishes the HLE matrix and deliberately transfers device ownership:

1. Record the unlocked screen, Developer Mode/test readiness, connected transport,
   current free storage and Xcode availability as observed facts. Do not change
   pairing, reset settings, or terminate unrelated device services speculatively.
2. Keep the same signed runner/game. Collect a live daemon log independently of
   xcresult, since the prior automatic diagnostics failed. The installed command
   supports a fixed UDID, NDJSON output and regex filtering; a candidate command,
   to be run under a 180-second outer watchdog, is:

   ```sh
   $HOME/hermes-agent/.venv/bin/pymobiledevice3 syslog live \
     --udid <DEVICE_UDID> --format json \
     --regex 'testmanagerd|XCTAutomation|AXRuntime|automation|ReFrozenGameAcceptance' \
     --out '<fresh root-selected log path>'
   ```

   Absence from filtered logs does not prove absence of events. If the service
   cannot supply these logs, record that limitation rather than claiming a
   daemon-level diagnosis. This observer itself must stop after its bound.
3. Run **one** existing case using a destination explicitly containing
   `arch=arm64` and a fresh result path, retaining the prior serial settings:

   ```text
   -destination 'platform=iOS,id=<DEVICE_UDID>,arch=arm64'
   -only-testing:ReFrozenGameAcceptance/GameAcceptanceTests/test01HomeIconColdLaunch
   ```

   This removes the observed ambiguous destination selection. Inspect actual
   runner/test-case start events and the independent daemon log; a second
   initialization timeout still counts as zero executed acceptance methods.
   Passing the method would require separate screenshot review of its game
   assertions. This proposed case intentionally operates the Home Screen/game
   and must wait until root releases the active session.
4. If unchanged, a second experiment can replace only the host orchestration
   with pymobiledevice3 RSD/DDI, using the **same** signed runner and explicit
   correct product module, main-thread UI initialization and one-test filter.
   Capture `ctrl session result`, `main session result`, `authorize_test result`,
   reverse-driver readiness, plan start and case start. Reaching a farther
   milestone can distinguish host/session orchestration from the earlier wait;
   another automation-mode timeout still does not locate a game defect.
   Prepare and review that custom adapter first; the stock CLI is not the
   one-case external-App equivalent described above.

Do not repeat the original full two-case command without an observed state or
configuration change. Current acceptance remains **blocked before test
execution**, with underlying cause unestablished.

## Root physical arm64 retry, 2026-10-28 11:50

Same runner/game, fixed arch=arm64, only test01HomeIconColdLaunch; retained
independent pymobiledevice3 syslog observer180s/32threads and Xcode240s/128threads.
`build/ios-game-acceptance/air-arm64-home.log` records runner14918 and failed
initialization; no actual test method executed. Exit65,58.63s,peak20hostthreads.
Thus arm64 destination alone did not resolve initialization.

Independent daemon evidence is now available in
`build/ios-game-acceptance/air-arm64-system.ndjson`, focused excerpts
`air-arm64-auth-evidence.json`: testmanagerd2143 received automation request,
then explicitly logged **Writer daemon requires authentication to enable
automation mode** and created **Enable UI Automation** prompt. This identifies
a device-authentication requirement missing from prior diagnostics; do not
attempt to bypass it. Root asked user once to authorize on-device; no password
requested or collected. Further retry waits for changed authorization state.
This does not establish a game bug or Home-icon/touch acceptance.
