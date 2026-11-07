#!/usr/bin/env python3
"""Check copied inventory transitions and hashes, not visual/game acceptance.

Reads local diagnostic receipts only. Never launches a game, touches a device,
or writes inventory/gold. Screenshots still require independent inspection.
"""
import argparse
import hashlib
import json
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_transactions(rows):
    tags = ('before-neutral-purchase', 'after-neutral-purchase',
            'neutral-sale-townportal', 'after-neutral-sale')
    selected = [r for r in rows if r.get('tag') in tags]
    require(len({r['tag'] for r in selected}) == len(selected), 'duplicate step')
    require([r['tag'] for r in selected] == list(tags), 'missing or reordered steps')
    for row, operation in zip(selected, ('sample', 'sample', 'drag', 'sample')):
        require(row.get('snapshot_valid') is True, 'invalid snapshot')
        require(row.get('operation') == operation, 'unexpected operation')
        slots = row.get('slots')
        require(isinstance(slots, list) and len(slots) == 6, 'incomplete slots')
        for slot in slots:
            require(isinstance(slot, dict), 'invalid slot')
            reference = slot.get('reference')
            require(isinstance(reference, list) and len(reference) == 2, 'invalid reference')
            values = [slot.get('type')] + reference
            require(len(values) == 3 and all(type(v) is int and 0 <= v <= 0xffffffff
                                            for v in values), 'invalid identity')
    before, bought, queued, sold = [row['slots'] for row in selected]
    # Original item rawcodes: Town Portal and Boots of Speed.
    require(before[0]['type'] == 0x73747770 and
            all(s['type'] == 0 for s in before[1:]), 'unexpected initial inventory')
    require(bought[0] == before[0] and bought[1]['type'] == 0x62737064 and
            all(s['type'] == 0 for s in bought[2:]), 'purchase not observed')
    require(selected[2].get('queued') is True and queued == bought,
            'sale not queued against purchased inventory')
    require(sold[0]['type'] == 0, 'portal remains after requested sale')
    require(sold[1] == bought[1], 'boots identity changed')
    require(all(s['type'] == 0 for s in sold[2:]), 'unexpected final inventory')


def check_capture(directory):
    root = directory.resolve()
    assessment = json.loads((root / 'assessment.json').read_text())
    artifacts = assessment['artifacts']
    required = {'run.py', 'input.txt', 'follow.txt', 'commands.txt',
                'transactions.jsonl', 'game.log', 'receipt.json', 'bounded.log',
                'shots/merchant-panel.png', 'shots/hero-after-purchase.png',
                'shots/neutral-sale-start.png', 'shots/neutral-sale-result.png'}
    require(required <= artifacts.keys(), 'missing evidence artifacts')
    for name, expected in artifacts.items():
        path = root / name
        require(not Path(name).is_absolute() and root in path.resolve().parents,
                'artifact escapes capture directory')
        require(hashlib.sha256(path.read_bytes()).hexdigest() == expected,
                'artifact hash mismatch: ' + name)
    receipt = json.loads((root / 'receipt.json').read_text())
    require(receipt.get('cleaned') is True and assessment.get('process_cleaned') is True,
            'process cleanup not recorded')
    require(receipt['binary_sha256'] == assessment['binary_sha256'], 'binary identity mismatch')
    check_transactions([json.loads(line) for line in
                        (root / 'transactions.jsonl').read_text().splitlines()])
    return {'structural_receipts_verified': True, 'artifact_count': len(artifacts),
            'scope': 'Mac copied inventory and recorded cleanup only',
            'visual_inspection_automated': False, 'physical_acceptance': False,
            'complete_match_acceptance': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('capture', type=Path)
    args = parser.parse_args()
    print(json.dumps(check_capture(args.capture), indent=2))


if __name__ == '__main__':
    main()
