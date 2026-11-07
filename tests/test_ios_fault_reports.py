#!/usr/bin/env python3
"""Collector rejects stale builds, mixed metadata and nonoptimized fixtures."""
import copy
import json
from pathlib import Path
import runpy
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
API = runpy.run_path(str(ROOT / 'scripts/ios/check_fault_runtime_reports.py'))

class Reports(unittest.TestCase):
    def test_accept_and_reject(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            template = {'schema':'refrozen.optimized-fault-runtime.v1', 'phase':'finished',
                'passed':True, 'main_thread':True, 'finished':1, 'linked_functions':5,
                'invalid_record':0, 'hle_depth':1, 'boundary_enabled':True,
                'whole_game_seh_accepted':False, 'platform':'iPhoneOS arm64',
                'runtime_gate':'full-runtime/synthetic-PE/generated-five-functions/one-process-per-mode',
                'runtime_optimization':'Release default -O3; dispatch/HLE/process -O2; -DNDEBUG -flto=thin',
                'generated_optimization':'-O2 -flto=thin -fnon-call-exceptions -fno-omit-frame-pointer -mno-omit-leaf-frame-pointer',
                'compiler':'clang', 'os_version':'26', 'device_model':'iPad', 'exclusions':['raw atomics'],
                'started_unix':1, 'finished_unix':2, 'build_id':'a'*64,
                'build':{'schema':'refrozen.fault-runtime-build-manifest.v1', 'build_id':'a'*64,
                    'fixture_sha256':'b'*64, 'compiler':'clang',
                    'record_gate':'exact-primary-20000000/read-write-and-nested-21000000/write.v1',
                    'runtime_flags':'-O3 -DNDEBUG -flto=thin',
                    'dispatch_flags':'-O3 -DNDEBUG -flto=thin -O2',
                    'hle_flags':'-O3 -DNDEBUG -flto=thin -O2',
                    'process_flags':'-O3 -DNDEBUG -flto=thin -O2',
                    'generated_flags':'-O3 -DNDEBUG -flto=thin -O2 -fnon-call-exceptions -fno-omit-frame-pointer -mno-omit-leaf-frame-pointer'}}
            for mode in API['MODES']:
                r = dict(template, mode=mode, run_id=str(mode),
                    faults=1+bool(mode&32)+bool(mode&64), resumed=mode&1,
                    touched=int(bool(mode&2) and not bool(mode&16)))
                (root/f'fault-runtime-mode-{mode}.json').write_text(json.dumps(r))
            self.assertEqual(API['check'](root, 'a'*64)['reports'], 25)
            path = root/'fault-runtime-mode-97.json'
            good = json.loads(path.read_text())
            mutants = [dict(good, build_id='c'*64), dict(good, phase='started'),
                       dict(good, compiler='other'), dict(good, invalid_record=1),
                       dict(good, run_id='0'), dict(good, device_model='other')]
            badflags = copy.deepcopy(good)
            badflags['build']['generated_flags'] += ' -O0'
            mutants.append(badflags)
            for mutant in mutants:
                path.write_text(json.dumps(mutant))
                with self.assertRaises(ValueError):
                    API['check'](root, 'a'*64)

if __name__ == '__main__':
    unittest.main()
