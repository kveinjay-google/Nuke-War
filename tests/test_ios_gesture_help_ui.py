#!/usr/bin/env python3
"""Compile a lightweight UIKit fixture, or run it on an explicit booted simulator.

Default / --compile-only never contacts CoreSimulator. --simulator runs only this
fixture for at most 90 seconds and enforces a measured 24-thread ceiling. It never
boots a simulator, opens Simulator.app, installs the full game or alters game data.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import plistlib
import re
import shutil
import subprocess
import time
import uuid


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--compile-only', action='store_true', help='Syntax-check only; never boot or launch.')
    mode.add_argument('--simulator', help='Explicit UUID of an already booted simulator.')
    parser.add_argument('--out', type=Path, help='Project directory for build products and logs.')
    parser.add_argument('--media-out', type=Path, help='Directory under build/media for screenshots.')
    args = parser.parse_args()
    if args.simulator and not re.fullmatch(r'[0-9A-Fa-f]{8}(?:-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}', args.simulator):
        parser.error('--simulator requires an explicit UUID')
    root = Path(os.environ.get('REFROZEN_ROOT', Path(__file__).resolve().parents[1]))
    source = Path(os.environ.get('REFROZEN_TOUCH_SOURCE', root / 'platform/ios/game'))
    volume = root.resolve()
    library = volume / 'build' / 'media'
    if not volume.is_dir():
        parser.error('Required project directory is unavailable')
    run_id = uuid.uuid4().hex
    out = (args.out or root / 'build/gesture-help-ui' / ('run-' + run_id if args.simulator else 'compile-only')).resolve()
    if not out.is_relative_to(volume):
        parser.error('--out must remain on the project directory')
    out.mkdir(parents=True, exist_ok=True)

    def run(command, timeout=30, check=True):
        try:
            result = subprocess.run(command, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired as error:
            with (out / 'commands.log').open('a') as log:
                log.write(repr(command) + '\nTIMEOUT\n' + str(error) + '\n')
            raise
        with (out / 'commands.log').open('a') as log:
            log.write(repr(command) + '\n' + result.stdout + result.stderr + '\n')
        if check:
            result.check_returncode()
        return result

    sdk = run(['xcrun', '--sdk', 'iphonesimulator', '--show-sdk-path'], timeout=10).stdout.strip()
    compiler = ['xcrun', '--sdk', 'iphonesimulator', 'clang++', '-std=c++20',
                '-fobjc-arc', '-target', 'arm64-apple-ios16.0-simulator', '-isysroot', sdk,
                '-Wall', '-Wextra', '-Werror', '-I' + str(source),
                str(root / 'tests/ios/gesture-help-ui/Harness.mm')]
    if not args.simulator:
        run(compiler + ['-fsyntax-only'])
        print('PASS UIKit fixture compilation only; runtime assertions NOT RUN')
        return 0

    media = (args.media_out or library / '图像/导出图像/reFrozen-iOS/gesture-help-ui' / run_id).resolve()
    if not media.is_relative_to(library):
        parser.error('Screenshots must stay under build/media')
    media.mkdir(parents=True, exist_ok=True)
    device_list = json.loads(run(['xcrun', 'simctl', 'list', 'devices', '--json']).stdout)
    selected = [device for devices in device_list['devices'].values() for device in devices
                if device['udid'].lower() == args.simulator.lower()]
    if len(selected) != 1 or selected[0]['state'] != 'Booted':
        parser.error('The explicit simulator must already be booted; this runner does not boot devices')

    bundle = 'org.refrozen.local.public.gesture-help-uitest'
    app = out / 'GestureHelpUITest.app'
    app.mkdir(exist_ok=True)
    run(compiler + ['-O1', '-framework', 'UIKit', '-framework', 'Foundation',
                    '-framework', 'QuartzCore', '-framework', 'CoreGraphics', '-o', str(app / 'GestureHelpUITest')], timeout=60)
    (app / 'Info.plist').write_bytes(plistlib.dumps(dict(
        CFBundleExecutable='GestureHelpUITest', CFBundleIdentifier=bundle,
        CFBundleName='GestureHelpUITest', CFBundlePackageType='APPL',
        CFBundleVersion='1', MinimumOSVersion='16.0', UIDeviceFamily=[1, 2],
        UISupportedInterfaceOrientations=['UIInterfaceOrientationLandscapeLeft', 'UIInterfaceOrientationLandscapeRight'],
        UIRequiresFullScreen=True, UILaunchScreen={})))
    shutil.copy2(source / 'LauncherArt/gesture-guide-atlas.png', app / 'gesture-guide-atlas.png')
    run(['codesign', '--force', '--sign', '-', str(app)])

    pid = None
    peak = 0
    started = None
    failure = None
    data = {'passed': False, 'run_id': run_id}
    fixture_stopped = False
    try:
        # Only this dedicated test bundle is touched, including cleanup of a
        # leftover copy from a prior interrupted fixture run.
        run(['xcrun', 'simctl', 'terminate', args.simulator, bundle], timeout=15, check=False)
        run(['xcrun', 'simctl', 'install', args.simulator, str(app)])
        container = Path(run(['xcrun', 'simctl', 'get_app_container', args.simulator, bundle, 'data']).stdout.strip())
        started = time.monotonic()
        launch = run(['xcrun', 'simctl', 'launch', args.simulator, bundle, run_id], timeout=15).stdout.strip()
        pid = int(launch.rsplit(':', 1)[1].strip())
        result_file = container / 'Documents' / ('gesture-help-ui-result-' + run_id + '.json')
        while time.monotonic() - started < 90:
            measurement = subprocess.run(['ps', '-M', '-p', str(pid)], capture_output=True, text=True, timeout=3)
            threads = max(0, len(measurement.stdout.splitlines()) - 1)
            peak = max(peak, threads)
            with (out / 'threads.log').open('a') as log:
                log.write(f'{time.monotonic() - started:.3f}s threads={threads}\n')
            if threads > 24:
                raise RuntimeError(f'fixture thread ceiling exceeded: {threads} > 24')
            if result_file.exists():
                data = json.loads(result_file.read_text())
                if data.get('run_id') != run_id:
                    raise RuntimeError('Fixture result has a stale run identifier')
                if not data.get('passed'):
                    raise AssertionError(data.get('failure', 'UIKit assertions failed'))
                if data.get('page_layouts') != 288 or data.get('topics') != 12 or len(data.get('screenshots', [])) != 2:
                    raise AssertionError('UIKit fixture did not finish every required page/layout and capture')
                captures = []
                for filename in data['screenshots']:
                    if Path(filename).name != filename or not filename.startswith(run_id + '-'):
                        raise RuntimeError('Unexpected fixture screenshot filename')
                    original = container / 'Documents' / filename
                    destination = media / filename
                    shutil.copy2(original, destination)
                    digest = hashlib.sha256(original.read_bytes()).hexdigest()
                    if hashlib.sha256(destination.read_bytes()).hexdigest() != digest:
                        raise RuntimeError('Screenshot copy hash mismatch')
                    captures.append({'source': str(original), 'path': str(destination), 'sha256': digest})
                data['captures'] = captures
                (media / 'manifest.json').write_text(json.dumps(captures, indent=2) + '\n')
                break
            if measurement.returncode != 0 or threads == 0:
                raise RuntimeError('Fixture exited before writing a result')
            time.sleep(.1)
        else:
            raise TimeoutError('UIKit fixture exceeded its 90-second runtime limit')
    except Exception as error:
        failure = f'{type(error).__name__}: {error}'
        data['passed'] = False
        data['failure'] = failure
    finally:
        # Never shut down the simulator or terminate another app/service.
        stopped = run(['xcrun', 'simctl', 'terminate', args.simulator, bundle], timeout=15, check=False)
        if pid is not None:
            deadline = time.monotonic() + 3
            while time.monotonic() < deadline:
                state = subprocess.run(['ps', '-p', str(pid), '-o', 'comm='], capture_output=True, text=True, timeout=3)
                if state.returncode != 0 or Path(state.stdout.strip()).name != 'GestureHelpUITest':
                    fixture_stopped = True
                    break
                time.sleep(.1)
        else:
            fixture_stopped = stopped.returncode == 0 or 'not running' in stopped.stderr.lower() or 'No such process' in stopped.stderr
        if not fixture_stopped:
            data['passed'] = False
            data['cleanup_failure'] = 'Fixture process did not confirm stopped after targeted termination'
        data.update(simulator=args.simulator, peak_threads=peak, thread_ceiling=24,
                    elapsed_seconds=round(time.monotonic() - started, 3) if started else 0,
                    fixture_stopped=fixture_stopped, build_logs=str(out), media_directory=str(media))
        (out / 'result.json').write_text(json.dumps(data, indent=2) + '\n')
    print(json.dumps(data, indent=2))
    return 0 if data.get('passed') and fixture_stopped and not failure else 1


if __name__ == '__main__':
    raise SystemExit(main())
