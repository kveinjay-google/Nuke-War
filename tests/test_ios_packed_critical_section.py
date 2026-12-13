#!/usr/bin/env python3
"""Optimized full-runtime packed CS regression, including genuine guest threads."""
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get('PACKED_CS_OUT', ROOT/'build/packed-critical-section-gate'))
OUT.mkdir(parents=True, exist_ok=True)
runtime = os.environ.get('PACKED_CS_RUNTIME')
if not runtime:
    runtime = str(OUT/'runtime')
    subprocess.run([sys.executable,'-I',str(ROOT/'tests/ios/cs_runtime_variant.py'),
                    '--out',runtime],check=True,timeout=260)
cases = [(op,256,layout) for op in range(8) for layout in (6,8)]
cases += [(2,mode,layout) for layout in (8,9) for mode in (128,129,160,161,512,513,1024,1025)]
cases += [(2,256,5),(2,256,7)]
ok = True
for name, selected, threaded in [('fields',cases,False),
                                 ('threads',[(8,256,l) for l in (0,5,6,7,8,9)],True)]:
    cmd = [sys.executable,'-I',str(ROOT/'tests/ios/hle_critical_section_host.py'),
           '--runtime-dir',runtime,'--out',str(OUT/name)]
    if threaded: cmd += ['--threaded']
    for case in selected: cmd += ['--case', *map(str,case)]
    result = subprocess.run(cmd,capture_output=True,text=True,timeout=180)
    (OUT/(name+'.log')).write_text(result.stdout+result.stderr)
    if result.returncode:
        report = OUT/name/'report.json'
        failures = [c for c in json.loads(report.read_text())['cases'] if not c['passed']]
        if failures:
            for case in failures:
                print(f'FAIL packed CS {name} op={case["operation"]} mode={case["mode"]} layout={case["layout"]}')
        else:
            print('ERROR fixture did not execute:', result.stdout+result.stderr)
        ok = False
        break  # Do not exercise contention after basic field semantics failed.
    else:
        print(f'PASS packed CS {name}: {len(selected)} cases')
print(('PASS' if ok else 'FAIL')+' packed CS contract')
sys.exit(0 if ok else 1)
