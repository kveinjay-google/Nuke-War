#!/usr/bin/env python3
"""Cache adoption preserves original bodies/table references and fails atomically."""
from pathlib import Path
import importlib.util,tempfile
def check(condition, name):
    if not condition:raise SystemExit("FAIL "+name)
root=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('worker_hooks',root/'scripts/ios/prepare_worker_hooks.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
addresses=['6F2C9890','6F2C9950','6F2C9AD0']
with tempfile.TemporaryDirectory() as tmp:
    target=Path(tmp)/'gen_game_000.cpp'
    original='\n'.join(f'void f_{a}(::recomp::Ctx& c) {{\n  OriginalInstruction(c);\n}}' for a in addresses)
    original+='\n// function table still calls f_6F2C9950\n'
    target.write_text(original)
    module.prepare(Path(tmp))
    expected=original
    for a in addresses:expected=expected.replace(f'void f_{a}(',f'void f_{a}_lifted(')
    check(target.read_text()==expected,'body or table reference changed')
    module.prepare(Path(tmp))
    check(target.read_text()==expected,'non-idempotent adoption')
    target.write_text(original.replace('void f_6F2C9AD0(', 'void absent('))
    before=target.read_bytes()
    try:module.prepare(Path(tmp))
    except ValueError:pass
    else:raise SystemExit('FAIL incomplete cache accepted')
    check(target.read_bytes()==before,'partial cache mutated on error')
    target.write_text(original)
    duplicate=Path(tmp)/'gen_game_001.cpp';duplicate.write_text(original)
    try:module.prepare(Path(tmp))
    except ValueError:pass
    else:raise SystemExit('FAIL duplicate definitions accepted')
    check(target.read_text()==original,'duplicate cache mutated')
print('PASS worker hooks preserve bodies, references and atomic idempotent adoption')
