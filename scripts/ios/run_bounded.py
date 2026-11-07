#!/usr/bin/env python3
"""Bound this task's private POSIX session, never unrelated apps.
Trusted build/test children may use setpgid (Ninja does); deliberate setsid
escapes are outside this runner's contract, not a containment sandbox.
"""
import argparse
import math
import os
import signal
import subprocess
import time


def session_members(session):
    result = subprocess.run(['ps', '-axo', 'pid='], capture_output=True,
                            text=True, check=True, timeout=3)
    members = set()
    for row in result.stdout.splitlines():
        pid = int(row)
        try:
            if os.getsid(pid) == session:
                members.add(pid)
        except ProcessLookupError:
            pass
    return members


def signal_members(session, members, sig):
    for pid in members:
        try:
            # Recheck identity at the signaling boundary, not just in ps.
            if os.getsid(pid) == session:
                os.kill(pid, sig)
        except ProcessLookupError:
            pass


def cleanup(child, known):
    deadline = time.monotonic() + 3
    while True:
        child.poll()  # reap the root even while a child ignores SIGTERM
        try:
            members = session_members(child.pid)
        except (subprocess.SubprocessError, OSError):
            # Keep the last observed identities if ps itself fails.
            members = known
        if not members:
            break
        sig = signal.SIGKILL if time.monotonic() >= deadline else signal.SIGTERM
        signal_members(child.pid, members, sig)
        if sig == signal.SIGKILL:
            break
        time.sleep(.1)
    child.wait(timeout=3)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--seconds', type=float, required=True)
    p.add_argument('--threads', type=int, required=True)
    p.add_argument('command', nargs=argparse.REMAINDER)
    a = p.parse_args()
    if not a.command or not math.isfinite(a.seconds) or a.seconds <= 0 or a.threads <= 0:
        p.error('finite positive timeout/thread ceiling and command required')
    child = subprocess.Popen(a.command, start_new_session=True)
    start = time.monotonic()
    peak = 0
    reason = None
    known = {child.pid}
    try:
        while child.poll() is None:
            members = session_members(child.pid)
            known.update(members)
            count = 0
            for pid in members:
                # Darwin ps -M emits one row per thread. Compiler job groups
                # belong to this session even when PGID differs from cmake.
                threads = subprocess.run(['ps', '-M', '-p', str(pid)],
                                         capture_output=True, text=True, timeout=3)
                count += max(0, len(threads.stdout.splitlines()) - 1)
            peak = max(peak, count)
            if count > a.threads:
                reason = f'thread ceiling exceeded: {count} > {a.threads}'
            elif time.monotonic() - start > a.seconds:
                reason = f'timeout after {a.seconds}s'
            if reason:
                break
            time.sleep(.1)
    finally:
        # Also clean residual children after normal root exit or monitor error.
        cleanup(child, known)
    code = child.returncode
    print(f'bounded: exit={code} peak_threads={peak} elapsed={time.monotonic()-start:.2f}s {reason or ""}', flush=True)
    return 124 if reason else code


if __name__ == '__main__':
    raise SystemExit(main())
