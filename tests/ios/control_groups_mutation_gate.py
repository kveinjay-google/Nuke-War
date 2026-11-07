#!/usr/bin/env python3
"""Serial O2 host/UI mutations; mutate isolated sources, retain all evidence."""
from pathlib import Path
import argparse,hashlib,json,os,subprocess,sys
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'tests'))
import mutants
p=argparse.ArgumentParser();p.add_argument('--ui-only',action='store_true');p.add_argument('--simulator');p.add_argument('--fixtures',type=Path);a=p.parse_args()
src=root/'platform/ios/game';out=root/'build/control-group-mutations';out.mkdir(exist_ok=True)
original={f.name:f.read_bytes() for f in src.iterdir() if f.suffix in ('.h','.mm','.cpp','.inc')}
for name,data in original.items():(out/name).write_bytes(data)
results=[]
def run(ident,ui,env):
 cmd=[sys.executable,'-I',str(root/'tests/test_ios_touch_layout_ui.py'),'--simulator',a.simulator,'--fixtures',str(a.fixtures.resolve()),'--language','zh','--production-bridge'] if ui else [sys.executable,'-I',str(root/'tests/test_ios_control_groups.py')]
 r=subprocess.run(cmd,env=env,capture_output=True,text=True,timeout=150 if ui else 50)
 (out/(ident+'.log')).write_text(r.stdout+r.stderr);return r
try:
 for ui,cases in [(False,[] if a.ui_only else mutants.IOS_CONTROL_GROUP_HOST_MUTANTS),(True,mutants.IOS_CONTROL_GROUP_UI_MUTANTS if a.simulator else [])]:
  if not cases:continue
  baseline=run('baseline-ui' if ui else 'baseline-host',ui,os.environ.copy());assert baseline.returncode==0,baseline.stdout+baseline.stderr
  for ident,file,old,new,expect in cases:
   text=original[file].decode();assert text.count(old)==1,(ident,text.count(old))
   (out/file).write_text(text.replace(old,new))
   try:r=run(ident,ui,dict(os.environ,REFROZEN_TOUCH_SOURCE=str(out)))
   finally:(out/file).write_bytes(original[file])
   assert r.returncode!=0 and expect in r.stdout+r.stderr,(ident,r.stdout+r.stderr)
   item=dict(id=ident,status='KILLED',expected=expect,exit=r.returncode);results.append(item);print(json.dumps(item),flush=True)
finally:
 (out/'results.json').write_text(json.dumps(results,indent=2)+'\n')
 identity={n:dict(sha256=hashlib.sha256(b).hexdigest(),production_unchanged=(src/n).read_bytes()==b,scratch_restored=(out/n).read_bytes()==b) for n,b in original.items()}
 (out/'identity.json').write_text(json.dumps(identity,indent=2)+'\n');assert all(v['production_unchanged'] and v['scratch_restored'] for v in identity.values())
