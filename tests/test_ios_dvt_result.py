#!/usr/bin/env python3
"""A CLI zero exit must never turn incomplete device evidence into PASS."""
import importlib.util
from pathlib import Path
import unittest
spec=importlib.util.spec_from_file_location('dvt_result',Path(__file__).resolve().parents[1]/'scripts/ios/run_dvt_acceptance.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
TEST='TouchLayoutAcceptanceTests/testCameraGesturesAndRealSelection'
class ResultTests(unittest.TestCase):
    def test_zero_exit_without_test_is_incomplete(self):
        self.assertEqual(m.classify('',TEST,0)['status'],'INCOMPLETE')
    def test_start_without_finish_is_incomplete(self):
        self.assertEqual(m.classify('[plan] begin\n[case]  start  '+TEST,TEST,0)['status'],'INCOMPLETE')
    def test_finish_requires_plan_end(self):
        self.assertEqual(m.classify('[case]  finish '+TEST+'  status=Success dur=1s',TEST,0)['status'],'INCOMPLETE')
    def test_exact_test_pass(self):
        log='[case]  finish '+TEST+'  status=Success dur=1s\n[plan] finish\n'
        self.assertEqual(m.classify(log,TEST,0)['status'],'PASS')
        self.assertEqual(m.classify(log,TEST,124)['status'],'INCOMPLETE')
    def test_wrong_or_skipped_test_not_pass(self):
        self.assertEqual(m.classify('[case]  finish Other/test  status=Success dur=1s\n[plan] finish',TEST,0)['status'],'INCOMPLETE')
        self.assertEqual(m.classify('[case]  finish '+TEST+'  status=Skipped dur=1s\n[plan] finish',TEST,0)['status'],'FAIL')
    def test_recorded_failure_overrides_success(self):
        log='[case]  FAIL '+TEST+' assertion\n[case]  finish '+TEST+'  status=Success dur=1s\n[plan] finish'
        self.assertEqual(m.classify(log,TEST,0)['status'],'FAIL')
if __name__=='__main__':unittest.main()
