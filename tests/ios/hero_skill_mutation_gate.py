#!/usr/bin/env python3
"""Serial O2 hero skill host/UIKit fault injection with isolated sources."""
from pathlib import Path
import argparse,hashlib,json,os,subprocess,sys
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'tests'))
import mutants
p=argparse.ArgumentParser();p.add_argument('--movement',action='store_true');p.add_argument('--simulator');p.add_argument('--fixtures',type=Path);p.add_argument('--ui-only',action='store_true');a=p.parse_args()
source=root/'platform/ios/game';out=root/('build/hero-movement-mutations' if a.movement else 'build/hero-skill-mutations');out.mkdir(parents=True,exist_ok=True)
original={f.name:f.read_bytes() for f in source.iterdir() if f.suffix in ('.h','.mm','.cpp','.inc')}
for name,data in original.items():(out/name).write_bytes(data)
results=[]
def run(ident,kind,env):
 if kind in ('hero','popup'):
  assert a.simulator and a.fixtures
  cmd=[sys.executable,'-I',str(root/'tests/test_ios_touch_layout_ui.py'),'--simulator',a.simulator,'--fixtures',str(a.fixtures.resolve()),'--language','zh']
  if kind=='hero':cmd+=['--hero-skills']
 else:cmd=[sys.executable,'-I',str(root/(('tests/test_ios_hero_movement.py' if a.movement else 'tests/test_ios_hero_skills.py') if kind=='model' else 'tests/test_ios_command_popup.py'))]
 r=subprocess.run(cmd,env=env,capture_output=True,text=True,timeout=150 if kind in ('hero','popup') else 60)
 (out/(ident+'.log')).write_text(r.stdout+r.stderr);return r
try:
 host=mutants.IOS_HERO_MOVEMENT_HOST_MUTANTS if a.movement else mutants.IOS_HERO_HOST_MUTANTS
 ui=mutants.IOS_HERO_MOVEMENT_UI_MUTANTS if a.movement else mutants.IOS_HERO_UI_MUTANTS
 cases=([] if a.ui_only else host)+(ui if a.simulator else [])
 for kind in dict.fromkeys(c[-1] for c in cases):
  baseline=run('baseline-'+kind,kind,os.environ.copy());assert baseline.returncode==0,baseline.stdout+baseline.stderr
 for ident,file,old,new,expected,kind in cases:
  text=original[file].decode();assert text.count(old)==1,(ident,text.count(old))
  (out/file).write_text(text.replace(old,new))
  try:r=run(ident,kind,dict(os.environ,REFROZEN_TOUCH_SOURCE=str(out),REFROZEN_POPUP_SOURCE=str(out)))
  finally:(out/file).write_bytes(original[file])
  # Exact runtime assertion required. A compiler error or timeout is not a kill.
  marker=expected if kind in ('hero','popup') else 'FAIL '+expected
  assert r.returncode!=0 and marker in r.stdout+r.stderr,(ident,r.stdout+r.stderr)
  item=dict(id=ident,status='KILLED',expected=marker,exit=r.returncode);results.append(item);print(json.dumps(item),flush=True)
finally:
 (out/'results.json').write_text(json.dumps(results,indent=2)+'\n')
 identity={n:dict(sha256=hashlib.sha256(b).hexdigest(),production_unchanged=(source/n).read_bytes()==b,scratch_restored=(out/n).read_bytes()==b) for n,b in original.items()}
 (out/'identity.json').write_text(json.dumps(identity,indent=2)+'\n');assert all(v['production_unchanged'] and v['scratch_restored'] for v in identity.values())
