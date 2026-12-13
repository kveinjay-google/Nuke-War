#!/usr/bin/env python3
"""Independent timing vectors and small, bounded collector failure fixtures."""
import importlib.util
from contextlib import redirect_stdout
import io
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('collector', Path(os.environ.get('REFROZEN_PERFORMANCE_COLLECTOR', ROOT/'scripts/ios/collect_performance.py')))
collector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(collector)


class Timing(unittest.TestCase):
    def test_interval_throughput_and_nearest_rank(self):
        result = collector.intervals([10, 20, 30, 40])
        self.assertEqual(result['interval_count'], 4)
        self.assertEqual(result['duration_ms'], 100)
        self.assertEqual(result['interval_throughput_fps'], 40)
        self.assertEqual(result['p95_ms'], 40)
        self.assertEqual(result['p99_ms'], 40)
        self.assertEqual(result['gt33_3_ms'], 1)

    def test_bad_intervals(self):
        for values in ([], [0], [-1], [math.nan], [math.inf]):
            with self.subTest(values=values), self.assertRaises(ValueError):
                collector.intervals(values)

    def test_cpu_requires_one_process_and_monotonic_window(self):
        rows = [dict(pid=7, startAbsTime=11, timestamp=f'2026-12-04T00:00:0{i}+00:00',
                     cpuUsage=50+i, physFootprint=1234) for i in range(4)]
        result = collector.cpu_summary(rows, 7, 11, 3)
        self.assertEqual(result['median_single_core_percent'], 51.5)
        for field, value in [('pid', 8), ('startAbsTime', 12), ('cpuUsage', math.nan),
                             ('timestamp', rows[0]['timestamp'])]:
            bad = [dict(r) for r in rows]
            bad[2][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                collector.cpu_summary(bad, 7, 11, 3)
        with self.assertRaises(ValueError):
            collector.cpu_summary(rows[:1], 7, 11, 3)

    def test_graphics_is_system_display_not_game_submissions(self):
        rows = [dict(XRVideoCardRunTimeStamp=i*1000000,
                     CoreAnimationFramesPerSecond=59, **{'Device Utilization %': 62})
                for i in range(4)]
        result = collector.graphics_summary(rows, 3)
        self.assertEqual(result['median_system_display_fps'], 59)
        self.assertEqual(result['median_device_gpu_percent'], 62)
        for value in [0, math.nan]:
            bad = [dict(r) for r in rows]
            bad[2]['XRVideoCardRunTimeStamp'] = value
            with self.assertRaises(ValueError):
                collector.graphics_summary(bad, 3)
        with self.assertRaises(ValueError):
            collector.graphics_summary([], 3)

    def test_cpu_gaps_are_explicit_failures_not_zero_or_silent_averages(self):
        rows = [dict(kind='sample', pid=7, startAbsTime=11,
                     timestamp=f'2026-12-04T00:00:0{i}+00:00',
                     cpuUsage=50+i, physFootprint=1234) for i in range(4)]
        rows[2] = dict(kind='missing', pid=7, startAbsTime=11,
                       timestamp=rows[2]['timestamp'])
        with self.subTest(transport='missing fields'), self.assertRaisesRegex(ValueError, 'Missing CPU sample'):
            collector.cpu_summary(rows, 7, 11, 3)
        # A gap marker is authoritative even if a transport supplies numeric
        # placeholders. Those values cannot silently become an average.
        rows[2].update(cpuUsage=0, physFootprint=1234)
        with self.subTest(transport='numeric placeholders'), self.assertRaisesRegex(ValueError, 'Missing CPU sample'):
            collector.cpu_summary(rows, 7, 11, 3)

    def test_cumulative_cpu_uses_monotonic_totals_and_reports_gaps_explicitly(self):
        rows=[dict(kind='sample',pid=7,startAbsTime=11,
            timestamp=f'2026-12-04T00:00:0{i}+00:00',cpuUsage=None,physFootprint=1234,
            procAge=(10+i)*1000000000,cpuTotalUser=2000000000+i*500000000,
            cpuTotalSystem=1000000000+i*250000000) for i in range(4)]
        rows[1]=dict(kind='missing',pid=7,startAbsTime=11,timestamp=rows[1]['timestamp'])
        summarize=getattr(collector,'cumulative_cpu_summary',None)
        self.assertTrue(callable(summarize),'Cumulative CPU requires a distinct, explicitly selected metric')
        report=summarize(rows,7,11,3)
        self.assertEqual(report['cpu_seconds'],2.25)
        self.assertEqual(report['device_elapsed_seconds'],3)
        self.assertEqual(report['mean_single_core_percent'],75)
        self.assertEqual(report['missing_sample_indices'],[1])
        self.assertEqual(report['samples'],3)
        self.assertNotIn('median_single_core_percent',report)
        # The interval metric stays strict: cumulative evidence is never used
        # to fabricate instantaneous CPU or turn a failed interval run green.
        with self.assertRaises(ValueError):
            collector.cpu_summary(rows,7,11,3)
        # Independent host-receipt drift must not change the device-time mean.
        for row, fraction in zip(rows, ('0', '1', '2', '3')):
            row['timestamp'] = f'2026-12-04T00:00:0{fraction}.{fraction}00000+00:00'
        self.assertEqual(summarize(rows,7,11,3)['mean_single_core_percent'],75)
        rows[1]['startAbsTime'] = 12
        with self.assertRaises(ValueError):
            summarize(rows,7,11,3)

    def test_cumulative_cpu_rejects_counter_reset_identity_and_boundary_gaps(self):
        summarize=getattr(collector,'cumulative_cpu_summary',None)
        self.assertTrue(callable(summarize),'Cumulative CPU summary is required')
        rows=[dict(kind='sample',pid=7,startAbsTime=11,
            timestamp=f'2026-12-04T00:00:0{i}+00:00',physFootprint=1234,
            procAge=(10+i)*1000000000,cpuTotalUser=2000000000+i*500000000,
            cpuTotalSystem=1000000000+i*250000000) for i in range(4)]
        for index,field,value in [(0,'kind','missing'),(3,'kind','missing'),
            (2,'startAbsTime',12),(2,'pid',8),(2,'cpuTotalUser',0),
            (2,'cpuTotalSystem',0),(2,'cpuTotalSystem',math.nan),(2,'procAge',1),
            (2,'timestamp',rows[0]['timestamp']),(2,'kind','unknown')]:
            bad=[dict(x) for x in rows];bad[index][field]=value
            with self.subTest(index=index,field=field),self.assertRaises(ValueError):
                summarize(bad,7,11,3)
        # A long window must still reject absent boundary observations, even
        # when the remaining samples exceed the minimum duration threshold.
        longer=[dict(kind='sample',pid=7,startAbsTime=11,
            timestamp=f'2026-12-04T00:00:0{i}+00:00',physFootprint=1234,
            procAge=(10+i)*1000000000,cpuTotalUser=2000000000+i*500000000,
            cpuTotalSystem=1000000000+i*250000000) for i in range(10)]
        for boundary in (0,9):
            bad=[dict(x) for x in longer];bad[boundary]['kind']='missing'
            with self.subTest(boundary=boundary),self.assertRaisesRegex(ValueError,'boundary'):
                summarize(bad,7,11,9)

    def test_sampler_uses_selected_virtualenv_and_explicit_userspace_device(self):
        cpu, graphics = collector.collector_commands(
            '/chosen/venv/bin/pymobiledevice3', 'AIR-ONLY', 7, 90, Path('/capture'))
        self.assertEqual(cpu, ['/chosen/venv/bin/python3', '-I',
            str(Path(os.environ.get('REFROZEN_PERFORMANCE_COLLECTOR', ROOT/'scripts/ios/collect_performance.py')).with_name('sample_process.py')), '--userspace', '--udid',
            'AIR-ONLY', '7', '90', '/capture/process-samples.jsonl'])
        self.assertEqual(graphics, ['/chosen/venv/bin/pymobiledevice3', 'developer',
            'dvt', 'graphics', '--udid', 'AIR-ONLY'])

    def test_disabled_graphics_is_unavailable_not_zero_fps_or_gpu(self):
        try:
            result = collector.graphics_summary(None, 90)
        except (TypeError, ValueError):
            self.fail('Explicitly disabled graphics must be reported as unavailable')
        self.assertEqual(result['samples'], 0)
        self.assertFalse(result['available'])
        for field in ('median_system_display_fps', 'median_device_gpu_percent',
                      'gpu_execution_ms', 'displayed_frame_p99_ms'):
            self.assertIsNone(result[field])
        # Empty/malformed enabled streams must still fail.
        with self.assertRaises(ValueError):
            collector.graphics_summary([], 90)

    def test_house_arrest_copy_is_explicit_bounded_and_propagates_failure(self):
        device = collector.Device('AIR-ONLY', 'chosen.game', Path('/capture'))
        expected = ['/chosen/venv/bin/pymobiledevice3', 'apps', 'pull', '--udid',
            'AIR-ONLY', 'chosen.game', 'Library/Application Support/Diagnostics',
            '/capture']
        with tempfile.TemporaryDirectory() as temporary:
            device.output = Path(temporary)
            expected[-1] = str(device.output)
            def copy(command, **kwargs):
                (Path(command[-1])/'Diagnostics').mkdir()
            with patch.object(collector.subprocess, 'run', side_effect=copy) as run:
                try:
                    device.diagnostics(transport='house-arrest', pymobiledevice3=expected[0])
                except TypeError:
                    self.fail('HouseArrest must be an explicit diagnostics transport')
                args, kwargs = run.call_args
                self.assertEqual(args[0], expected)
                self.assertTrue(kwargs['check'])
                self.assertLessEqual(kwargs.get('timeout', math.inf), 30)
        with tempfile.TemporaryDirectory() as temporary:
            device.output = Path(temporary)
            with patch.object(collector.subprocess, 'run', side_effect=OSError('disconnected')):
                with self.assertRaises(OSError):
                    device.diagnostics(transport='house-arrest', pymobiledevice3=expected[0])
            with patch.object(collector.subprocess, 'run') as run:
                with self.assertRaises(ValueError):
                    device.diagnostics(transport='typo', pymobiledevice3=expected[0])
                run.assert_not_called()

    def test_house_arrest_normalizes_cli_directory_shape_without_overwrite(self):
        # pymobiledevice3 AFC pull appends basename(source) to its destination.
        # Reproduce that external CLI contract, rather than mocking success only.
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            device = collector.Device('AIR-ONLY', 'chosen.game', output)
            def afc_pull(command, **kwargs):
                session = Path(command[-1])/'Diagnostics/session1'
                session.mkdir(parents=True)
                (session/'session.json').write_text('{"pid":7}')
            with patch.object(collector.subprocess, 'run', side_effect=afc_pull):
                try:
                    device.diagnostics(transport='house-arrest', pymobiledevice3='/chosen/pymobiledevice3')
                except ValueError as error:
                    self.fail('Valid AFC directory shape must be normalized: '+str(error))
            self.assertTrue((output/'diagnostics/session1/session.json').is_file(),
                            'AFC basename must be normalized to the parser directory')
            # The Mac's default APFS volume is case-insensitive: inspect the
            # actual entry spelling instead of testing a case-only alias.
            self.assertIn('diagnostics', [p.name for p in output.iterdir()])
            self.assertNotIn('Diagnostics', [p.name for p in output.iterdir()])
            for name in ('diagnostics', 'Diagnostics'):
                with self.subTest(existing=name), tempfile.TemporaryDirectory() as other:
                    device.output = Path(other)
                    existing = device.output/name
                    existing.mkdir()
                    marker = existing/'retained'
                    marker.write_text('prior evidence')
                    with patch.object(collector.subprocess, 'run') as run:
                        with self.assertRaises(ValueError):
                            device.diagnostics(transport='house-arrest', pymobiledevice3='/chosen/pymobiledevice3')
                        run.assert_not_called()
                    self.assertEqual(marker.read_text(), 'prior evidence')


class Lifecycle(unittest.TestCase):
    def run_collectors(self, cpu, graphics, **kw):
        return collector.run_collectors([sys.executable, '-c', cpu],
            [sys.executable, '-c', graphics], self.folder, .2, grace=.2, **kw)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='rf-perf-')
        self.folder = Path(self.temp.name)
        self.outsider = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(15)'])

    def tearDown(self):
        self.assertIsNone(self.outsider.poll())
        self.outsider.terminate()
        self.outsider.wait(timeout=2)
        self.temp.cleanup()

    def assert_clean(self):
        receipt = json.loads((self.folder/'collectors.json').read_text())
        self.assertTrue(receipt['all_reaped'])
        for pid in receipt['pids']:
            result = subprocess.run(['ps', '-p', str(pid), '-o', 'stat='], capture_output=True, text=True)
            self.assertFalse(result.stdout.strip())

    def test_cpu_hang_reaps_both(self):
        with self.assertRaises(TimeoutError):
            self.run_collectors('import time; time.sleep(10)', 'import time; time.sleep(10)')
        self.assert_clean()

    def test_normal_completion_stops_graphics(self):
        self.run_collectors('import time; time.sleep(.23)', 'import time; time.sleep(10)')
        self.assert_clean()

    def test_cpu_only_completion_creates_and_reaps_one_collector(self):
        try:
            collector.run_collectors([sys.executable, '-c', 'import time; time.sleep(.23)'],
                None, self.folder, .2, grace=.2)
        except (TypeError, ValueError):
            self.fail('CPU-only capture must not spawn a graphics collector')
        self.assert_clean()
        receipt=json.loads((self.folder/'collectors.json').read_text())
        self.assertEqual(len(receipt['pids']), 1)

    def test_cpu_only_hang_still_has_a_deadline(self):
        try:
            with self.assertRaises(TimeoutError):
                collector.run_collectors([sys.executable, '-c', 'import time; time.sleep(10)'],
                    None, self.folder, .2, grace=.2)
        except (TypeError, ValueError):
            self.fail('CPU-only capture must retain timeout and cleanup')
        self.assert_clean()

    def test_second_spawn_failure_reaps_first(self):
        with self.assertRaises(FileNotFoundError):
            collector.run_collectors([sys.executable, '-c', 'import time; time.sleep(10)'],
                ['/nonexistent/refrozen-collector'], self.folder, .2, grace=.2)
        self.assert_clean()

    def test_invalid_direct_deadline_rejected_before_spawn(self):
        for seconds, grace in [(-1, 1), (math.nan, 1), (1, math.inf), (1, -1), (1201, 1)]:
            with self.subTest(seconds=seconds, grace=grace), self.assertRaises(ValueError):
                collector.run_collectors(['false'], ['false'], self.folder, seconds, grace=grace)


    def test_graphics_early_exit_is_failure_even_zero(self):
        with self.assertRaises(RuntimeError):
            self.run_collectors('import time; time.sleep(10)', 'pass')
        self.assert_clean()

    def test_cancel_reaps_both(self):
        def cancel():
            raise KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):
            self.run_collectors('import time; time.sleep(10)', 'import time; time.sleep(10)', poll=cancel)
        self.assert_clean()

    def test_copy_failure_does_not_publish_success(self):
        def fail_copy():
            raise OSError('device disconnected during diagnostics copy')
        with self.assertRaises(OSError):
            collector.finish_capture(self.folder, fail_copy, lambda: {'fake': 'must not publish'})
        self.assertFalse((self.folder/'summary.json').exists())
        self.assertEqual(json.loads((self.folder/'result.json').read_text())['status'], 'failed')


class CommandLine(unittest.TestCase):
    def test_cpu_only_cli_retains_complete_samples_and_selected_transport(self):
        self.assert_capture('off')

    def test_system_graphics_is_opt_in_by_default(self):
        self.assert_capture('off', explicit=False)

    def test_enabled_system_graphics_still_validates_real_samples(self):
        self.assert_capture('on')

    def test_cumulative_cli_is_explicit_and_keeps_gap_metadata(self):
        self.assert_capture('off',cpu_mode='cumulative')

    def assert_capture(self, graphics_mode, explicit=True,cpu_mode='intervals'):
        with tempfile.TemporaryDirectory() as temporary:
            folder=Path(temporary)
            context=folder/'context.json'
            context.write_text(json.dumps(dict(scene='independent fixture',render_size=[800,600],
                display_hz=60,settings={},map_sha256='a'*64,save_sha256='b'*64,installation={})))
            binary=folder/'game';binary.write_bytes(b'fixture')
            output=(folder/'capture').resolve()
            rows=[dict(kind='sample',pid=7,startAbsTime=11,
                timestamp=f'2026-12-04T00:00:0{i}+00:00',cpuUsage=50+i,physFootprint=1234)
                for i in range(6)]
            if cpu_mode=='cumulative':
                for i,row in enumerate(rows):
                    row.update(procAge=(10+i)*1000000000,cpuTotalUser=2000000000+i*500000000,
                               cpuTotalSystem=1000000000)
                rows[2]=dict(kind='missing',pid=7,startAbsTime=11,timestamp=rows[2]['timestamp'])
                rows[3]['cpuUsage']=None
            streams=[];copies=[]
            identity=dict(process=dict(processIdentifier=7))
            class SelectedDevice:
                def __init__(self,udid,bundle,out):
                    if (udid,bundle,out)!=('AIR-ONLY','chosen.game',output):
                        raise AssertionError('Explicit target/output changed')
                def identity(self,label): return identity
                def diagnostics(self,**kwargs):
                    copies.append(kwargs)
                    session=output/'diagnostics/session1';session.mkdir(parents=True)
                    (session/'session.json').write_text(json.dumps(dict(pid=7,session='exact')))
            def capture(cpu,graphics,out,seconds):
                streams.append((cpu,graphics,seconds))
                (out/'process-samples.jsonl').write_text('\n'.join(json.dumps(x) for x in rows)+'\n')
                if graphics_mode == 'on':
                    samples=[dict(XRVideoCardRunTimeStamp=i*1000000,
                        CoreAnimationFramesPerSecond=59, **{'Device Utilization %': 62}) for i in range(6)]
                    (out/'graphics.jsonl').write_text('\n'.join(json.dumps(x) for x in samples)+'\n')
            argv=['collect','--udid','AIR-ONLY','--bundle','chosen.game','--output',str(output),
                  '--seconds','5','--binary',str(binary),'--context',str(context),
                  '--diagnostics-transport','house-arrest',
                  '--pymobiledevice3','/chosen/venv/bin/pymobiledevice3']
            if explicit:
                argv.extend(['--system-graphics',graphics_mode])
            if cpu_mode=='cumulative':
                argv.extend(['--cpu-metric','cumulative'])
            with patch.object(sys,'argv',argv),patch.object(collector,'Device',SelectedDevice), \
                 patch.object(collector,'run_collectors',side_effect=capture), \
                 patch.object(collector,'source_state',return_value={}),redirect_stdout(io.StringIO()):
                try:
                    code=collector.main()
                except SystemExit:
                    self.fail('CLI must support explicit CPU-only and HouseArrest selection')
            self.assertEqual(code,0)
            self.assertEqual(len(streams),1)
            if graphics_mode == 'off':
                self.assertIsNone(streams[0][1])
            else:
                self.assertEqual(streams[0][1],['/chosen/venv/bin/pymobiledevice3',
                    'developer','dvt','graphics','--udid','AIR-ONLY'])
            self.assertEqual(copies,[dict(transport='house-arrest',pymobiledevice3='/chosen/venv/bin/pymobiledevice3')])
            result=json.loads((output/'result.json').read_text())
            report=json.loads((output/'summary.json').read_text())
            self.assertEqual(result['status'],'captured')
            if cpu_mode=='intervals':
                self.assertEqual(report['cpu']['samples'],6)
                self.assertEqual(report['cpu']['median_single_core_percent'],52.5)
            else:
                self.assertEqual(report['cpu']['samples'],5)
                self.assertEqual(report['cpu']['mean_single_core_percent'],50)
                self.assertEqual(report['cpu']['missing_sample_indices'],[2])
                self.assertNotIn('median_single_core_percent',report['cpu'])
            if graphics_mode == 'off':
                self.assertFalse(report['graphics']['available'])
            else:
                self.assertEqual(report['graphics']['samples'],6)
                self.assertEqual(report['graphics']['median_system_display_fps'],59)
            self.assertEqual(report['diagnostics_session']['session'],'exact')
            manifest=json.loads((output/'manifest.json').read_text())
            self.assertEqual(manifest['measurement'],dict(system_graphics=graphics_mode,
                diagnostics_transport='house-arrest',cpu_metric=cpu_mode))


if __name__ == '__main__':
    unittest.main()
