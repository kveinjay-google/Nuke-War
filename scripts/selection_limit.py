"""Adapt verified TFT 1.26a selection instructions in a private build copy."""
import argparse
import re
from pathlib import Path

# Keep allocation sizes, group numbers and HUD slot indices intact.
SITES = {
    '063': {  # command execution, group recall, outgoing selection serialization
        '6F2CAD7E': 'mov dword ptr [esi+0x38]',
        '6F2CB14C': 'mov dword ptr [esi+0x40]',
        '6F2CB4C4': 'mov dword ptr [esi+0x4C]',
        '6F2CECCF': 'cmp eax', '6F2CEE82': 'mov eax',
        '6F2CEFA5': 'cmp ecx', '6F2CEFAE': 'mov ebx',
        '6F2CF047': 'cmp esi',
        '6F2CF2B4': 'mov edx', '6F2CF2C1': 'mov dword ptr [esp+0x1C]',
        '6F2CF5D0': 'cmp eax', '6F2CF5DD': 'mov dword ptr [esp+0x14]',
    },
    '064': {  # control-group assignment serialization
        '6F2CF800': 'cmp eax', '6F2CF80D': 'mov dword ptr [esp+0x14]',
    },
    '079': {  # selection candidate budget
        '6F37DBAA': 'mov ecx', '6F37DF72': 'mov ecx',
        '6F37E443': 'push', '6F37E045': 'mov edi', '6F37E641': 'mov eax',
        '6F37E64E': 'mov dword ptr [esp+0x20]',
    },
    '094': {  # live selection insertion
        '6F41FAA0': 'cmp esi', '6F41FB00': 'cmp esi', '6F426309': 'push',
        '6F424BD4': 'cmp eax', '6F425D13': 'cmp dword ptr [ebx+0x10]',
    },
}


def adapt(source, unit):
    for address, operation in SITES.get(unit, {}).items():
        marker = '{ // ' + address + ' ' + operation + (' ' if operation == 'push' else ', ') + '0x0C\n'
        blocks = list(re.finditer(re.escape(marker) + r'[^{}]+(?=})', source))
        if len(blocks) != 1 or blocks[0].group().count('0xCu') != 1:
            raise ValueError(f'Unsupported lift at {address}')
        block = blocks[0]
        source = source[:block.start()] + block.group().replace(
            '0xCu', 'NukeWarSelectionLimit()') + source[block.end():]
    if unit in ('063', '182'):
        # The order executors sort 28/32/36-byte records on the guest stack.
        # Move the trailing locals, SEH registration, cookies and funclet
        # offsets together. The larger frames are valid for both rule sets.
        manifest = Path(__file__).with_name('selection_frames.tsv')
        for row in manifest.read_text().splitlines():
            if row.startswith('#'):
                continue
            pc, instruction, old, new = row.split('\t')
            if (int(pc, 16) >= 0x6F800000) != (unit == '182'):
                continue
            marker = '{ // ' + pc + ' ' + instruction + '\n'
            matches = list(re.finditer(re.escape(marker) + r'[^{}]+(?=})', source))
            if len(matches) != 1 or old not in matches[0].group():
                raise ValueError(f'Unsupported order frame at {pc}')
            block = matches[0]
            source = source[:block.start()] + block.group().replace(old, new) + source[block.end():]
    return 'extern unsigned NukeWarSelectionLimit();\n' + source


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    unit = args.source.stem.rsplit('_', 1)[1]
    args.output.write_text(adapt(args.source.read_text(), unit))
