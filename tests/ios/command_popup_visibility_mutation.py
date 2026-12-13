#!/usr/bin/env python3
"""Inject visibility/suspension faults in scratch copies of the UIKit overlay."""
import argparse, hashlib, json, os, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser();p.add_argument('--simulator',required=True);p.add_argument('--fixtures',type=Path,required=True);p.add_argument('--only',help='comma-separated mutant IDs');a=p.parse_args()
source=Path(os.environ.get('REFROZEN_TOUCH_SOURCE',ROOT/'platform/ios/game'))
original={p.name:p.read_bytes() for p in source.iterdir() if p.suffix in ('.mm','.cpp','.h','.inc')}
scratch=ROOT/'build/popup-visibility-mutation';scratch.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'tests'))
from mutants import POPUP_VISIBILITY_MUTANTS
from command_popup_mutants import POPUP_SUSPENSION_MUTANTS, POPUP_COMPACT_UI_MUTANTS
from command_presentation_mutants import PRESENTATION_UI_MUTANTS
from inventory_touch_mutants import INVENTORY_UI_MUTANTS
from skill_hold_mutants import SKILL_UI_MUTANTS
from expanded_keys_mutants import EXPANDED_KEY_UI_MUTANTS
from controls_help_mutants import CONTROLS_HELP_UI_MUTANTS
from settings_follow_mutants import SETTINGS_FOLLOW_UI_MUTANTS
command=['python3','-I',str(ROOT/'tests/test_ios_touch_layout_ui.py'),'--simulator',a.simulator,'--fixtures',str(a.fixtures.resolve()),'--language','zh']
def run(name,env,bridge,inventory=False):
 r=subprocess.run(command+(['--production-bridge'] if bridge else [])+(['--inventory'] if inventory else []),env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=150)
 (scratch/(name+'.log')).write_text(r.stdout);return r
receipts=[]
for mutation in [*PRESENTATION_UI_MUTANTS,*POPUP_VISIBILITY_MUTANTS,*POPUP_SUSPENSION_MUTANTS,*POPUP_COMPACT_UI_MUTANTS,*INVENTORY_UI_MUTANTS,*SKILL_UI_MUTANTS,*EXPANDED_KEY_UI_MUTANTS,*CONTROLS_HELP_UI_MUTANTS,*SETTINGS_FOLLOW_UI_MUTANTS]:
 if a.only and mutation['id'] not in a.only.split(','):continue
 name=Path(mutation['file']).name;old,new=mutation['old'],mutation['new']
 assert original[name].decode().count(old)==1
 bridge=mutation.get('production_bridge',False);inventory=mutation.get('inventory',False)
 baseline=run(mutation['id']+'-baseline',os.environ.copy(),bridge,inventory)
 assert baseline.returncode==0,baseline.stdout
 for filename,data in original.items():(scratch/filename).write_bytes(data)
 (scratch/name).write_text(original[name].decode().replace(old,new))
 env=dict(os.environ,REFROZEN_TOUCH_SOURCE=str(scratch))
 try:
  mutant=run(mutation['id']+'-mutant',env,bridge,inventory)
  assert mutant.returncode!=0 and mutation['expect'] in mutant.stdout,mutant.stdout
 finally:
  for filename,data in original.items():(scratch/filename).write_bytes(data)
 assert all((source/n).read_bytes()==v and (scratch/n).read_bytes()==v for n,v in original.items())
 receipt=dict(mutant=mutation['id'],result='KILLED',baseline_exit=baseline.returncode,mutant_exit=mutant.returncode,production_bridge=bridge,production_unchanged=True,scratch_restored=True,source=str((source/name).resolve()),source_sha256=hashlib.sha256(original[name]).hexdigest())
 receipts.append(receipt);print(json.dumps(receipt),flush=True)
(scratch/('result-'+a.only.replace(',','-')+'.json' if a.only else 'result.json')).write_text(json.dumps(receipts,indent=2)+'\n')
