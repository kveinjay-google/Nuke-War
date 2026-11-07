#!/usr/bin/env python3
"""Focused real lifted CS gate; revalidation fail-closed is an explicit oracle."""
import os
from pathlib import Path
import subprocess
import sys
ROOT = Path(os.environ.get('REFROZEN_ROOT', Path(__file__).resolve().parents[1]))
OUT = Path(os.environ.get('CS_GATE_OUT', ROOT / 'build/hle-critical-section-focused'))
runtime = Path(os.environ.get('CS_GATE_RUNTIME', ROOT / 'build/macos-fault-release/x86recomp'))
cmd = [sys.executable, '-I', str(ROOT / 'tests/ios/hle_critical_section_host.py'),
       '--runtime-dir', str(runtime), '--out', str(OUT),
       '--case', '2', '256', '1', '--case', '2', '128', '1', '--case', '2', '129', '1']
r = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
print(r.stdout + r.stderr)
ok = r.returncode == 0
if ok:
    env = dict(os.environ, DYLD_LIBRARY_PATH=str(runtime)+':'+str(ROOT/'build/macos-fault-release/x86recomp'))
    r = subprocess.run([sys.executable, '-I', str(ROOT/'scripts/ios/run_bounded.py'),
                        '--seconds', '15', '--threads', '64', str(OUT/'host'),
                        str(OUT/'generated/t.exe'), str(2048+128), '2', '1'],
                       env=env, capture_output=True, text=True, timeout=20)
    output = r.stdout+r.stderr
    (OUT/'revoke.log').write_text(output)
    print(output)
    ok = r.returncode not in (0,124) and 'CS_REVOKED_EARLIER_PAGE' in output and 'CriticalSection operand 20000FF8 lost access during guest repair' in output
print(('PASS' if ok else 'FAIL')+' CS protection and repair contract')
raise SystemExit(0 if ok else 1)
