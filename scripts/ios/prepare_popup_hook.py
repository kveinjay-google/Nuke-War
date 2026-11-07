#!/usr/bin/env python3
"""Adopt the camera observer into a validated cache without relifting bodies.

Fresh lifting uses config/game.manifest. Only the original definition is renamed;
all direct/indirect callers and generated function-table entries keep the public
wrapper symbol. Validation precedes mutation; repeated runs are idempotent.
"""
from pathlib import Path
import argparse

def prepare(generated):
    old = 'void f_6F4E6C80(::recomp::Ctx& c) {'
    new = 'void f_6F4E6C80_lifted(::recomp::Ctx& c) {'
    found = []
    for path in generated.glob('gen_game_*.cpp'):
        text = path.read_text()
        if old in text or new in text:
            found.append((path, text))
    if len(found) != 1 or found[0][1].count(old) + found[0][1].count(new) != 1:
        raise ValueError('Expected exactly one original camera definition')
    path, text = found[0]
    updated = text.replace(old, new, 1)
    if text != updated:
        path.write_text(updated)
    print(path.name + ': camera original body retained; callers and table unchanged')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('generated', type=Path)
    prepare(parser.parse_args().generated)
