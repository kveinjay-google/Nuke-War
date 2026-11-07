#!/usr/bin/env python3
"""Run one installed Air XCTest over DVT; never install or retry automatically.

Use the Python environment containing pymobiledevice3. Keep iphone-use in human
mode and other XCTest runners stopped. This is an alternative transport, not an
authorization bypass. Bound the complete command externally, for example:
 python3 -I scripts/ios/run_bounded.py --seconds 150 --threads 32 \
   /path/to/pymobiledevice3/python scripts/ios/run_dvt_acceptance.py \
   --device-udid "$DEVICE_ID" --output build/air-camera-unique --timeout 120
A passing XCTest only establishes its assertions; screenshot review and normal
match acceptance remain separate. Timeout must never be treated as success.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

RUNNER = 'org.refrozen.local.kevin.gameacceptance.xctrunner'
GAME = 'org.refrozen.local.kevin.game'
CAMERA = 'TouchLayoutAcceptanceTests/testCameraGesturesAndRealSelection'


class AttachmentStore:
    """Save inline image payloads; delayed device paths are never host paths."""
    def __init__(self, directory):
        self.directory = directory
        self.rows = []

    def record(self, test_class, method, activity):
        for attachment in activity.attachments:
            row = dict(test=f'{test_class}/{method}', activity=activity.title,
                       name=attachment.name, uti=attachment.uniformTypeIdentifier)
            payload = attachment.data
            extension = None
            if isinstance(payload, bytes):
                if payload.startswith(b'\x89PNG\r\n\x1a\n'):
                    extension = 'png'
                elif payload.startswith(b'\xff\xd8\xff'):
                    extension = 'jpg'
            row['status'] = ('payload_unavailable' if payload is None else
                             'saved' if extension else 'unsupported_payload')
            self.directory.mkdir(parents=True, exist_ok=True)
            if extension:
                filename = f'{len(self.rows):04d}.{extension}'
                (self.directory / filename).write_bytes(payload)
                row.update(file=filename, bytes=len(payload),
                           sha256=hashlib.sha256(payload).hexdigest())
            self.rows.append(row)
            (self.directory / 'index.json').write_text(
                json.dumps(self.rows, indent=2) + '\n')


def classify(events, selected, cli_exit):
    finished = re.findall(r'^\[case\]\s+finish\s+' + re.escape(selected) +
                          r'\s+status=(\S+)', events, flags=re.MULTILINE)
    failure = bool(re.search(r'^\[case\]\s+FAIL\s+', events, re.MULTILINE))
    plan_finished = '[plan] finish' in events.splitlines()
    status = 'INCOMPLETE'
    if failure or any(value.lower() not in ('success', 'passed') for value in finished):
        status = 'FAIL'
    elif cli_exit == 0 and len(finished) == 1 and plan_finished:
        status = 'PASS'
    return dict(status=status, selected_test=selected, cli_exit=cli_exit,
                case_finishes=finished, plan_finished=plan_finished,
                assertions_only=True, gameplay_accepted=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', default=CAMERA)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--timeout', type=int, default=120)
    parser.add_argument('--device-udid', required=True, help='Explicit authorized target UDID')
    args = parser.parse_args()
    if not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*/test[A-Za-z_0-9]+', args.test):
        parser.error('Exactly one Class/testMethod is required')
    if not 15 <= args.timeout <= 300:
        parser.error('Timeout must be 15..300 seconds; also use external watchdog')
    events = Path(str(args.output) + '.events.log')
    summary = Path(str(args.output) + '.summary.json')
    attachments = Path(str(args.output) + '.attachments')
    if events.exists() or summary.exists() or attachments.exists():
        parser.error('Output exists; use a fresh name to retain prior evidence')
    events.parent.mkdir(parents=True, exist_ok=True)
    # Lazy imports let the evidence classifier run on a host without device tools.
    from pymobiledevice3.services.dvt.testmanaged.xcuitest import TestConfig
    from pymobiledevice3.services.dvt.testmanaged.dtx_services import XCUITestListener
    from pymobiledevice3.__main__ import main as device_main
    original = TestConfig.create_for
    original_activity = XCUITestListener.test_case_did_finish_activity
    store = AttachmentStore(attachments)

    async def finished_activity(self, test_class, method, activity):
        store.record(test_class, method, activity)
        await original_activity(self, test_class, method, activity)

    async def selected(provider, runner_bundle_id, target_bundle_id=None):
        cfg = await original(provider, runner_bundle_id, GAME)
        cfg.tests_to_run = [args.test]
        return cfg

    TestConfig.create_for = staticmethod(selected)
    XCUITestListener.test_case_did_finish_activity = finished_activity
    old_argv = sys.argv
    code = 0
    try:
        sys.argv = ['pymobiledevice3', 'developer', 'dvt', 'xcuitest', '--udid', args.device_udid,
                    '--target-bundle-id', GAME, '--timeout', str(args.timeout),
                    '--output-log', str(events), RUNNER]
        try:
            device_main()
        except SystemExit as exc:
            code = exc.code if isinstance(exc.code, int) else 1
        except Exception as exc:
            print(f'DVT failed: {type(exc).__name__}: {exc}', file=sys.stderr)
            code = 1
    finally:
        TestConfig.create_for = staticmethod(original)
        XCUITestListener.test_case_did_finish_activity = original_activity
        sys.argv = old_argv
    result = classify(events.read_text() if events.exists() else '', args.test, code)
    result.update(device_udid=args.device_udid, runner_bundle_id=RUNNER, target_bundle_id=GAME)
    result.update(attachments=store.rows, attachment_directory=str(attachments))
    summary.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
    return 0 if result['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
