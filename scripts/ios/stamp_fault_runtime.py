#!/usr/bin/env python3
"""Bind the controlled fixture to source bytes and actual configured flags."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def inputs():
    paths = set((ROOT / 'tools/x86recomp/src').rglob('*'))
    paths.update((ROOT / 'tools/x86recomp').rglob('CMakeLists.txt'))
    paths.update((ROOT / 'platform/ios/fault-runtime').glob('*'))
    paths.update((ROOT / 'build/fault-runtime/generated/lifted').glob('*.cpp'))
    paths.update(ROOT / p for p in ('tests/test_ios_fault_runtime.py', 'scripts/ios/stamp_fault_runtime.py', 'scripts/ios/build_fault_runtime.sh'))
    return {str(p.relative_to(ROOT)): digest(p) for p in sorted(paths) if p.is_file()}

def create(build):
    ninja = (build / 'build.ninja').read_text()
    def flags(target):
        for block in ninja.split('\n\n'):
            if block.startswith('build ') and target in block and ' FLAGS = ' in block:
                return re.search(r'^  FLAGS = (.+)$', block, re.M)[1]
        raise ValueError(f'missing compilation flags: {target}')
    data = {'schema': 'refrozen.fault-runtime-build-manifest.v1',
            'fixture_sha256': digest(ROOT / 'build/fault-runtime/generated/t.exe'),
            'sources': inputs(),
            'runtime_flags': flags('recomp_runtime.dir/src/runtime/platform.cpp.o'),
            'dispatch_flags': flags('recomp_runtime.dir/src/runtime/dispatch.cpp.o'),
            'hle_flags': flags('recomp_runtime.dir/src/runtime/hle/hle.cpp.o'),
            'process_flags': flags('recomp_runtime.dir/src/runtime/process.cpp.o'),
            'generated_flags': flags('fault_lifted.dir/'),
            'compiler': subprocess.check_output(['xcrun', 'clang', '--version'], text=True).splitlines()[0],
            'record_gate': 'exact-primary-20000000/read-write-and-nested-21000000/write.v1'}
    data['build_id'] = hashlib.sha256(json.dumps(data, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    (build / 'fault-build-manifest.json').write_text(json.dumps(data, indent=2) + '\n')
    metadata = {k: v for k, v in data.items() if k != 'sources'}
    (build / 'fault-build-id.h').write_text('#pragma once\nstatic constexpr const char kFaultBuildMetadata[] = R"FAULTMETA(' + json.dumps(metadata, sort_keys=True) + ')FAULTMETA";\n')
    print(data['build_id'])

if __name__ == '__main__':
    create(Path(sys.argv[1]).resolve())
