#!/usr/bin/env python3
"""Run bounded UIKit player actions against the existing Air game process.

Input is a JSON array of button/tap/wait/capture operations. This runner cannot
launch a new game, write guest memory, or manufacture match results. Attachments
must be reviewed; XCTest success proves delivery, not game completion.
"""
import argparse
import json
import math
from pathlib import Path
import plistlib
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]


def validate(steps):
    if not isinstance(steps, list) or not 1 <= len(steps) <= 128:
        raise ValueError('Expected 1..128 player operations')
    total = 0.0
    for step in steps:
        kind = step.get('kind')
        if kind in ('tap', 'hold', 'drag'):
            if any(type(step.get(k)) not in (int, float) or
                   not math.isfinite(step[k]) or not 0 <= step[k] <= 1
                   for k in ('x', 'y')):
                raise ValueError('Tap coordinates must be finite normalized values')
            if kind in ('hold', 'drag'):
                n = step.get('seconds')
                if type(n) not in (int, float) or not math.isfinite(n) or not .1 <= n <= 3:
                    raise ValueError('Touch duration must be .1..3 seconds')
                total += n
            if kind == 'drag' and any(type(step.get(k)) not in (int, float) or
                    not math.isfinite(step[k]) or not 0 <= step[k] <= 1
                    for k in ('toX', 'toY')):
                raise ValueError('Drag destination must be finite normalized values')
            if kind == 'drag':
                hold = step.get('holdSeconds', 0)
                if type(hold) not in (int, float) or not math.isfinite(hold) or not 0 <= hold <= 3:
                    raise ValueError('Drag-end hold must be finite 0..3 seconds')
                total += hold
        elif kind == 'input':
            text = step.get('text')
            if not isinstance(text, str) or not 1 <= len(text) <= 100 or any(ord(c) < 32 for c in text):
                raise ValueError('Native game text must be 1..100 characters without controls')
        elif kind == 'wait':
            n = step.get('seconds')
            if type(n) not in (int, float) or not math.isfinite(n) or not 0 <= n <= 20:
                raise ValueError('Each wait must be 0..20 seconds')
            total += n
        elif kind in ('button', 'capture'):
            key = 'id' if kind == 'button' else 'name'
            if not isinstance(step.get(key), str) or not step[key] or len(step[key]) > 100:
                raise ValueError('Missing/bounded operation label')
        else:
            raise ValueError('Unsupported normal-player operation')
    if total > 240:
        raise ValueError('Total requested observation exceeds 240 seconds')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sequence', type=Path)
    parser.add_argument('--device-udid', '--device', dest='device', required=True, help='Explicit authorized target UDID')
    parser.add_argument('--xctestrun', type=Path, help='Explicit build-for-testing configuration')
    parser.add_argument('--result', required=True, type=Path)
    args = parser.parse_args()
    steps = json.loads(args.sequence.read_text())
    validate(steps)
    result = args.result.resolve()
    if result.exists():
        parser.error('Result already exists; preserve the prior evidence')
    products = ROOT / 'build/ios-game-acceptance/DerivedData/Build/Products'
    source = args.xctestrun.resolve() if args.xctestrun else products / 'ReFrozenGameAcceptance_iphoneos26.5-arm64.xctestrun'
    config = plistlib.loads(source.read_bytes())
    config['ReFrozenGameAcceptance'].setdefault('EnvironmentVariables', {})[
        'RF_GAME_TOUCH_STEPS'] = json.dumps(steps)
    run = products / (result.stem + '.xctestrun')
    if run.exists():
        parser.error('Sequence run configuration already exists')
    run.write_bytes(plistlib.dumps(config))
    result.parent.mkdir(parents=True, exist_ok=True)
    result.with_suffix('.steps.json').write_text(json.dumps(steps, indent=2) + '\n')
    command = [sys.executable, '-I', str(ROOT / 'scripts/ios/run_bounded.py'),
               '--seconds', '360', '--threads', '128', 'xcodebuild',
               'test-without-building', '-xctestrun', str(run),
               '-destination', f'platform=iOS,id={args.device},arch=arm64',
               '-destination-timeout', '30', '-parallel-testing-enabled', 'NO',
               '-maximum-concurrent-test-device-destinations', '1',
               '-maximum-parallel-testing-workers', '1',
               '-only-testing:ReFrozenGameAcceptance/TouchHeroAcceptanceTests/test21NativePlayerSequence',
               '-resultBundlePath', str(result)]
    with result.with_suffix('.log').open('w') as log:
        status = subprocess.run(command, cwd=ROOT, stdout=log,
                                stderr=subprocess.STDOUT, timeout=380).returncode
    print(f'Player input runner exit={status}; review {result}')
    return status


if __name__ == '__main__':
    sys.exit(main())
