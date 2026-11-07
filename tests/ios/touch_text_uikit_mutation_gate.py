#!/usr/bin/env python3
"""Real UIKit text-prompt fault injection in isolated source copies, simulator only."""
from pathlib import Path
import argparse, hashlib, json, os, shutil, subprocess, sys
ROOT=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser()
p.add_argument('--simulator',required=True)
p.add_argument('--fixtures',type=Path,required=True)
p.add_argument('--interaction',action='store_true',help='exercise real XCTest Done/Cancel actions')
p.add_argument('--chat-edge-cases',action='store_true')
p.add_argument('--chat',action='store_true',help='exercise the production chat button and real Send/Cancel')
a=p.parse_args()
if a.chat_edge_cases:a.chat=True
if a.chat and a.interaction:p.error('choose chat or generic editor interaction')
source=ROOT/'platform/ios/game'
scratch=ROOT/'build'/('touch-chat-edges-uikit-mutation' if a.chat_edge_cases else 'touch-chat-uikit-mutation' if a.chat else 'touch-text-uikit-interaction-mutation' if a.interaction else 'touch-text-uikit-mutation')
scratch.mkdir(parents=True,exist_ok=True)
files=[x for x in source.iterdir() if x.suffix in ('.mm','.cpp','.h')]
original={x.name:x.read_bytes() for x in files}
for name,data in original.items():(scratch/name).write_bytes(data)
command=[sys.executable,'-I',str(ROOT/'tests/test_ios_touch_layout_ui.py'),
 '--simulator',a.simulator,'--fixtures',str(a.fixtures.resolve()),'--language','zh',
 '--chat-interaction' if a.chat else '--text-interaction' if a.interaction else '--text-prompt']
if a.chat:command+=['--production-bridge']
if a.chat_edge_cases:command+=['--chat-edge-cases']
def run(name,env):
 r=subprocess.run(command,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=400 if a.interaction or a.chat else 150)
 (scratch/(name+'.log')).write_text(r.stdout)
 return r
baseline=run('baseline',os.environ.copy())
assert baseline.returncode==0,baseline.stdout
mutants=[
 ('TEXT-UI-NAME','field.text=initial;field.accessibilityIdentifier=',
  'field.text=@"worldedit";field.accessibilityIdentifier=',
  'production text field focuses with original name'),
 ('TEXT-UI-VALIDATE','done.enabled=data.length>0&&data.length<=limit&&[value rangeOfCharacterFromSet:controls].location==NSNotFound;',
  'done.enabled=YES;', 'production text prompt rejects invalid or oversized input'),
 ('TEXT-UI-FOCUS','[prompt.textFields.firstObject becomeFirstResponder];[prompt.textFields.firstObject selectAll:nil];',
  '[prompt.textFields.firstObject resignFirstResponder];',
  'production text field focuses with original name'),
]
if a.interaction:
 mutants=[
  ('TEXT-UI-DONE','if(!gameTextSession.submit(token,text))',
   'if(!gameTextSession.submit(token,value))',
   'native text commit must equal 2:NukeHour:Hero'),
  ('TEXT-UI-CANCEL','__unused UIAlertAction* action){gameTextSession.cancel(token);}',
   '__unused UIAlertAction* action){gameTextSession.submit(token,"BAD");}',
   'native text commit must equal 1:NukeHour:NukeHour'),
 ]
if a.chat:
 sys.path.insert(0,str(ROOT/'tests'))
 from chat_prompt_mutants import CHAT_UI_MUTANTS, CHAT_EDGE_MUTANTS
 mutants=[(m['id'],m['old'],m['new'],m['expect']) for m in (CHAT_EDGE_MUTANTS if a.chat_edge_cases else CHAT_UI_MUTANTS)]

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
