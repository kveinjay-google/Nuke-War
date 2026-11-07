#!/usr/bin/env python3
"""Scratch-only host ObjC++ input mutations; no simulator/device operations."""
from pathlib import Path
import hashlib, json, os, subprocess, sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'))
from hidden_hud_input_mutants import HIDDEN_HUD_INPUT_MUTANTS
out=ROOT/'build/hidden-hud-input-mutations';out.mkdir(parents=True,exist_ok=True)
source=ROOT/'platform/ios/game';original={p.name:p.read_bytes() for p in source.iterdir() if p.suffix in ('.h','.mm','.inc','.cpp')}
for name,data in original.items():(out/name).write_bytes(data)
env=dict(os.environ,REFROZEN_TOUCH_SOURCE=str(out))
def run(label):
 r=subprocess.run([sys.executable,'-I',str(ROOT/'tests/test_ios_hidden_hud_input.py')],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=75)
 (out/(label+'.log')).write_text(r.stdout);return r
baseline=run('baseline');assert baseline.returncode==0,baseline.stdout
results=[]
for m in HIDDEN_HUD_INPUT_MUTANTS:
 name=Path(m['file']).name;text=original[name].decode();assert text.count(m['old'])==1,m['id']
 (out/name).write_text(text.replace(m['old'],m['new']))
 try:r=run(m['id'])
 finally:(out/name).write_bytes(original[name])
 assert r.returncode!=0 and 'FAIL '+m['expect'] in r.stdout,(m['id'],r.stdout)
 results.append(dict(id=m['id'],status='KILLED',expected=m['expect']))
 print(json.dumps(results[-1]),flush=True)
assert all((source/name).read_bytes()==data and (out/name).read_bytes()==data for name,data in original.items())
(out/'receipt.json').write_text(json.dumps(dict(results=results,production_unchanged=True,source_sha256={name:hashlib.sha256(data).hexdigest() for name,data in original.items()}),indent=2)+'\n')
