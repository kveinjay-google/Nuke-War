#!/usr/bin/env python3
"""Serial O2/sanitizer tests on isolated copies, never mutate production sources."""
from pathlib import Path
import hashlib,json,os,subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'))
from native_viewport_mutants import NATIVE_VIEWPORT_TESTS, NATIVE_VIEWPORT_MUTANTS
out=ROOT/'build/native-viewport-mutations';out.mkdir(parents=True,exist_ok=True)
files=['platform/ios/game/'+f for f in ['HudViewport.cpp','PortraitLayout.h','HudPresentation.h','CommandPopupCamera.cpp',
 'CommandPopupModel.h','CommandPopup.h','CommandPopupRoof.h','InventoryTouchModel.h']]
files+=['tools/x86recomp/src/runtime/hle/'+f for f in ['opengl32.cpp','current_graphics.h']]
original={p:(ROOT/p).read_bytes() for p in files}
for p,b in original.items():
 dest=out/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
env=dict(os.environ,REFROZEN_VIEWPORT_SOURCE=str(out/'platform/ios/game/HudViewport.cpp'),
 REFROZEN_PROJECTION_SOURCE=str(out/'platform/ios/game'),REFROZEN_GRAPHICS_RUNTIME=str(out/'tools/x86recomp/src'))
def run(test,label):
 r=subprocess.run([sys.executable,'-I',str(ROOT/'tests'/NATIVE_VIEWPORT_TESTS[test])],env=env,
  capture_output=True,text=True,timeout=75)
 (out/(label+'.log')).write_text(r.stdout+r.stderr)
 return r
for test in NATIVE_VIEWPORT_TESTS:
 r=run(test,'baseline-'+test);assert r.returncode==0,r.stdout+r.stderr
results=[]
for m in NATIVE_VIEWPORT_MUTANTS:
 p=out/m['file'];text=original[m['file']].decode();assert text.count(m['old'])==1,m['id']
 p.write_text(text.replace(m['old'],m['new']))
 try:r=run(m['test'],m['id'])
 finally:p.write_bytes(original[m['file']])
 assert r.returncode!=0 and 'FAIL '+m['expect'] in r.stdout+r.stderr,(m['id'],r.stdout+r.stderr)
 results.append(dict(id=m['id'],status='KILLED',expected=m['expect']))
 print(json.dumps(results[-1]),flush=True)
assert all((ROOT/p).read_bytes()==b and (out/p).read_bytes()==b for p,b in original.items())
(out/'receipt.json').write_text(json.dumps(dict(results=results,production_unchanged=True,
 source_sha256={p:hashlib.sha256(b).hexdigest() for p,b in original.items()}),indent=2)+'\n')
