#!/usr/bin/env python3
"""Stamp/verify source-bound iPhoneOS combined atomic fixture; no signing/device IO."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
ROOT=Path(__file__).resolve().parents[2]
GENERATED=ROOT/'build/ios-atomic-fixture/generated'
OPERATIONS=['inc32','dec32','xadd32','xchg32','cmp32','cmp32fail','cmp64','cmp64fail']
MODES=[0,1,2,3,4,5,16,17,32,33,65,97,128,129]
RECORD_GATE='exact-primary-20000000/write-and-nested-21000000/write.v1'
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def inputs():
    paths=set((ROOT/'tools/x86recomp/src').rglob('*'))
    paths.update((ROOT/'tools/x86recomp').rglob('CMakeLists.txt'))
    paths.update((ROOT/'platform/ios/fault-runtime/atomic').rglob('*'))
    paths.update(GENERATED.rglob('*'))
    paths.update(ROOT/'tests/ios'/name for name in ['generate_atomic_fixture.py','test_atomic_fixture_host.py',
        'atomic_fixture_host.cpp','atomic_build_identity.py','build_atomic_runtime.sh','check_atomic_reports.py','test_atomic_reports.py'])
    paths.add(ROOT/'tests/test_loader.py')
    return {str(p.relative_to(ROOT)):digest(p) for p in sorted(paths) if p.is_file() and '__pycache__' not in p.parts}
def stamp(build):
    ninja=(build/'build.ninja').read_text()
    def flags(target):
        for block in ninja.split('\n\n'):
            if block.startswith('build ') and target in block and ' FLAGS = ' in block:
                return re.search(r'^  FLAGS = (.+)$',block,re.M)[1]
        raise ValueError('missing compilation flags: '+target)
    data={'schema':'refrozen.atomic-runtime-build-manifest.v1','fixture_sha256':digest(GENERATED/'t.exe'),
          'sources':inputs(),'operations':OPERATIONS,'modes':MODES,'linked_functions':5,
          'runtime_flags':flags('recomp_runtime.dir/src/runtime/platform.cpp.o'),
          'dispatch_flags':flags('recomp_runtime.dir/src/runtime/dispatch.cpp.o'),
          'hle_flags':flags('recomp_runtime.dir/src/runtime/hle/hle.cpp.o'),
          'process_flags':flags('recomp_runtime.dir/src/runtime/process.cpp.o'),
          'generated_flags':flags('atomic_lifted.dir/'),
          'compiler':subprocess.check_output(['xcrun','clang','--version'],text=True).splitlines()[0],
          'record_gate':RECORD_GATE}
    data['build_id']=hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    (build/'atomic-build-manifest.json').write_text(json.dumps(data,indent=2)+'\n')
    metadata={k:v for k,v in data.items() if k!='sources'}
    (build/'atomic-build-id.h').write_text('#pragma once\nstatic constexpr const char kAtomicBuildMetadata[] = R"ATOMMETA('+json.dumps(metadata,sort_keys=True)+')ATOMMETA";\n')
    return data

def verify(build):
    manifest=json.loads((build/'atomic-build-manifest.json').read_text())
    assert manifest['sources']==inputs(), 'sources changed since build stamp'
    app=build/'ReFrozenAtomicRuntime.app'; exe=app/'ReFrozenAtomicRuntime'
    assert manifest['fixture_sha256']==digest(app/'t.exe')
    assert json.loads((app/'atomic-build-manifest.json').read_text())==manifest
    assert manifest['build_id'].encode() in exe.read_bytes()
    ninja=(build/'build.ninja').read_text(); linkmap=(build/'ReFrozenAtomicRuntime.linkmap').read_text(errors='replace')
    for token in ['RECOMP_FAULTABLE_MEMORY=1','atomic_arm64.S.o','faultable_copy_arm64.S.o','librecomp_d3d9.a','librecomp_opengl.a','librecomp_runtime.a']:
        assert token in ninja, token
    required=['rf_faultable_copy','rf_atomic_rmw_begin','rf_atomic_rmw_end','rf_atomic_rmw_load32','rf_atomic_rmw_load64',
              'rf_atomic_exchange32','rf_atomic_exchange64','rf_atomic_cas32','rf_atomic_cas64',
              'f_00401000','f_00401100','f_00401500','f_00401600','f_00401800','RaiseAccessViolation','RunProcess','CallThunk']
    for symbol in required: assert symbol in linkmap, symbol
    undefined=subprocess.check_output(['xcrun','nm','-u',str(exe)],text=True)
    for symbol in required:
        if symbol.startswith('rf_'): assert '_'+symbol not in undefined, symbol
    for key,level in [('runtime_flags','-O3'),('dispatch_flags','-O2'),('hle_flags','-O2'),('process_flags','-O2'),('generated_flags','-O2')]:
        flags=manifest[key].split()
        assert '-flto=thin' in flags and '-DNDEBUG' in flags
        assert [f for f in flags if f.startswith('-O')][-1]==level
    for flag in ['-fnon-call-exceptions','-fno-omit-frame-pointer','-mno-omit-leaf-frame-pointer']:
        assert flag in manifest['generated_flags'].split()
    platform=subprocess.check_output(['xcrun','vtool','-show-build',str(exe)],text=True)
    assert 'IOS' in platform and 'IOSSIMULATOR' not in platform
    report={'schema':'refrozen.atomic-runtime-build.v1','build_id':manifest['build_id'],'app':str(app),
            'bundle_id':'org.refrozen.local.kevin.atomicruntime','executable_sha256':digest(exe),
            'fixture_sha256':manifest['fixture_sha256'],'platform':'iPhoneOS arm64','operations':OPERATIONS,
            'modes':MODES,'cases':112,'linked_functions':5,'boundary':True,'device_run':False,'signed':False}
    (build/'build-report.json').write_text(json.dumps(report,indent=2)+'\n')
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['stamp','verify']);p.add_argument('build',type=Path)
    a=p.parse_args(); print(json.dumps((stamp if a.action=='stamp' else verify)(a.build.resolve()),indent=2))
