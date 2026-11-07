# Task session watchdog repair

Observed: Ninja's compiler PID had a distinct PGID from the watched cmake PID.
The existing PGID-only monitor reported peak2 despite a compiler being active.
Use POSIX getsid to account for the private session created at launch; Ninja
setpgid does not leave that session. Revalidate membership before signaling
individual PIDs. Clean residual session processes on timeout, thread breach,
normal root exit and monitoring errors. Never signal unrelated sessions.

Preserve command/CLI, external timeout, signed positive limits and bounded
polling. A deliberately daemonized process calling setsid is outside this
contract; this is a trusted local build/test runner, not a containment sandbox.
Test bounded small subprocesses with new process groups, SIGTERM resistance,
and an unrelated session. No full-game or exception correctness claim follows.
