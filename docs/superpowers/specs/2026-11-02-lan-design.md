# LAN crash recovery and local transport

Requested outcome: clicking Local Area Network must not terminate the game;
real local peers must be able to discover, join and play a normal game.

Confirmed cause: the actual Air and Mac full game both terminate at unimplemented
wsock32 ordinal23 (socket), call return address6F6E2086. No socket transport existed.

Implement a Winsock1.1 IPv4 BSD bridge in the pinned runtime: managed guest handles,
Windows sockaddr/fd_set/option layouts, errno mapping, real UDP/TCP, bounded handle
count, guest memory validation and reference-counted cleanup. No worker pool.
Keep generated code, game inputs and logic unchanged. Test actual production
handlers with real loopback sockets, sanitizers and mutation faults, then fullgame.

Discovery options:
1. Original broadcast is preferred when Apple's official profile grants multicast.
2. Current Air profile lacks that entitlement. Add explicitly configured IPv4 peers:
   translate only discovery broadcasts to real unicast datagrams to those peers;
   preserve game protocol, response source addresses and TCP connection unchanged.
3. Bonjour can later supply peer addresses, but is not necessary for the first
   compatibility test. No subnet scans, raw sockets or invented entitlements.

Expose manual peers in launcher's Resources: a LAN settings button, bilingual,
standard themed centered dialog, current local IPv4 addresses, comma-separated
peer addresses, Save/Cancel, persisted preference. Settings apply on next game
start; empty restores original broadcast. Invalid input keeps previous preference.
Help explains matching1.26a versions, same network, firewall/local-network consent,
manual peer setting and the difference between configured/verified support.

Direct implementation follows the user's durable authorization; no new design
approval wait. Acceptance remains empirical: fullgame LAN menu, room discovery,
join, map load, input and continued synchronized play on Air plus Mac. Those
statuses must remain separate. A full normal completed LAN match is pending.
