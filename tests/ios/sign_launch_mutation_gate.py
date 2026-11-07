#!/usr/bin/env python3
"""Source-only signing gate mutations; no actual signing or device access."""
from pathlib import Path
import hashlib
import json
import shutil
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tests'))
import mutate

scratch = ROOT / 'build/sign-launch-mutation'
mutate.SCRATCH = str(scratch)
files = ['scripts/ios/sign_probe.py', 'scripts/ios/package_testflight.py',
         'tests/test_ios_sign_probe.py']


def sync():
    for name in files:
        dest = scratch / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / name, dest)


mutate.sync = sync
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
before = {name: sha(ROOT / name) for name in files}
sys.argv = [__file__, '--only', 'IOS-SLG1,IOS-SLG2', '--timeout', '15',
            '--tsv', str(scratch / 'results.tsv')]
try:
    result = mutate.main()
finally:
    identity = {name: {'normal_unchanged': sha(ROOT / name) == digest,
                       'scratch_restored': sha(scratch / name) == digest}
                for name, digest in before.items()}
    (scratch / 'identity.json').write_text(json.dumps(identity, indent=2) + '\n')
    assert all(all(row.values()) for row in identity.values())
sys.exit(result)
