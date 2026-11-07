#!/usr/bin/env python3
"""Production hardware-refresh fault injection in isolated source copies, simulator only."""
from pathlib import Path
import argparse, hashlib, json, os, shutil, subprocess, sys
ROOT=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser()
p.add_argument('--simulator',required=True)
p.add_argument('--fixtures',type=Path,required=True)
a=p.parse_args()
source=ROOT/'platform/ios/game'
scratch=ROOT/'build/touch-hardware-uikit-mutation'
scratch.mkdir(parents=True,exist_ok=True)
files=[x for x in source.iterdir() if x.suffix in ('.mm','.cpp','.h')]
original={x.name:x.read_bytes() for x in files}
for name,data in original.items():(scratch/name).write_bytes(data)
command=[sys.executable,'-I',str(ROOT/'tests/test_ios_touch_layout_ui.py'),
 '--simulator',a.simulator,'--fixtures',str(a.fixtures.resolve()),'--language','zh','--production-bridge','--hardware-refresh']
def run(name,env):
 r=subprocess.run(command,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=150)
 (scratch/(name+'.log')).write_text(r.stdout)
 return r
baseline=run('baseline',os.environ.copy())
assert baseline.returncode==0,baseline.stdout
mutants=[
 ('HW-KEYBOARD','BOOL keyboard=GCKeyboard.coalescedKeyboard!=nil,mouse=GCMouse.mice.count>0;',
  'BOOL keyboard=NO,mouse=GCMouse.mice.count>0;',
  'refresh observes both GameController connection boundaries'),
 ('HW-MOUSE','BOOL keyboard=GCKeyboard.coalescedKeyboard!=nil,mouse=GCMouse.mice.count>0;',
  'BOOL keyboard=GCKeyboard.coalescedKeyboard!=nil,mouse=NO;',
  'refresh observes both GameController connection boundaries'),
 ('HW-RELEASE','{[overlay releaseInputs];overlay.hardwareKeyboard=keyboard;overlay.hardwareMouse=mouse;',
  '{overlay.hardwareKeyboard=keyboard;overlay.hardwareMouse=mouse;',
  'hardware transition releases held modifier exactly once'),
 ('HW-GEAR','overlay.hidden=!touchVisible;',
  'overlay.hidden=keyboard||mouse||!touchVisible;',
  'refresh preserves hittable settings with hardware'),
 ('HW-GESTURE','overlay.gameGesture.enabled=touchSurfaceEnabled(GCKeyboard.coalescedKeyboard!=nil);',
  'overlay.gameGesture.enabled=!keyboard&&!mouse;',
  'hardware preserves direct finger gesture surface'),
]

results=[]
try:
 for ident,old,new,expected in mutants:
  text=original['TouchControls.mm'].decode()
  assert text.count(old)==1,(ident,text.count(old))
  (scratch/'TouchControls.mm').write_text(text.replace(old,new))
  try:r=run(ident,dict(os.environ,REFROZEN_TOUCH_SOURCE=str(scratch)))
  finally:(scratch/'TouchControls.mm').write_bytes(original['TouchControls.mm'])
  assert r.returncode!=0 and expected in r.stdout,(ident,r.stdout)
  receipt=dict(id=ident,status='KILLED',baseline_exit=baseline.returncode,mutant_exit=r.returncode,expected=expected)
  results.append(receipt)
  print(json.dumps(receipt),flush=True)
finally:
 identity={name:dict(sha256=hashlib.sha256(data).hexdigest(),production_unchanged=(source/name).read_bytes()==data,scratch_restored=(scratch/name).read_bytes()==data) for name,data in original.items()}
 (scratch/'identity.json').write_text(json.dumps(identity,indent=2)+'\n')
 (scratch/'results.json').write_text(json.dumps(results,indent=2)+'\n')
 assert all(v['production_unchanged'] and v['scratch_restored'] for v in identity.values())
