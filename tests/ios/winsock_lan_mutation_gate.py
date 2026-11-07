#!/usr/bin/env python3
"""Serial, bounded production Winsock mutations in an isolated scratch tree."""
from pathlib import Path
import hashlib
import json
import shutil
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root/'tests'))
import mutate
from winsock_lan_mutants import LAN_MUTANTS
from winsock_iocp_mutants import IOCP_MUTANTS
from winsock_acceptex_mutants import ACCEPTEX_MUTANTS

scratch = root/'build/winsock-lan-mutation'
mutate.SCRATCH = str(scratch)
files = ['tools/x86recomp/src/runtime/hle/'+n for n in ['shell_net.cpp', 'lan_peers.h', 'kernel32_state.h', 'kernel32_file.cpp', 'kernel32_sync.cpp', 'hle.cpp']]
files += ['platform/ios/game/LanSettings.h', 'tests/test_winsock_lan.py',
          'tests/test_ios_lan_settings.py', 'tests/ios/winsock_lan.cpp',
          'tests/test_winsock_iocp.py', 'tests/ios/winsock_iocp.cpp',
          'tests/test_winsock_acceptex.py', 'tests/ios/winsock_acceptex.cpp',
          'scripts/ios/run_bounded.py']

def destination(name):
    return scratch/name.replace('tools/x86recomp/', 'x86recomp/', 1)

def sync():
    for name in files:
        dest = destination(name)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root/name, dest)

mutate.sync = sync
mutate.configure = lambda: None
mutate.build = lambda: (True, 'Focused tests compile actual production sources')
original = mutate.env
mutate.env = lambda: dict(original(), REFROZEN_ROOT=str(scratch))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
before = {n: sha(root/n) for n in files}
extra_arguments = sys.argv[1:]
sys.argv = [__file__, '--only', ','.join(m['id'] for m in LAN_MUTANTS + IOCP_MUTANTS + ACCEPTEX_MUTANTS),
            '--timeout', '70', '--tsv', str(scratch/'results.tsv'), *extra_arguments]
try:
    result = mutate.main()
finally:
    identity = {n: {'normal_unchanged': sha(root/n) == h,
                    'scratch_restored': destination(n).exists() and sha(destination(n)) == h}
                for n, h in before.items()}
    (scratch/'identity.json').write_text(json.dumps(identity, indent=2)+'\n')
    assert all(all(v.values()) for v in identity.values())
sys.exit(result)
