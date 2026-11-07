#!/usr/bin/env python3
"""Read-only fixture compile/link preflight; does not sign/install/launch."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import runpy
inputs=runpy.run_path(str(Path(__file__).with_name("stamp_fault_runtime.py")))["inputs"]
p=argparse.ArgumentParser();p.add_argument('build',type=Path);a=p.parse_args()
b=a.build.resolve();app=b/'ReFrozenFaultRuntime.app';exe=app/'ReFrozenFaultRuntime'
assert exe.is_file() and (app/'t.exe').is_file()
ninja=(b/'build.ninja').read_text();linkmap=(b/'ReFrozenFaultRuntime.linkmap').read_text(errors='replace')
assert 'RECOMP_FAULTABLE_MEMORY=1' in ninja
assert '-O3 -DNDEBUG' in ninja and '-flto=thin' in ninja and '-O2' in ninja
assert 'faultable_copy_arm64.S.o' in ninja
for symbol in ['rf_faultable_copy','f_00401000','f_00401100','f_00401200','f_00401300','f_00401500','RaiseAccessViolation','RunProcess','CallThunk']:
    assert symbol in linkmap, symbol
manifest=json.loads((b/'fault-build-manifest.json').read_text())
assert manifest['sources'] == inputs(), 'sources changed since build stamp'
assert manifest['fixture_sha256'] == hashlib.sha256((app/'t.exe').read_bytes()).hexdigest()
assert json.loads((app/'fault-build-manifest.json').read_text()) == manifest
assert manifest['build_id'].encode() in exe.read_bytes(), 'build ID not embedded in executable'
for key, level in [('runtime_flags','-O3'),('generated_flags','-O2'),('dispatch_flags','-O2'),('hle_flags','-O2'),('process_flags','-O2')]:
    flags=manifest[key].split()
    assert '-flto=thin' in flags and [v for v in flags if v.startswith('-O')][-1] == level
load=subprocess.run(['xcrun','vtool','-show-build',str(exe)],capture_output=True,text=True,check=True).stdout
assert 'IOS' in load and 'IOSSIMULATOR' not in load
symbols=subprocess.run(['xcrun','nm','-u',str(exe)],capture_output=True,text=True,check=True).stdout
assert '_rf_faultable_copy' not in symbols
signature=subprocess.run(['codesign','-dv',str(app)],capture_output=True,text=True)
signed=signature.returncode == 0 and 'Signature=adhoc' not in signature.stderr
report={'build_id':manifest['build_id'],'schema':'refrozen.fault-runtime-build.v1','app':str(app),'bundle_id':'org.refrozen.local.kevin.faultruntime','executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'fixture_sha256':hashlib.sha256((app/'t.exe').read_bytes()).hexdigest(),'platform':'iPhoneOS arm64','runtime':'Release default -O3; dispatch/HLE/process -O2; -DNDEBUG -flto=thin','generated':'-O2 -flto=thin','boundary':True,'functions':5,'modes':[*range(16),16,17,32,33,40,41,65,73,97],'signed':signed,'device_run':False}
(b/'build-report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
