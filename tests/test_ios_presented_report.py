#!/usr/bin/env python3
"""Hand-calculated displayed intervals and deliberately incomplete windows."""
import copy
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('presented', Path(os.environ.get(
    'REFROZEN_PRESENTED_REPORT', ROOT/'scripts/ios/presented_report.py')))
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)

def row(**kw):
    value = dict(layer=1, seq=1, start_ns=1, end_ns=5000000001, epoch_end_ms=10000.,
                 valid=1, intervals=4, skipped=0, invalid=0, overflow=0,
                 duration_ms=100., first_time=1., last_time=1.1, max_ms=40.,
                 gt33=1, gt50=0, gt100=0, hist='40:1,80:1,120:1,160:1')
    value.update(kw)
    return value

class Presented(unittest.TestCase):
    def test_independent_timestamp_vector_and_units(self):
        r = report.summarize([row()])
        self.assertEqual(r['displayed_intervals'], 4)
        self.assertEqual(r['duration_ms'], 100)
        self.assertEqual(r['interval_throughput_fps'], 40)
        self.assertEqual(r['p95_ms_upper_bound'], 40)
        self.assertEqual(r['p99_ms_upper_bound'], 40)
        self.assertEqual(r['gt33_3_ms'], 1)

    def test_merge_histograms_is_not_median_of_window_percentiles(self):
        a = row(intervals=99, duration_ms=990, first_time=1., last_time=1.99,
                max_ms=10, gt33=0, hist='40:99')
        b = row(seq=2, start_ns=a['end_ns'], end_ns=10000000001, epoch_end_ms=15000,
                intervals=1, duration_ms=100, first_time=1.99, last_time=2.09,
                max_ms=100, gt33=1, gt50=1, hist='400:1')
        r = report.summarize([a, b])
        self.assertEqual(r['p99_ms_upper_bound'], 10)
        self.assertAlmostEqual(r['interval_throughput_fps'], 100000/1090)

    def test_invalid_or_missing_records_never_become_success(self):
        for patch in [dict(valid=0), dict(invalid=1), dict(overflow=1),
                      dict(hist='40:1'), dict(hist='40:1,40:3'), dict(hist='513:4'),
                      dict(duration_ms=float('nan')), dict(last_time=1.2),
                      dict(gt33=5), dict(gt50=2, gt33=1), dict(end_ns=1)]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                report.summarize([row(**patch)])
        with self.assertRaises(ValueError):
            report.summarize([])
        for patch in [dict(seq=1), dict(seq=3), dict(layer=2), dict(start_ns=2),
                      dict(first_time=1.2, last_time=1.3)]:
            second = row(seq=2, start_ns=5000000001, end_ns=10000000001,
                         epoch_end_ms=15000, first_time=1.1, last_time=1.2)
            second.update(patch)
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                report.summarize([row(), second])

    def test_sparse_log_decoding_and_strict_malformed_record(self):
        line = 'INFO: metal-presented: '+' '.join(f'{k}={v}' for k,v in row().items())
        self.assertEqual(report.decode(['unrelated line', line]), [row()])
        for bad in [line.replace('seq=1','seq=nan'), line.replace('valid=1','valid=1 valid=1'),
                    line.replace(' hist=', ' junk='), line.replace('duration_ms=100.0','duration_ms=nan')]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                report.decode([bad])

    def test_only_complete_capture_windows_and_required_coverage(self):
        r = report.summarize([row(), row(seq=2, start_ns=5000000001,
            end_ns=10000000001, epoch_end_ms=15000, first_time=1.1, last_time=1.2)],
            start_epoch=10, end_epoch=15)
        self.assertEqual(r['windows'], 1)
        with self.assertRaises(ValueError):
            report.summarize([row()], min_seconds=90)

    def test_overflow_quantile_is_lower_bound_not_fake_128ms_upper_bound(self):
        r = report.summarize([row(intervals=1, duration_ms=200, first_time=1,
            last_time=1.2, max_ms=200, gt33=1, gt50=1, gt100=1, hist='512:1')])
        self.assertIsNone(r['p99_ms_upper_bound'])
        self.assertEqual(r['p99_ms_lower_bound'], 128)

class Capture(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='nw-presented-report-')
        self.folder = Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)
        self.write('result.json', dict(status='captured', exit_code=0))
        self.write('collectors.json', dict(all_reaped=True, exit_codes=[0, -15]))
        self.write('manifest.json', dict(identity=dict(process=dict(processIdentifier=7))))
        self.write('summary.json', dict(diagnostics_session=dict(pid=7, session='selected')))
        samples = [dict(pid=7, startAbsTime=11, kind='sample',
            timestamp=f'1970-01-01T00:00:{i:02}+00:00') for i in range(2, 17)]
        (self.folder/'process-samples.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in samples))
        self.write('diagnostics/session0/session.json', dict(pid=7, session='selected'))
        self.write('diagnostics/session1/session.json', dict(pid=8, session='other'))
        (self.folder/'diagnostics/session1/part0.log').write_text('metal-presented: malformed unrelated process\n')
        rows = [row(seq=i+1, start_ns=i*5000000000+1, end_ns=(i+1)*5000000000+1,
            epoch_end_ms=(i+1)*5000, intervals=500, duration_ms=5000,
            first_time=1+i*5, last_time=6+i*5, max_ms=10, gt33=0, hist='40:500') for i in range(3)]
        (self.folder/'diagnostics/session0/part0.log').write_text(''.join(
            'metal-presented: '+' '.join(f'{k}={v}' for k,v in r.items())+'\n' for r in rows))

    def write(self, name, value):
        path = self.folder/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value))

    def test_capture_crop_uses_cpu_sample_wallclock_and_selected_process(self):
        result = report.capture_report(self.folder)
        self.assertEqual(result['pid'], 7)
        self.assertEqual(result['capture_start_epoch'], 2)
        self.assertEqual(result['capture_end_epoch'], 16)
        self.assertEqual(result['presented']['windows'], 2)
        self.assertEqual(result['presented']['displayed_intervals'], 1000)
        self.assertEqual(result['presented']['interval_throughput_fps'], 100)

    def test_failed_or_unreaped_capture_cannot_publish_display_metrics(self):
        self.write('result.json', dict(status='failed', exit_code=1))
        with self.assertRaisesRegex(ValueError, 'Unsuccessful capture'):
            report.capture_report(self.folder)
        self.write('result.json', dict(status='captured', exit_code=0))
        self.write('collectors.json', dict(all_reaped=False))
        with self.assertRaisesRegex(ValueError, 'Unsuccessful capture'):
            report.capture_report(self.folder)

    def test_mismatched_process_or_missing_samples_rejected(self):
        self.write('summary.json', dict(diagnostics_session=dict(pid=8, session='selected')))
        self.write('diagnostics/session0/session.json', dict(pid=8, session='selected'))
        with self.assertRaisesRegex(ValueError, 'Diagnostic process does not match'):
            report.capture_report(self.folder)
        self.write('summary.json', dict(diagnostics_session=dict(pid=7, session='selected')))
        self.write('diagnostics/session0/session.json', dict(pid=7, session='selected'))
        (self.folder/'process-samples.jsonl').write_text('')
        with self.assertRaisesRegex(ValueError, 'CPU sample window'):
            report.capture_report(self.folder)

    def cumulative_fixture(self):
        self.write('manifest.json', dict(identity=dict(process=dict(processIdentifier=7)),
            measurement=dict(cpu_metric='cumulative')))
        path = self.folder/'process-samples.jsonl'
        samples = [json.loads(line) for line in path.read_text().splitlines()]
        samples[5] = dict(kind='missing',pid=7,startAbsTime=11,timestamp=samples[5]['timestamp'])
        path.write_text(''.join(json.dumps(r)+'\n' for r in samples))
        return samples

    def test_cumulative_capture_retains_gaps_and_uses_all_receipt_times(self):
        self.cumulative_fixture()
        try:
            result = report.capture_report(self.folder)
        except ValueError as error:
            self.fail('Explicit cumulative capture must retain internal gaps: '+str(error))
        self.assertEqual(result['cpu_metric'],'cumulative')
        self.assertEqual(result['missing_cpu_sample_indices'],[5])
        self.assertEqual((result['capture_start_epoch'],result['capture_end_epoch']),(2,16))
        self.assertEqual(result['presented']['windows'],2)

    def test_cumulative_mode_does_not_accept_bad_identity_boundaries_or_timestamps(self):
        samples = self.cumulative_fixture()
        for index,field,value in [(5,'pid',8),(5,'startAbsTime',12),
                (5,'kind','unknown'),(0,'kind','missing'),(14,'kind','missing'),
                (5,'timestamp',samples[0]['timestamp'])]:
            bad = copy.deepcopy(samples)
            bad[index][field] = value
            (self.folder/'process-samples.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in bad))
            with self.subTest(index=index,field=field),self.assertRaises(ValueError):
                report.capture_report(self.folder)

    def test_interval_default_and_unknown_modes_cannot_accept_a_gap(self):
        self.cumulative_fixture()
        for measurement in ({},dict(cpu_metric='intervals'),dict(cpu_metric='typo')):
            self.write('manifest.json',dict(identity=dict(process=dict(processIdentifier=7)),
                measurement=measurement))
            with self.subTest(measurement=measurement),self.assertRaises(ValueError):
                report.capture_report(self.folder)

if __name__ == '__main__':
    unittest.main()
