# LAN unicast implementation plan

Goal: preserve the original Warcraft LAN protocol while allowing explicit IPv4
peers on ordinarily provisioned iOS devices. Execute inline under the user's
standing authorization; no agent or device contention.

- [x] Reproduce original wsock32 ordinal23 crash on Mac/Air; retain logs.
- [x] Implement real bounded IPv4 UDP/TCP handlers and run optimized sanitizer
  loopback tests (tests/test_winsock_lan.py). Fixed runtime and lift inputs stay.
- [x] Test production peer validation, persistence, cancellation and startup
  environment in a Foundation harness; add a themed bilingual Resources dialog.
  Share the runtime parser, reject invalid/non-string/embedded-NUL preferences,
  and never replace a saved setting on invalid input.
- [x] Verify actual UIKit dialog layout on the dedicated simulator in zh/en;
  rerun existing import tests with the new Resources control and Help section.
- [x] Export runtime changes as patch0051; run focused mutation faults against
  real production handlers. Check clean reverse application and preserve other
  dirty runtime experiments.
- [x] Rebuild Mac and iPhoneOS serially with run_bounded.py and inspect final
  iOS link map, actual optimization/platform and retained runtime symbols.
- [ ] Sign with the existing Air-authorized profile after Mac unlock/key access.
- [ ] Use real player operations to host on Mac and connect Air by explicit IP;
  capture discovery, join and map loading separately. Preserve failures and
  never infer synchronized play or a completed match from a successful socket.
- [ ] Record commands, device state, logs and unresolved gates in STATUS/WORKLOG;
  commit only this LAN change after validation. No generated code/game data.


2026-11-02 continuation: patches0052–0057 cover shared kernel socket handles,
IOCP file I/O, AcceptEx, hostname edge cases, blocking accept progress, UDP
truncation and submission/event/queue progress. Latest55/55 mutants PASS; both
complete targets rebuilt, iPhoneOS linkage verified. Signing/Air installation
remain pending Mac unlock/key access; combined build/sign checkbox remains open.
Peer discovery/join/gameplay is unverified. Latest0057 Mac host-room smoke passed
normal menu/create operations with actual UDP/TCP6112 listening,42s bounded run
and reviewed room screenshot; exact staged-source UIKit zh/en also passed.
