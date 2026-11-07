#!/usr/bin/env python3
"""Collector rejection regression; synthetic reports never count as device evidence."""
import copy,importlib.util,json,tempfile,unittest,uuid
from pathlib import Path
S=importlib.util.spec_from_file_location('collector',Path(__file__).with_name('hle_interlocked_collect.py'));c=importlib.util.module_from_spec(S);S.loader.exec_module(c)
ROOT=Path(__file__).resolve().parents[2]
class Collector(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
  self.m=json.loads((ROOT/'build/ios-hle-interlocked-runtime/hle-interlocked-build-manifest.json').read_text())
  for o,m in c.CASES:
   mem=1 if m&2 or o==0 else 0xffffffff if o==1 else 0 if o==4 else 9;eax=1 if m&2 or o==0 else 0xffffffff if o==1 else 0;faults=0 if m==256 else 1+int(bool(m&96))
   r=dict(schema='refrozen.hle-interlocked-runtime.v1',phase='finished',operation=c.OPS[o],operation_index=o,mode=m,main_thread=True,passed=True,finished=1,linked_functions=5,faults=faults,invalid_record=0,resumed=m&1,seen=faults,hle_depth=1,boundary_enabled=True,result_checked=not bool(m&1),memory=0 if m&1 else mem,eax=0 if m&1 else eax,nested_memory=int(bool(m&96)),expected_memory=mem,expected_eax=eax,platform='iPhoneOS arm64',runtime_gate=c.GATE,whole_game_seh_accepted=False,exclusions=c.EXCLUSIONS,run_id=str(uuid.uuid4()),started_unix=1.,finished_unix=2.,compiler='test',os_version='test',device_model='test',hardware_machine='test',build={k:v for k,v in self.m.items()if k!='sources'},build_id=self.m['build_id'])
   (self.root/f'hle-interlocked-{c.OPS[o]}-mode-{m}.json').write_text(json.dumps(r))
  self.path=self.root/'hle-interlocked-inc32-mode-0.json'
 def tearDown(self):self.tmp.cleanup()
 def mutate(self,k,v):
  r=json.loads(self.path.read_text());r[k]=v;self.path.write_text(json.dumps(r))
 def test_complete(self):self.assertEqual(c.check(self.root,self.m)['reports'],67)
 def test_rejects_corruption(self):
  for k,v in [('phase','started'),('passed',1),('faults',0),('seen',0),('invalid_record',1),('hle_depth',2),('memory',9),('eax',9),('finished',2),('result_checked',False),('whole_game_seh_accepted',True),('build_id','x'),('hardware_machine','mixed')]:
   with self.subTest(k=k):
    original=self.path.read_text();self.mutate(k,v)
    with self.assertRaises(ValueError):c.check(self.root,self.m)
    self.path.write_text(original)
 def test_missing(self):
  self.path.rename(self.root/'absent.json')
  with self.assertRaises(ValueError):c.check(self.root,self.m)
 def test_duplicate(self):
  d=self.root/'other';d.mkdir();(d/self.path.name).write_text(self.path.read_text())
  with self.assertRaises(ValueError):c.check(self.root,self.m)
 def test_duplicate_id(self):
  other=self.root/'hle-interlocked-inc32-mode-1.json';r=json.loads(other.read_text());r['run_id']=json.loads(self.path.read_text())['run_id'];other.write_text(json.dumps(r))
  with self.assertRaises(ValueError):c.check(self.root,self.m)
 def test_unwind_must_not_return(self):
  self.path=self.root/'hle-interlocked-inc32-mode-1.json';self.mutate('eax',1)
  with self.assertRaises(ValueError):c.check(self.root,self.m)
 def test_nested_must_repair(self):
  self.path=self.root/'hle-interlocked-inc32-mode-32.json';self.mutate('nested_memory',0)
  with self.assertRaises(ValueError):c.check(self.root,self.m)
if __name__=='__main__':unittest.main()
