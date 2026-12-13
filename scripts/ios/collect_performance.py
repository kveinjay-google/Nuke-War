#!/usr/bin/env python3
"""Read-only DVT capture of an explicitly selected, already running iOS game.

Never launches/unlocks an app or changes display/thermal policy. System display
FPS and device GPU utilization are labelled separately from game Present calls.
No GPU execution time or main-thread active time is inferred from utilization.
"""
import argparse
from contextlib import ExitStack
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import statistics
import subprocess
import time

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('bounded', Path(__file__).with_name('run_bounded.py'))
bounded = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bounded)


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False)+'\n')


def sha256(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def finite(value, low=0, high=math.inf):
    if type(value) not in (float, int) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError('Missing/nonfinite/out-of-range numeric sample')
    return value


def intervals(values):
    if not values:
        raise ValueError('No raw frame intervals')
    for value in values:
        if finite(value) <= 0:
            raise ValueError('Frame intervals must be positive')
    ordered = sorted(values)
    return dict(interval_count=len(values), duration_ms=sum(values),
                interval_throughput_fps=1000*len(values)/sum(values),
                median_ms=statistics.median(values),
                p95_ms=ordered[math.ceil(.95*len(values))-1],
                p99_ms=ordered[math.ceil(.99*len(values))-1],
                gt33_3_ms=sum(v > 100/3 for v in values),
                gt50_ms=sum(v > 50 for v in values),
                gt100_ms=sum(v > 100 for v in values))


def json_lines(path):
    # Malformed lines are failures, not silently dropped samples.
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    if not rows or any(not isinstance(row, dict) for row in rows):
        raise ValueError(f'{path}: empty/invalid samples')
    return rows


def check_span(times, seconds):
    if len(times) < 2 or any(not math.isfinite(t) for t in times):
        raise ValueError('Missing sample window')
    if any(not 0 < b-a <= 2.5 for a, b in zip(times, times[1:])):
        raise ValueError('Repeated, restarted, or missing sample window')
    if times[-1]-times[0] < max(seconds-2.5, seconds*.7):
        raise ValueError('Incomplete sample coverage')


def cpu_summary(rows, pid, start, seconds):
    if any(row.get('kind', 'sample') != 'sample' for row in rows):
        raise ValueError('Missing CPU sample; retained gaps cannot become an average')
    if any(row.get('pid') != pid or row.get('startAbsTime') != start for row in rows):
        raise ValueError('Process changed during CPU capture')
    times = [datetime.fromisoformat(row['timestamp']).timestamp() for row in rows]
    check_span(times, seconds)
    cpu = [finite(row['cpuUsage']) for row in rows]
    footprint = [finite(row['physFootprint']) for row in rows]
    return dict(samples=len(rows), span_seconds=times[-1]-times[0],
                median_single_core_percent=statistics.median(cpu),
                max_single_core_percent=max(cpu), max_phys_footprint_bytes=max(footprint),
                main_thread_active_ms=None, main_thread_blocked_ms=None,
                unavailable='Use a time-profiler trace for main-thread active/blocked time; process CPU is not that metric.')


def cumulative_cpu_summary(rows, pid, start, seconds):
    """Mean CPU from device nanosecond counters, retaining transport gaps.

    This is a separate metric from the strict instantaneous sample summary.
    Internal missing responses do not erase CPU time already accumulated by
    the process. Both measured boundaries must nevertheless be present.
    """
    if not rows or any(row.get('kind') not in ('sample', 'missing') for row in rows):
        raise ValueError('Invalid cumulative CPU sample kind/window')
    if rows[0]['kind'] != 'sample' or rows[-1]['kind'] != 'sample':
        raise ValueError('Missing cumulative CPU boundary sample')
    if type(pid) is not int or pid <= 0 or type(start) is not int or start <= 0 or any(
            row.get('pid') != pid or row.get('startAbsTime') != start for row in rows):
        raise ValueError('Process changed during cumulative CPU capture')
    times = [datetime.fromisoformat(row['timestamp']).timestamp() for row in rows]
    check_span(times, seconds)
    missing = [i for i, row in enumerate(rows) if row['kind'] == 'missing']
    observed = [row for row in rows if row['kind'] == 'sample']
    age = [finite(row['procAge']) for row in observed]
    user = [finite(row['cpuTotalUser']) for row in observed]
    system = [finite(row['cpuTotalSystem']) for row in observed]
    if any(b <= a for a, b in zip(age, age[1:])) or any(
            b < a for values in (user, system) for a, b in zip(values, values[1:])):
        raise ValueError('Cumulative CPU counter reset or restarted device clock')
    elapsed = (age[-1]-age[0])/1e9
    if elapsed < max(seconds-2.5, seconds*.7):
        raise ValueError('Incomplete cumulative CPU device window')
    cpu_seconds = ((user[-1]-user[0])+(system[-1]-system[0]))/1e9
    return dict(metric='cumulative-counters', samples=len(observed),
                span_seconds=times[-1]-times[0], missing_sample_indices=missing,
                cpu_seconds=cpu_seconds, device_elapsed_seconds=elapsed,
                mean_single_core_percent=100*cpu_seconds/elapsed,
                max_phys_footprint_bytes=max(finite(row['physFootprint']) for row in observed),
                main_thread_active_ms=None, main_thread_blocked_ms=None,
                unavailable='Cumulative process CPU mean, not instantaneous percentiles or main-thread active/blocked time; memory maximum covers observed samples only.')


def collector_commands(pymobiledevice3, udid, pid, seconds, output):
    # Keep the selected virtualenv (do not resolve its interpreter symlink).
    # The upstream CLI mistakes an absent optional uniqueID for process exit.
    python = str(Path(pymobiledevice3).parent/'python3')
    cpu = [python, '-I', str(Path(__file__).with_name('sample_process.py')),
           '--userspace', '--udid', udid, str(pid), str(seconds),
           str(output/'process-samples.jsonl')]
    graphics = [pymobiledevice3, 'developer', 'dvt', 'graphics', '--udid', udid]
    return cpu, graphics


def graphics_summary(rows, seconds):
    if rows is None:
        return dict(available=False, samples=0, span_seconds=None,
                    median_system_display_fps=None, median_device_gpu_percent=None,
                    gpu_execution_ms=None, displayed_frame_p99_ms=None,
                    scope='System graphics stream explicitly disabled; use actual drawable feedback for game presentation timing.')
    times = [finite(row['XRVideoCardRunTimeStamp'])/1e6 for row in rows]
    check_span(times, seconds)
    fps = [finite(row['CoreAnimationFramesPerSecond']) for row in rows]
    gpu = [finite(row['Device Utilization %'], 0, 100) for row in rows]
    return dict(samples=len(rows), span_seconds=times[-1]-times[0],
                median_system_display_fps=statistics.median(fps),
                median_device_gpu_percent=statistics.median(gpu),
                scope='System CoreAnimation display FPS and device-wide GPU utilization; not per-app GPU milliseconds.',
                gpu_execution_ms=None, displayed_frame_p99_ms=None)


def run_collectors(cpu_command, graphics_command, output, seconds, grace=10, poll=lambda: None):
    """Bound both owned sessions on success, spawn failure, timeout and cancellation."""
    if not 0 < finite(seconds, 0, 1200) or not 0 <= finite(grace, 0, 30):
        raise ValueError('Capture deadline must be bounded')
    children = []
    start = time.monotonic()
    try:
        with ExitStack() as stack:
            commands = [('cpu', cpu_command)]
            if graphics_command is not None:
                commands.append(('graphics', graphics_command))
            for label, command in commands:
                stdout = stack.enter_context((output/(label+'.jsonl')).open('w'))
                stderr = stack.enter_context((output/(label+'.stderr.log')).open('w'))
                child = subprocess.Popen(command, stdout=stdout, stderr=stderr, start_new_session=True)
                children.append(child)
            cpu = children[0]
            graphics = children[1] if graphics_command is not None else None
            try:
                while True:
                    poll()
                    if graphics is not None and graphics.poll() is not None:
                        raise RuntimeError('Graphics collector exited before capture ended')
                    if cpu.poll() is not None:
                        if cpu.returncode != 0:
                            raise RuntimeError(f'CPU collector exit={cpu.returncode}')
                        if time.monotonic()-start < seconds-.1:
                            raise RuntimeError('CPU collector exited before requested window')
                        break
                    if time.monotonic()-start > seconds+grace:
                        raise TimeoutError('CPU collector exceeded capture deadline')
                    time.sleep(.05)
            finally:
                # Files remain open until every writer has been reaped.
                for child in children:
                    bounded.cleanup(child, {child.pid})
    finally:
        # Also covers a failure while spawning the second collector.
        for child in children:
            if child.poll() is None:
                bounded.cleanup(child, {child.pid})
        write_json(output/'collectors.json', dict(pids=[c.pid for c in children],
            exit_codes=[c.returncode for c in children], all_reaped=all(c.poll() is not None for c in children),
            elapsed_seconds=time.monotonic()-start))


def finish_capture(output, copy_diagnostics, summarize):
    try:
        copy_diagnostics()
        report = summarize()
        write_json(output/'summary.json', report)
        write_json(output/'result.json', dict(status='captured', exit_code=0))
        return report
    except BaseException as error:
        write_json(output/'result.json', dict(status='failed', error=str(error), exit_code=1))
        raise


class Device:
    def __init__(self, udid, bundle, output):
        self.udid, self.bundle, self.output = udid, bundle, output

    def run(self, name, *arguments):
        path = self.output/(name+'.json')
        command = ['xcrun', 'devicectl', 'device', *arguments, '--device', self.udid,
                   '--quiet', '--timeout', '25', '--json-output', str(path)]
        with (self.output/(name+'.log')).open('w') as log:
            subprocess.run(command, stdout=log, stderr=log, check=True, timeout=30)
        value = json.loads(path.read_text())
        if value.get('info', {}).get('outcome') != 'success':
            raise RuntimeError(name+': devicectl did not return success')
        return value['result']

    def identity(self, label):
        apps = self.run(label+'-apps', 'info', 'apps')['apps']
        app = [a for a in apps if a.get('bundleIdentifier') == self.bundle]
        if len(app) != 1:
            raise ValueError('Expected one explicitly selected installed app')
        processes = self.run(label+'-processes', 'info', 'processes')['runningProcesses']
        matches = [p for p in processes if p.get('executable', '').startswith(app[0]['url'])]
        if len(matches) != 1:
            raise ValueError('Expected one running process from the selected installed bundle')
        files = self.run(label+'-container', 'info', 'files', '--domain-type', 'appDataContainer',
                         '--domain-identifier', self.bundle, '--no-recurse')
        return dict(app=app[0], process=matches[0], container=files['domainIdentifier'])

    def diagnostics(self, transport='coredevice', pymobiledevice3=None):
        if transport == 'house-arrest':
            if not pymobiledevice3:
                raise ValueError('Explicit pymobiledevice3 executable required')
            incoming, destination = self.output/'Diagnostics', self.output/'diagnostics'
            if incoming.exists() or destination.exists():
                raise ValueError('Diagnostics destination already exists; retain prior evidence')
            # AFC pull appends the source basename. Normalize it once so every
            # parser consumes the same layout as the CoreDevice transport.
            command = [pymobiledevice3, 'apps', 'pull', '--udid', self.udid,
                       self.bundle, 'Library/Application Support/Diagnostics',
                       str(self.output)]
            with (self.output/'diagnostics-house-arrest.log').open('w') as log:
                subprocess.run(command, stdout=log, stderr=log, check=True, timeout=30)
            if not incoming.is_dir() or incoming.is_symlink():
                raise ValueError('HouseArrest did not produce the expected Diagnostics directory')
            incoming.rename(destination)
            return
        if transport != 'coredevice':
            raise ValueError('Unknown diagnostics transport')
        self.run('diagnostics-copy', 'copy', 'from', '--domain-type', 'appDataContainer',
                 '--domain-identifier', self.bundle, '--source', 'Library/Application Support/Diagnostics',
                 '--destination', str(self.output/'diagnostics'))


def source_state():
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=ROOT, timeout=10)
    # Content hash, not just the filenames of dirty files. Include untracked sources.
    digest = hashlib.sha256(git('diff', 'HEAD', '--binary'))
    untracked = git('ls-files', '--others', '--exclude-standard', '-z').split(b'\0')
    for name in sorted(n for n in untracked if n):
        path = ROOT/name.decode()
        digest.update(name)
        if path.is_file():
            digest.update(bytes.fromhex(sha256(path)))
    return dict(head=git('rev-parse', 'HEAD').decode().strip(),
                branch=git('branch', '--show-current').decode().strip(),
                dirty_sha256=digest.hexdigest(), status=git('status', '--short').decode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--udid', required=True)
    parser.add_argument('--bundle', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--seconds', type=float, required=True)
    parser.add_argument('--pymobiledevice3', default='pymobiledevice3')
    parser.add_argument('--system-graphics', choices=('off', 'on'), default='off',
                        help='Optional device-wide stream; default off avoids concurrent DVT stream interference.')
    parser.add_argument('--diagnostics-transport', choices=('coredevice', 'house-arrest'), default='coredevice')
    parser.add_argument('--cpu-metric', choices=('intervals', 'cumulative'), default='intervals',
                        help='Cumulative uses device CPU-time deltas and reports internal missing responses explicitly.')
    parser.add_argument('--binary', type=Path, required=True, help='Exact installed local build; hash is local provenance, not a device readback.')
    parser.add_argument('--context', type=Path, required=True, help='Scene/render size/Hz/settings/save/map/installation provenance JSON.')
    args = parser.parse_args()
    if not math.isfinite(args.seconds) or not 5 <= args.seconds <= 1200:
        parser.error('Choose a bounded 5..1200 second capture')
    args.output = args.output.resolve()
    if args.output.exists():
        parser.error('Output already exists; retain prior evidence')
    context = json.loads(args.context.read_text())
    for key in ('scene', 'render_size', 'display_hz', 'settings', 'map_sha256', 'save_sha256', 'installation'):
        if key not in context:
            parser.error('Missing context field: '+key)
    args.output.mkdir(parents=True)
    device = Device(args.udid, args.bundle, args.output)
    try:
        initial = device.identity('before')
        pid = initial['process']['processIdentifier']
        manifest = dict(schema=1, udid=args.udid, bundle=args.bundle, identity=initial,
                        start_utc=datetime.now(timezone.utc).isoformat(), seconds=args.seconds,
                        source=source_state(), binary=str(args.binary.resolve()),
                        local_binary_sha256=sha256(args.binary), context=context,
                        measurement=dict(system_graphics=args.system_graphics,
                                         diagnostics_transport=args.diagnostics_transport,
                                         cpu_metric=args.cpu_metric))
        write_json(args.output/'manifest.json', manifest)
        cpu, graphics = collector_commands(args.pymobiledevice3, args.udid, pid,
                                            args.seconds, args.output)
        run_collectors(cpu, graphics if args.system_graphics == 'on' else None,
                       args.output, args.seconds)

        def summarize():
            final = device.identity('after')
            if final != initial:
                raise ValueError('Installed app/process/container identity changed')
            rows = json_lines(args.output/'process-samples.jsonl')
            graphics = json_lines(args.output/'graphics.jsonl') if args.system_graphics == 'on' else None
            summarize_cpu = cumulative_cpu_summary if args.cpu_metric == 'cumulative' else cpu_summary
            report = dict(cpu=summarize_cpu(rows, pid, rows[0]['startAbsTime'], args.seconds),
                          graphics=graphics_summary(graphics, args.seconds),
                          session_display_history=[], temperature_celsius=None, watts=None,
                          thermal_window_verified=False,
                          thermal_scope='Retained session history, not time-aligned to capture; do not use for causal thermal comparisons.')
            # Only use the session belonging to this observed PID. Other retained
            # sessions are historical, not evidence about this capture.
            for metadata in (args.output/'diagnostics').glob('session*/session.json'):
                data = json.loads(metadata.read_text())
                if data.get('pid') == pid:
                    report['diagnostics_session'] = data
                    for part in sorted(metadata.parent.glob('part*.log')):
                        for line in part.read_text(errors='replace').splitlines():
                            if 'ios-display-sample:' in line or 'diagnostics-memory:' in line:
                                report['session_display_history'].append(dict(part=part.name, raw=line))
            if 'diagnostics_session' not in report:
                raise ValueError('No diagnostics session for the observed process')
            return report
        report = finish_capture(args.output,
            lambda: device.diagnostics(transport=args.diagnostics_transport,
                                       pymobiledevice3=args.pymobiledevice3), summarize)
        print(json.dumps(report, indent=2, allow_nan=False))
        return 0
    except BaseException as error:
        write_json(args.output/'result.json', dict(status='failed', error=str(error), exit_code=1))
        print('Capture failed: '+str(error))
        return 130 if isinstance(error, KeyboardInterrupt) else 1


if __name__ == '__main__':
    raise SystemExit(main())
