#!/usr/bin/env python3
"""Build/run a simulator-only XCTest driver for the copied-text UIKit fixture."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('mode', choices=['build', 'test'])
parser.add_argument('--simulator', required=True)
parser.add_argument('--out', required=True, type=Path)
parser.add_argument('--chat', action='store_true')
parser.add_argument('--chat-edge-cases', action='store_true')
parser.add_argument('--palette', action='store_true')
args = parser.parse_args()
out = args.out.resolve()
out.mkdir(parents=True, exist_ok=True)
devices = json.loads(subprocess.check_output(
    ['xcrun', 'simctl', 'list', 'devices', 'available', '-j'], text=True, timeout=15))
assert any(d['udid'] == args.simulator for ds in devices['devices'].values() for d in ds), 'explicit simulator required'

def bounded(command, name, seconds):
    with (out / (name + '.log')).open('w') as log:
        result = subprocess.run([sys.executable, '-I', str(ROOT / 'scripts/ios/run_bounded.py'),
                                 '--seconds', str(seconds), '--threads', '128', *command],
                                stdout=log, stderr=subprocess.STDOUT, timeout=seconds + 15)
    if result.returncode:
        print((out / (name + '.log')).read_text())
    result.check_returncode()

destination = 'platform=iOS Simulator,id=' + args.simulator
if args.mode == 'build':
    # JSON is a YAML subset; absolute source path avoids generated-project drift.
    spec = dict(name='NativeTextActions', options=dict(deploymentTarget=dict(iOS='16.0')),
                settings=dict(base=dict(SWIFT_VERSION='5.0', SDKROOT='iphonesimulator',
                                        ARCHS='arm64', ONLY_ACTIVE_ARCH=True, CODE_SIGNING_ALLOWED=False)),
                targets=dict(NativeTextActions=dict(type='bundle.ui-testing', platform='iOS',
                    sources=[str(ROOT / 'tests/ios/touch-text-ui')],
                    settings=dict(base=dict(PRODUCT_BUNDLE_IDENTIFIER='org.refrozen.local.textactions',
                         GENERATE_INFOPLIST_FILE=True, TEST_TARGET_NAME='', TEST_HOST='')))),
                schemes=dict(NativeTextActions=dict(build=dict(targets=dict(NativeTextActions=['test'])),
                    test=dict(targets=[dict(name='NativeTextActions', parallelizable=False)]))))
    (out / 'project.json').write_text(json.dumps(spec, indent=2))
    subprocess.run(['xcodegen', 'generate', '--spec', str(out / 'project.json'),
                    '--project', str(out)], check=True, timeout=20)
    bounded(['xcodebuild', 'build-for-testing', '-project', str(out / 'NativeTextActions.xcodeproj'),
             '-scheme', 'NativeTextActions', '-destination', destination, '-destination-timeout', '20',
             '-derivedDataPath', str(out / 'DerivedData'), '-jobs', '2', 'CODE_SIGNING_ALLOWED=NO'], 'build', 240)
    runs = list((out / 'DerivedData/Build/Products').glob('*.xctestrun'))
    assert len(runs) == 1, runs
    (out / 'runner-path.txt').write_text(str(runs[0]))
else:
    result = out / ('result-' + str(time.time_ns()) + '.xcresult')
    try:
        bounded(['xcodebuild', 'test-without-building', '-xctestrun', (out / 'runner-path.txt').read_text(),
                 '-destination', destination, '-destination-timeout', '20', '-parallel-testing-enabled', 'NO',
                 '-maximum-concurrent-test-simulator-destinations', '1', '-maximum-parallel-testing-workers', '1',
                 '-only-testing:NativeTextActions/'+('PaletteGestureTests' if args.palette else 'ChatEdgeTests/testBoundsGuardsAndRejectedByte' if args.chat_edge_cases else 'ChatPromptTests' if args.chat else 'TextPromptTests'),
                 '-test-timeouts-enabled', 'YES', '-default-test-execution-time-allowance', '90',
                 '-resultBundlePath', str(result), '-jobs', '2'], 'test', 150)
    finally:
        (out / 'latest-result.txt').write_text(str(result))
        subprocess.run(['xcrun', 'simctl', 'terminate', args.simulator,
                        'org.refrozen.local.textactions.xctrunner'], capture_output=True, timeout=15)
        if result.exists():
            summary = subprocess.run(['xcrun', 'xcresulttool', 'get', 'test-results', 'summary',
                                      '--path', str(result)], capture_output=True, text=True, timeout=25)
            result.with_suffix('.summary.json').write_text(summary.stdout)
            attachments = result.with_suffix('.attachments')
            exported = subprocess.run(['xcrun', 'xcresulttool', 'export', 'attachments', '--path', str(result),
                                       '--output-path', str(attachments)], capture_output=True, text=True, timeout=25)
            result.with_suffix('.attachments.log').write_text(exported.stdout + exported.stderr)

    # xcodebuild can exit0 when a stale/invalid selector executes zero tests.
    # Require one actual XCTest case, not just the process exit status.
    record=json.loads(result.with_suffix('.summary.json').read_text())
    assert record.get('totalTestCount')==1 and record.get('passedTests')==1 and record.get('failedTests')==0, record
