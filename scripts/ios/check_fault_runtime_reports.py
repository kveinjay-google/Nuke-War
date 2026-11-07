#!/usr/bin/env python3
"""Read-only acceptance check of all 25 physical-device fixture reports."""
import argparse
import json
from pathlib import Path

MODES = [*range(18), 32, 33, 40, 41, 65, 73, 97]

def check(root, expected_build_id):
    ids = set()
    common = None
    for mode in MODES:
        paths = list(root.rglob(f'fault-runtime-mode-{mode}.json'))
        if len(paths) != 1:
            raise ValueError(f'mode {mode}: expected one report, found {len(paths)}')
        r = json.loads(paths[0].read_text())
        build = r.get('build', {})
        if r.get('build_id') != expected_build_id or build.get('build_id') != expected_build_id:
            raise ValueError(f'mode {mode}: build ID mismatch')
        if build.get('schema') != 'refrozen.fault-runtime-build-manifest.v1' or len(build.get('fixture_sha256', '')) != 64 or not build.get('compiler'):
            raise ValueError(f'mode {mode}: incomplete build manifest')
        for field in ('runtime_flags', 'generated_flags', 'dispatch_flags', 'hle_flags', 'process_flags'):
            flags = build.get(field, '').split()
            if '-flto=thin' not in flags or '-DNDEBUG' not in flags:
                raise ValueError(f'mode {mode}: invalid {field}')
            levels = [v for v in flags if v.startswith('-O')]
            if not levels or levels[-1] != ('-O3' if field == 'runtime_flags' else '-O2'):
                raise ValueError(f'mode {mode}: invalid optimization level')
        for flag in ('-fnon-call-exceptions', '-fno-omit-frame-pointer', '-mno-omit-leaf-frame-pointer'):
            if flag not in build['generated_flags'].split():
                raise ValueError(f'mode {mode}: missing generated flag {flag}')
        if build.get('record_gate') != 'exact-primary-20000000/read-write-and-nested-21000000/write.v1':
            raise ValueError(f'mode {mode}: missing strict record gate')
        metadata = {k: r.get(k) for k in ('build', 'compiler', 'os_version', 'device_model', 'runtime_gate', 'runtime_optimization', 'generated_optimization', 'exclusions')}
        if common is None:
            common = metadata
        elif common != metadata:
            raise ValueError(f'mode {mode}: mixed build/compiler/device/runtime metadata')
        expected = {
            'schema': 'refrozen.optimized-fault-runtime.v1', 'phase': 'finished',
            'mode': mode, 'passed': True, 'main_thread': True, 'finished': 1,
            'linked_functions': 5, 'faults': 1 + bool(mode & 32) + bool(mode & 64),
            'invalid_record': 0, 'resumed': mode & 1,
            'touched': int(bool(mode & 2) and not bool(mode & 16)),
            'hle_depth': 1, 'boundary_enabled': True,
            'whole_game_seh_accepted': False, 'platform': 'iPhoneOS arm64',
            'runtime_gate': 'full-runtime/synthetic-PE/generated-five-functions/one-process-per-mode',
            'runtime_optimization': 'Release default -O3; dispatch/HLE/process -O2; -DNDEBUG -flto=thin',
            'generated_optimization': '-O2 -flto=thin -fnon-call-exceptions -fno-omit-frame-pointer -mno-omit-leaf-frame-pointer',
        }
        for key, value in expected.items():
            if r.get(key) != value:
                raise ValueError(f'mode {mode}: {key}={r.get(key)!r}, expected {value!r}')
        rid = r.get('run_id')
        if not rid or rid in ids:
            raise ValueError(f'mode {mode}: missing or duplicate run_id')
        ids.add(rid)
        if not 0 < r.get('started_unix', 0) <= r.get('finished_unix', 0):
            raise ValueError(f'mode {mode}: invalid timestamps')
        for key in ('runtime_gate', 'runtime_optimization', 'generated_optimization', 'compiler', 'os_version', 'device_model', 'exclusions'):
            if not r.get(key):
                raise ValueError(f'mode {mode}: missing {key}')
    return {'schema': 'refrozen.fault-runtime-aggregate.v1', 'passed': True,
            'build_id': expected_build_id, 'reports': len(MODES), 'modes': MODES, 'whole_game_seh_accepted': False}

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('reports', type=Path)
    p.add_argument('--expected-build-id', required=True)
    a = p.parse_args()
    try:
        print(json.dumps(check(a.reports.resolve(), a.expected_build_id), indent=2))
    except (ValueError, OSError) as e:
        p.exit(1, f'FAIL: {e}\n')
