# LAN socket / completion-port integration

Current scope: native transport and the Windows socket-to-kernel boundary.
Full Mac game hosting now reaches the original Booty Bay room. Discovery,
joining, synchronized gameplay and a completed LAN match remain unverified.
Keep the independent popup deployment candidate separate.

## Observed failure

The original generated `game.dll` function at `0x6f6e1700` creates and binds
a TCP listener, then associates it with an existing I/O completion port.
The previous private Winsock handle table was invisible to `GetHandle`.
`CreateIoCompletionPort(socket, port, 0, 0)` consequently returned zero and the
original guest immediately closed the listener. Evidence:
`build/lan-investigation/mac-host-room.log`, return site `0x6f6e17e4`, close
site `0x6f6e17ef`. The saved `mac-shots/room-host-later.png` displays
“寻找游戏失败。”; it does **not** demonstrate a hosted room.

`test_winsock_iocp.py` initially fails at “listener socket associated with
IOCP” using real production handles, actual completion-port/file handlers and
real loopback TCP. `iocp-red.log` preserves that behavioral failure.

## Implementation and limits

- Sockets use the existing unique kernel handle allocator and a `Socket`
  kernel object. Completion-port ownership/key are shared object metadata.
- `ReadFile`/`WriteFile` submit real socket operations; `GetQueuedCompletionStatus`
  pumps nonblocking send/receive from the existing guest waiter. No host worker
  pool is added. Read and write FIFO ordering are independent.
- Socket close and final Winsock cleanup cancel outstanding operations once,
  update OVERLAPPED status, signal events and post failed completion packets.
  Cancellation callbacks execute outside the global handle-table mutex.
- Event low bit suppresses the packet while preserving event signaling.
  A newly pending operation resets an already signaled event.
- Safety limits are 256 sockets, 64 pending operations per socket and 1,024
  outstanding socket operations globally, including queued packets until
  consumed. These are host resource limits, not claims about Windows maxima.
- Guest buffers and OVERLAPPED ranges are checked before submission and again
  before completion. Invalid memory is an explicit error.
- Event-only overlapped I/O without an associated completion port returns
  ERROR_NOT_SUPPORTED (50). It must receive real wait integration before use;
  no pending operation is fabricated. Patch0052 does not implement AcceptEx;
  the actual game's next failure and patch0053 are described below.
  WSARecv/WSASend and extension GUID lookup remain unimplemented.
- Existing file pread/pwrite offsets and completion packets retain their
  behavior. Full game/network acceptance remains separate from focused tests.

## Reproduce

```sh
/opt/homebrew/bin/python3 -I tests/test_winsock_iocp.py
/opt/homebrew/bin/python3 -I tests/test_winsock_lan.py
/opt/homebrew/bin/python3 -I scripts/ios/run_bounded.py --seconds 600 --threads 32 \
  /opt/homebrew/bin/python3 -I -u tests/ios/winsock_lan_mutation_gate.py
```

The focused C++ fixtures compile actual production sources with Apple Clang,
`-O2 -Wall -Wextra -Werror -fsanitize=address,undefined`, no LTO. Test executables
have external 15/20-second deadlines and an eight-thread ceiling. The preferences
fixture retains O2/LTO with LLVM backend `-threads=1`. Apple's linker still
uses system threads: measured complete serial preferences build peak21; the
combined gate peak22. Do not describe the complete build as one system thread.
An initial whole-gate ceiling16 stopped its own process group before tests;
`iocp-transport-mutation.log` retains that resource stop. No unrelated process
was stopped. The gate is serial and uses a measured32-total-thread ceiling.

Patch0052 applies after0051 on the fixed runtime. Four-file forward replay and
reverse-apply checking are recorded in `iocp-patch-replay.json`. Game binaries,
generated sources, keys and test screenshots remain ignored/local.

## Actual next failure and asynchronous accept (0053)

The full Mac program rebuilt with0052 successfully associated listener4C30
with port436C at guest return6F6E17E4, then fatally called address0 from
6F6DBD6D. Generated function6F6DBD20 calls the AcceptEx pointer at6FADA630;
initialization6F6D9FB0 loads mswsock.dll and fetches AcceptEx and
GetAcceptExSockaddrs. Evidence: `iocp-mac-host-room.log` and local crash report
`iocp-mac-data/refrozen/crashes/crash-1793649265-38636.txt` under
`build/lan-investigation/`.

Patch0053 appends a provided mswsock pseudo module, preserving existing module
indices, and registers real eight-argument APIs. The existing IOCP guest-wait
pump polls the real listening descriptor, accepts into the supplied guest
socket identity and optionally receives actual initial TCP data. It produces
the listener completion key, actual byte count, original OVERLAPPED pointer,
Windows IPv4 address blocks and GetAcceptExSockaddrs pointers. Pending returns
FALSE/ERROR_IO_PENDING and leaves synchronous bytes output untouched.
SO_UPDATE_ACCEPT_CONTEXT actually copies supported host socket options.
Accept does not create a worker, invent a peer or return fabricated payload.
The supplied socket's blocking mode/options survive acceptance. A temporarily
nonblocking listener descriptor prevents the pump blocking after poll; accept,
close and FIONBIO changes serialize on its I/O mutex. Initial receive0 completes
on connection; nonzero receive waits for real data or graceful EOF.

The same64-per-socket/1,024-global credits apply. Guest output and OVERLAPPED
are revalidated. Target/listener close cancels once, event low bit suppresses
IOCP delivery while signaling the event, and all credits release after packet
consumption. Event-only operation without a port remains explicitly unsupported.

Microsoft ABI references:
- https://learn.microsoft.com/en-us/windows/win32/api/mswsock/nf-mswsock-acceptex
- https://learn.microsoft.com/en-us/windows/win32/api/mswsock/nf-mswsock-getacceptexsockaddrs

`test_winsock_acceptex.py` compiles actual production socket/file/IOCP code,
with only guest-memory/registration boundaries supplied by the fixture. It
checks actual loopback connections, pending/no-connection behavior, peer ports,
data, EOF, context options, nonblocking mode, event suppression, output unmap,
eight bounded close/pump races, duplicate target rejection,64-pending cap and
exact cancellation/credit release. O2 ASan/UBSan, no LTO; no new global O0
exception is introduced. The initial RED is `acceptex-red.log`. Darwin's defined
SO_ACCEPTCONN returned ENOPROTOOPT42 (`acceptex-diagnostic.log`); successful real
listen calls are tracked instead. The first expanded test incorrectly assumed
immediate readability on a nonblocking accepted socket; it now waits through
real Winsock select before reading (`acceptex-boundaries{,2}.log`).

Final transport/IOCP/AcceptEx mutation gate: **47/47 KILLED**, all expected
assertions, no survivors/timeouts/invalids,112.64s,peak4 total process threads.
`acceptex-transport-mutation-final.{log,tsv}` and scratch `identity.json` retain
the evidence. Earlier attempt's45kills plus one invalid duplicate anchor and
one compile-failing mutant are retained but do not count as a passing gate;
the anchors were corrected, both checked, then the full gate rerun.

## Full-program integration evidence

- Mac actual runtime rebuild: `acceptex-mac-build.log`, exit0,1.56s,peak4.
- Normal original LAN menu/create/map actions reach a hosted Booty Bay room:
  `acceptex-mac-host-room2.log` and
  `acceptex-mac-shots/room-host-later.png`. Actual guest submits pending accepts
  from6F6DBD73. No fatal before the deliberate42s deadline; peak35threads.
  This proves **room hosting**, not peer discovery or a match. The preceding
  run failed to save images because its output directory was absent; retained
  as `acceptex-mac-host-room.log`, not used for visual proof.
- iPhoneOS complete App relink: `acceptex-ios-build.log`, exit0,15.71s,peak23;
  `acceptex-ios-link.json` verifies platform2,system-only dependencies and
  94,560 generated entries. `acceptex-ios-runtime-receipt.json` stores actual
  AppleClang/O2/no-LTO commands, binary SHA256 and API/registrar/pump symbols.
  An internal helper was inlined under O2; presence is checked through real
  exported pump and HLE symbols. It remains **unsigned and uninstalled**.
-0053 forward/reverse replay matches both actual sources:
  `acceptex-patch-replay.json`. Whole ordered patch chain from fixed upstream
  ad1b16b30b3cc049e47a1ebbf96e8066b32191e1 reconstructs all six network/IOCP
  files exactly: `transport-pinned-replay3.json`. Earlier local replay harness
  attempts missed prefixed include matching/plain-diff headers; they are not
  runtime failures. No tool branch, cached generated code or user files reset.

Reproduce additional checks (serialize builds, inspect shared resources):

```sh
python3 -I tests/test_winsock_acceptex.py
python3 -I scripts/ios/run_bounded.py --seconds 600 --threads 32 python3 -I -u tests/ios/winsock_lan_mutation_gate.py
python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 48 cmake --build build/macos-baseline --target refrozen --parallel 1
python3 -I scripts/ios/run_bounded.py --seconds 1800 --threads 48 cmake --build build/ios-game --target ReFrozenIOS --parallel 1
python3 -I scripts/ios/verify_game_app.py build/ios-game/ReFrozenIOS.app --map build/ios-game/ReFrozenIOS.linkmap --report build/lan-investigation/acceptex-ios-link.json
```

Mac two-client discovery/join and Air peer checks are separate acceptance
steps. Physical installation still requires the pending Mac unlock/signing-key
authorization. The verified popup-only candidate and signed fallback remain
preserved in their independent directories.

## Same-host discovery attempt (2026-11-02)

Two full Mac instances used separate XDG data/registry directories and the
original broadcast discovery, with no explicit peers. No peer joined. In
`build/lan-investigation/pair2/client.log`, wsock32 ordinal23 creates UDP,
ordinal21 enables SO_BROADCAST, then ordinal2 returns FFFFFFFF from the bind
at guest return6F6E2175. Host lsof records actual UDP *:6112 and TCP *:6112
LISTEN (`pair2/host-sockets.txt`). A bind address/port conflict is the leading
hypothesis; this trace did not capture WSAGetLastError, so10048 is not an
observed value. `pair1` lacked the ordinal trace filter and cannot identify
the failing API by itself.

The valid follow-up `pair4` starts only after prior sockets have closed and
checks host UDP/TCP readiness before starting the client. Client registry
`gameplay/netgameport` is DWORD6113 (real TAB-separated registry records).
The same UDP bind fails. This does not establish whether netgameport controls
only TCP or whether the client's registry lookup differs. Do not change
default socket reuse or generated game logic to manufacture a same-host pass.
Pair2 and pair4 wrappers both exit0 after intentional cleanup,82.36/82.24s,
peak69 total process threads under an80-thread bound. Wrapper exit0 is not
game/discovery success; both guests were alive before cleanup. No background
game process remains from these runs.

`pair3` is INVALID: it was inadvertently started before pair2's cleanup was
terminal and its host could not bind. Only that wrapper was terminated; its
children were cleaned up. Preserve `mac-pair3.log` without using it to judge
the port setting. Further paired runs must confirm the prior session is
terminal and UDP/TCP6112 released. The next useful acceptance is Mac↔Air on
separate hosts, after the pending signing authorization. Real discovery,
joining, synchronized map play and a normal match remain UNVERIFIED.


## Review corrections and progress independence (0054–0057)

VERIFIED by focused real-source regressions and the latest55-mutant gate:

-0054: Winsock gethostbyname(NULL) and gethostbyname("") resolve the actual local
host, including active non-loopback IPv4 interfaces. Previous code rejected
both; dedicated NULL/empty cases and IOS-SOCK16/17 detect regression.

-0055: blocking accept must not hold a socket mutex while waiting for a peer.
Poll the retained descriptor outside the mutex, recheck state/mode and accept
nonblocking under the lock. This preserves blocking guest semantics without
stalling unrelated IOCP progress; IOS-IOCP17 detects the original stall.

-0056: socket ReadFile uses recvmsg to detect truncated UDP messages and reports
WSAEMSGSIZE for synchronous and overlapped calls. The delivered prefix is
retained and the remainder discarded. IOS-IOCP18/19 detect silent truncation.

-0057: overlapped transport starts on submission, independently of notification
dequeue. Existing event waits pump sockets without adding a worker. GQCS pumps
before inspecting its queue, preventing queued application packets from starving
networking while preserving FIFO order. IOS-IOCP20/21/22 cover these progression
points. Event-only I/O without an associated port still explicitly fails; this
supports event notification, including low-bit suppression, on associated sockets.

`progress-current-red.log` retains the genuine queue-starvation failure.
The first follow-up fixture assumed immediate UDP arrival; it now independently
polls the real receiving descriptor before testing GQCS, without reading or
pumping it. `progress-ready-green.log` is the corrected optimized sanitizer pass.
Full serial gate `progress-full-mutation.log`:55/55 KILLED at intended assertions,
159.73s,peak22. Frozen TSV/identity copies are `progress-mutation-results.tsv` and
`progress-mutation-identity.json`; production untouched, scratch restored.

Replay after the fixed-base→0053 tree checks0054–0057 in order, matches all six
network/IOCP files byte-for-byte, and reverse-applies cleanly:
`progress-patch-replay.json` extends `transport-pinned-replay3.json`. The fixed
x86recomp revision, generated code, dependencies and patch order are retained.

Latest serial full builds: Mac1.76s/peak23 and iPhoneOS2.84s/peak23, exit0.
`progress-{mac,ios}-build.log`, `progress-ios-link.json`, and
`progress-ios-runtime-receipt.json` record actual Apple Clang21.0.0, iPhoneOS26.5,
O2/no-LTO, platform2,94,560 generated functions and defined AcceptEx/registrar/pump
and popup symbols. Linker's existing duplicate avutil/swscale warning remains.
The latest Mac build was subsequently **launched** through normal LAN/player
operations into the original Booty Bay hosted-room screen. Reviewed
`progress-mac-host/shots/room-host-later.png` shows Start/Cancel and an open
second slot; `progress-mac-host/result.json` records UDP6112 and TCP6112 LISTEN.
The bounded42s run remained alive without fatal before intentional cleanup,
peak35threads; wrapper exit0 establishes cleanup, not peer or gameplay success.
The iOS build remains **unsigned/uninstalled**. The independent verified popup
candidate remains unchanged. Mac unlock/private-key authorization still blocks
physical deployment; do not repeat signing under unchanged conditions.

Exact staged-source validation (without unrelated map/cheat/worker edits) passed
all three Winsock regressions, Foundation settings and actual iPhoneOS O2 syntax
compilation (`scoped-precommit.log`). Dedicated-simulator production UIKit zh/en
passed1366x1024 layout with peak10threads each (`scoped-ui-{zh,en}.log`); that
simulator was shut down after both runs. These tests do not prove Air networking.

Next useful live test is Mac↔Air with selected-unit UIKit screenshots and normal
LAN host/discovery/join operations. Same-host bind failures remain open; no socket
test or build substitutes for those acceptance steps.
