#!/usr/bin/env python3
"""Apply worker-task manifest replacements to an existing validated lift.

Fresh lifting reads config/game.manifest. This incremental path renames only
the three original definitions, preserving instruction bodies and table entries.
All definitions are validated before any file is changed; reruns are idempotent.
"""
from pathlib import Path
import argparse

def prepare(generated):
    changes = {}
    for address in ('6F2C9890', '6F2C9950', '6F2C9AD0'):
        old = f'void f_{address}(::recomp::Ctx& c) {{'
        new = f'void f_{address}_lifted(::recomp::Ctx& c) {{'
        found = []
        for path in generated.glob('gen_game_*.cpp'):
            data = changes.get(path, path.read_text())
            if old in data or new in data:
                found.append((path, data))
        if len(found) != 1 or found[0][1].count(old) + found[0][1].count(new) != 1:
            raise ValueError(f'Expected exactly one definition for {address}')
        path, data = found[0]
        changes[path] = data.replace(old, new, 1)
    for path, data in changes.items():
        if path.read_text() != data:
            path.write_text(data)
        print(f'{path.name}: original worker packet bodies retained as _lifted')

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('generated', type=Path)
    args = p.parse_args()
    prepare(args.generated)
