#!/usr/bin/env python3
"""Serialized, bounded portrait mutations in isolated copies, never production."""
from pathlib import Path
import hashlib,json,os,subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'))
from portrait_mutants import PORTRAIT_MUTANTS,PORTRAIT_TESTS
out=ROOT/'build/portrait-mutations';out.mkdir(parents=True,exist_ok=True)
source=ROOT/'platform/ios/game';original={p.name:p.read_bytes() for p in source.iterdir() if p.suffix in ('.h','.mm','.inc','.cpp')}
for name,data in original.items():(out/name).write_bytes(data)
env=dict(os.environ,REFROZEN_PORTRAIT_SOURCE=str(out),REFROZEN_TOUCH_SOURCE=str(out))
def run(test,label):
 testenv=dict(env)
 if test=='ios-portrait-preferences':testenv['REFROZEN_TOUCH_SOURCE']=str(out/'TouchControls.mm')
 r=subprocess.run([sys.executable,'-I',str(ROOT/'tests'/PORTRAIT_TESTS[test])],env=testenv,capture_output=True,text=True,timeout=75)
 (out/(label+'.log')).write_text(r.stdout+r.stderr);return r
for test in PORTRAIT_TESTS:
 r=run(test,'baseline-'+test);assert r.returncode==0,r.stdout+r.stderr
results=[]
for m in PORTRAIT_MUTANTS:
 name=Path(m['file']).name;s=original[name].decode();assert s.count(m['old'])==1,(m['id'],s.count(m['old']))
 (out/name).write_text(s.replace(m['old'],m['new']))
 try:r=run(m['test'],m['id'])
 finally:(out/name).write_bytes(original[name])
 assert r.returncode!=0 and 'FAIL '+m['expect'] in r.stdout+r.stderr,(m['id'],r.stdout+r.stderr)
 results.append(dict(id=m['id'],status='KILLED',expected=m['expect']))
 print(json.dumps(results[-1]),flush=True)
assert all((source/name).read_bytes()==data and (out/name).read_bytes()==data for name,data in original.items())
(out/'receipt.json').write_text(json.dumps(dict(results=results,production_unchanged=True,source_sha256={name:hashlib.sha256(data).hexdigest() for name,data in original.items()}),indent=2)+'\n')
