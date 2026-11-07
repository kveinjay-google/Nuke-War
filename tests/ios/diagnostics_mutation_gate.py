#!/usr/bin/env python3
"""Serial standard diagnostic mutations in scratch, no physical device."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import sys

ROOT = Path(__file__).resolve().parents[2]
p = argparse.ArgumentParser()
p.add_argument('--simulator', required=True)
a = p.parse_args()
sys.path.insert(0, str(ROOT/'tests'))
import mutate
scratch = ROOT/'build/diagnostics-mutation'
mutate.SCRATCH = str(scratch)
files = ['platform/ios/game/'+name for name in ['Diagnostics.mm','Diagnostics.h','DiagnosticLogStore.h','MouseDiagnostics.h']]
files += ['tests/'+name for name in ['test_ios_diagnostic_log.py','test_ios_mouse_diagnostics.py','test_ios_diagnostics_ui.py']]

def sync():
    # UIKit includes the launcher's production headers. Keep them together.
    shutil.copytree(ROOT/'platform/ios/game', scratch/'platform/ios/game', dirs_exist_ok=True)
    for name in files:
        dest = scratch/name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT/name, dest)
    (scratch/'scripts/ios').mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT/'scripts/ios/run_bounded.py',scratch/'scripts/ios/run_bounded.py')

mutate.sync = sync
original_env = mutate.env
mutate.env = lambda: dict(original_env(), REFROZEN_ROOT=str(ROOT),
    REFROZEN_DIAGNOSTIC_SOURCE=str(scratch/'platform/ios/game'), REFROZEN_TEST_SIMULATOR=a.simulator)
original_run = mutate.run_test
counter = 0

def run(name, timeout):
    global counter
    counter += 1
    code, output = original_run(name, timeout)
    (scratch/f'test-{counter}.log').write_text(output)
    return code, output

mutate.run_test = run
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
before = {name: sha(ROOT/name) for name in files}
ids = [m['id'] for m in mutate.MUTANTS if m['id'].startswith(('IOS-DLG','IOS-DMW','IOS-DUI'))]
sys.argv = [__file__, '--only', ','.join(ids), '--timeout', '100', '--tsv', str(scratch/'results.tsv')]
try:
    result = mutate.main()
finally:
    identity = {name: dict(normal_unchanged=sha(ROOT/name)==digest,
                          scratch_restored=sha(scratch/name)==digest) for name,digest in before.items()}
    (scratch/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
    assert all(all(row.values()) for row in identity.values())
sys.exit(result)
