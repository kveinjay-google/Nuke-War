#!/usr/bin/env python3
"""Independent identity/gap vectors; no device connection or third-party imports."""
import importlib.util
import os
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('sampler',Path(os.environ.get('REFROZEN_PROCESS_SAMPLER',ROOT/'scripts/ios/sample_process.py')))
sampler=importlib.util.module_from_spec(spec)
spec.loader.exec_module(sampler)

class Samples(unittest.TestCase):
    def test_invalid_pid_rejected_without_device_or_resource_creation(self):
        for pid in (0, -1, True, 1.5, '7'):
            with self.subTest(pid=pid), self.assertRaises(ValueError):
                sampler.Selection(pid)

    def test_identity_is_pid_and_birth_not_optional_unique_id(self):
        state=sampler.Selection(7)
        a=state.sample([dict(pid=7,startAbsTime=11,uniqueID=20,cpuUsage=80)],'first')
        try:
            b=state.sample([dict(pid=7,startAbsTime=11,uniqueID=None,cpuUsage=81)],'second')
        except ValueError:
            self.fail('Optional uniqueID absence must not terminate the selected live process')
        self.assertEqual((a['pid'],b['pid'],b['cpuUsage']),(7,7,81))
        self.assertEqual(b['timestamp'],'second')
        self.assertEqual(state.start,11)

    def test_missing_sample_recorded_without_inventing_cpu_or_new_process(self):
        state=sampler.Selection(7)
        state.sample([dict(pid=7,startAbsTime=11)],'first')
        missing=state.sample([dict(pid=8,startAbsTime=12)],'gap')
        self.assertEqual(missing,dict(kind='missing',pid=7,startAbsTime=11,timestamp='gap'))
        self.assertNotIn('cpuUsage',missing)
        self.assertEqual(state.sample([dict(pid=7,startAbsTime=11)],'next')['kind'],'sample')

    def test_pid_reuse_ambiguity_and_invalid_birth_fail(self):
        for bad in ([dict(pid=7,startAbsTime=12)],
                    [dict(pid=7,startAbsTime=11)]*2,
                    [dict(pid=7)], [dict(pid=7,startAbsTime=-1)]):
            state=sampler.Selection(7)
            state.sample([dict(pid=7,startAbsTime=11)],'first')
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                state.sample(bad,'second')

    def test_initial_missing_and_input_not_mutated(self):
        state=sampler.Selection(7)
        self.assertIsNone(state.sample([],'empty')['startAbsTime'])
        row=dict(pid=7,startAbsTime=11)
        self.assertEqual(state.sample([row],'first')['kind'],'sample')
        self.assertEqual(row,dict(pid=7,startAbsTime=11))

if __name__=='__main__':
    unittest.main()
