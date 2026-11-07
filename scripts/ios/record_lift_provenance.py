#!/usr/bin/env python3
"""Seal validated lift inputs; cache adoption is explicitly distinguished from a fresh lift."""
import argparse
import hashlib
import json
from pathlib import Path

MODULES = ['war3.exe', 'game.dll', 'Storm.dll', 'Mss32.dll', 'msvcr80.dll', 'ijl15.dll',
           'redist/miles/Mp3dec.asi', 'redist/miles/Mssfast.m3d', 'redist/miles/Msseax2.m3d',
           'redist/miles/Mssdolby.m3d', 'redist/miles/Reverb3.flt']


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def snapshot(inputs, generated):
    report = generated / 'validate.txt'
    if report.read_text().splitlines()[-1:] != ['HARD: PASS']:
        raise ValueError('validator report must end with HARD: PASS')
    code = {p.name: digest(p) for p in sorted(generated.glob('*.cpp')) if p.is_file()}
    if 'table.cpp' not in code:
        raise ValueError('generated table.cpp is required')
    return {'module_sha256': {name: digest(inputs / name) for name in MODULES},
            'generated_cpp_sha256': code, 'validator_report_sha256': digest(report)}


def verify(inputs, generated):
    seal = json.loads((generated / 'lift-provenance.json').read_text())
    if seal.get('schema') != 1 or seal.get('mode') not in ('fresh-lift', 'adopted-cache'):
        raise ValueError('invalid lift provenance schema/mode')
    current = snapshot(inputs, generated)
    for key, message in [('module_sha256', 'lift module input differs'),
                         ('generated_cpp_sha256', 'generated code differs'),
                         ('validator_report_sha256', 'validator report differs')]:
        if seal.get(key) != current[key]:
            raise ValueError(message + ' from recorded lift provenance')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--generated', type=Path, required=True)
    parser.add_argument('--mode', choices=['fresh-lift', 'adopted-cache'], required=True)
    args = parser.parse_args()
    try:
        seal = {'schema': 1, 'mode': args.mode, **snapshot(args.input, args.generated)}
        (args.generated / 'lift-provenance.json').write_text(json.dumps(seal, indent=2) + '\n')
    except (OSError, ValueError, TypeError) as error:
        parser.error(str(error))
    print('Lift provenance recorded: ' + args.mode)


if __name__ == '__main__':
    main()
