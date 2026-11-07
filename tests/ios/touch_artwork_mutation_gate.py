#!/usr/bin/env python3
"""Bounded O2 UIKit artwork fault injection, using isolated source copies."""
from pathlib import Path
import argparse, hashlib, importlib.util, json, os, subprocess, sys

ROOT = Path(__file__).resolve().parents[2]
p = argparse.ArgumentParser()
p.add_argument('--simulator', required=True)
p.add_argument('--fixtures', type=Path, required=True)
p.add_argument('--system', action='store_true', help='include complete racial component checks')
a = p.parse_args()
sys.path.insert(0, str(ROOT/'tests'))
spec = importlib.util.spec_from_file_location('registry', ROOT/'tests/mutants.py')
registry = importlib.util.module_from_spec(spec)
spec.loader.exec_module(registry)
source = ROOT/'platform/ios/game'
scratch = ROOT/('build/touch-system-mutation' if a.system else 'build/touch-artwork-mutation')
scratch.mkdir(parents=True, exist_ok=True)
original = {x.name:x.read_bytes() for x in source.iterdir() if x.suffix in ('.mm','.cpp','.h','.inc')}
for name, data in original.items(): (scratch/name).write_bytes(data)
command = [sys.executable, '-I', str(ROOT/'tests/test_ios_touch_layout_ui.py'),
           '--simulator', a.simulator, '--fixtures', str(a.fixtures.resolve()),
           '--language', 'zh', '--production-bridge']
def run(name, env):
    result = subprocess.run(command, env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, timeout=150)
    (scratch/(name+'.log')).write_text(result.stdout)
    return result

baseline = run('baseline', os.environ.copy())
assert baseline.returncode == 0, baseline.stdout
results = []
try:
    for ident, file, old, new, expected in registry.IOS_TOUCH_ARTWORK_MUTANTS+(registry.IOS_TOUCH_CHROME_MUTANTS if a.system else []):
        text = original[file].decode()
        assert text.count(old) == 1, (ident, text.count(old))
        (scratch/file).write_text(text.replace(old, new))
        try: result = run(ident, dict(os.environ, REFROZEN_TOUCH_SOURCE=str(scratch)))
        finally: (scratch/file).write_bytes(original[file])
        assert result.returncode != 0 and expected in result.stdout, (ident, result.stdout)
        receipt = dict(id=ident, status='KILLED', expected=expected, mutant_exit=result.returncode)
        results.append(receipt)
        print(json.dumps(receipt), flush=True)
finally:
    (scratch/'results.json').write_text(json.dumps(results, indent=2)+'\n')
    identity = {name:dict(sha256=hashlib.sha256(data).hexdigest(),
                         production_unchanged=(source/name).read_bytes()==data,
                         scratch_restored=(scratch/name).read_bytes()==data)
                for name,data in original.items()}
    (scratch/'identity.json').write_text(json.dumps(identity, indent=2)+'\n')
    assert all(x['production_unchanged'] and x['scratch_restored'] for x in identity.values())
