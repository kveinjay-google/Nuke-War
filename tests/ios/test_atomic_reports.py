#!/usr/bin/env python3
"""Synthetic collector regression; synthetic reports are not device evidence."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import uuid
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_atomic_reports as c
class Collector(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)
        self.m={'schema':'refrozen.atomic-runtime-build-manifest.v1','fixture_sha256':'a'*64,'sources':{'test':'b'*64},
                'operations':c.OPERATIONS,'modes':c.MODES,'linked_functions':5,'compiler':'test clang',
                'record_gate':'exact-primary-20000000/write-and-nested-21000000/write.v1'}
        for key in ['runtime','dispatch','hle','process','generated']:
            self.m[key+'_flags']=('-O3' if key=='runtime' else '-O2')+' -DNDEBUG -flto=thin'
        self.m['generated_flags']+=' -fnon-call-exceptions -fno-omit-frame-pointer -mno-omit-leaf-frame-pointer'
        self.m['build_id']=hashlib.sha256(json.dumps(self.m,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        for i,op in enumerate(c.OPERATIONS):
            for mode in c.MODES:
                r={'schema':'refrozen.optimized-atomic-runtime.v1','phase':'finished','build':{k:v for k,v in self.m.items() if k!='sources'},
                   'build_id':self.m['build_id'],'operation':op,'operation_index':i,'mode':mode,'main_thread':True,'passed':True,
                   'finished':1,'linked_functions':5,'faults':1+bool(mode&32)+bool(mode&64),'invalid_record':0,'resumed':mode&1,
                   'touched':int(bool(mode&2) and not bool(mode&16)),'hle_depth':1,'boundary_enabled':True,'result_checked':not bool(mode&1),
                   'platform':'iPhoneOS arm64','runtime_gate':c.GATE,'whole_game_seh_accepted':False,'exclusions':c.EXCLUSIONS,
                   'run_id':str(uuid.uuid4()),'started_unix':1,'finished_unix':2,'compiler':'test clang','os_version':'test','device_model':'test','hardware_machine':'iPad16,8'}
                r.update(zip(['expected_memory','expected_eax','expected_edx','expected_flags'],c.EXPECTED[i]))
                r.update(zip(['memory','eax','edx','flags'],c.EXPECTED[i] if not mode&1 else (0,0,0,0)))
                (self.root/f'atomic-{op}-mode-{mode}.json').write_text(json.dumps(r))
        self.file=self.root/'atomic-inc32-mode-0.json'
    def test_complete(self): self.assertEqual(c.check(self.root,self.m)['reports'],112)
    def test_reject_corruption(self):
        original=json.loads(self.file.read_text())
        for key,value in [('phase','started'),('build_id','bad'),('memory',2),('expected_flags',0),('faults',2),('passed',1),('compiler','mixed'),('run_id','bad')]:
            with self.subTest(key=key):
                r=dict(original);r[key]=value;self.file.write_text(json.dumps(r))
                with self.assertRaises(ValueError): c.check(self.root,self.m)
        self.file.write_text(json.dumps(original))
    def test_missing_and_duplicate(self):
        copy=self.root/'nested';copy.mkdir();(copy/self.file.name).write_bytes(self.file.read_bytes())
        with self.assertRaises(ValueError): c.check(self.root,self.m)
    def test_missing(self):
        self.file.rename(self.file.with_suffix(".missing"))
        with self.assertRaises(ValueError): c.check(self.root,self.m)
    def test_manifest_tamper(self):
        m=dict(self.m);m['compiler']='changed'
        with self.assertRaises(ValueError): c.check(self.root,m)
if __name__=='__main__': unittest.main()
