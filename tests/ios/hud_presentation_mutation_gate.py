#!/usr/bin/env python3
"""O2/sanitized HUD fault injection; only isolated source copies are changed."""
from pathlib import Path
import hashlib, json, os, subprocess, sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'))
from hud_presentation_mutants import HUD_MUTANTS
out=ROOT/'build/hud-mutation';out.mkdir(parents=True,exist_ok=True)
files=['platform/ios/game/HudPresentation.h','platform/ios/game/HudPresentation.cpp','platform/ios/game/PortraitLayout.h',
       'platform/ios/game/CommandPopupModel.h','tools/x86recomp/src/runtime/hle/user32_window.cpp',
       'tools/x86recomp/src/runtime/hle/native_runtime_options.h','tools/x86recomp/src/runtime/hle/current_graphics.h']
original={p:(ROOT/p).read_bytes() for p in files}
for p,data in original.items():
 path=out/p;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
env=dict(os.environ,REFROZEN_HUD_SOURCE=str(out/'platform/ios/game'),REFROZEN_HUD_RUNTIME=str(out/'tools/x86recomp/src'))
def run(label):
 r=subprocess.run([sys.executable,'-I',str(ROOT/'tests/test_ios_hud_presentation.py')],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=75)
 (out/(label+'.log')).write_text(r.stdout);return r
baseline=run('baseline');assert baseline.returncode==0,baseline.stdout
results=[]
for m in HUD_MUTANTS:
 p=out/m['file'];text=original[m['file']].decode();assert text.count(m['old'])==1,m['id']
 p.write_text(text.replace(m['old'],m['new']))
 try:r=run(m['id'])
 finally:p.write_bytes(original[m['file']])
 assert r.returncode!=0 and ('FAIL '+m['expect']) in r.stdout,(m['id'],r.stdout)
 results.append(dict(id=m['id'],status='KILLED',expected=m['expect']))
 print(json.dumps(results[-1]),flush=True)
assert all((ROOT/p).read_bytes()==data and (out/p).read_bytes()==data for p,data in original.items())
(out/'receipt.json').write_text(json.dumps(dict(results=results,source_sha256={p:hashlib.sha256(data).hexdigest() for p,data in original.items()},production_unchanged=True),indent=2)+'\n')
