#!/usr/bin/env python3
"""Production AcceptEx/GetAcceptExSockaddrs using real TCP and IOCP.

Expected layouts and completion rules: Microsoft mswsock AcceptEx,
GetAcceptExSockaddrs and Winsock SO_UPDATE_ACCEPT_CONTEXT documentation.
"""
import os
from pathlib import Path
import runpy

root = Path(os.environ.get('REFROZEN_ROOT', Path(__file__).resolve().parents[1]))
runpy.run_path(str(root/'tests/test_winsock_iocp.py'),
               init_globals={'WINSOCK_CASE': 'acceptex'}, run_name='__main__')
