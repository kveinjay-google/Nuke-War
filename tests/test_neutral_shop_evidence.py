#!/usr/bin/env python3
"""Reject false transaction claims even when a command was queued."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

path = Path(__file__).parent / 'ios/check_neutral_shop_evidence.py'
spec = importlib.util.spec_from_file_location('shop_evidence', path)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


def records():
    # Original TFT rawcodes, not values computed from the checked implementation.
    empty = {'type': 0, 'reference': [0xffffffff, 0xffffffff]}
    portal = {'type': 0x73747770, 'reference': [31, 4]}
    boots = {'type': 0x62737064, 'reference': [72, 9]}
    slots = [portal] + [empty] * 5
    result = []
    for tag, op, queued in [
        ('before-neutral-purchase', 'sample', False),
        ('after-neutral-purchase', 'sample', False),
        ('neutral-sale-townportal', 'drag', True),
        ('after-neutral-sale', 'sample', False),
    ]:
        if tag == 'after-neutral-purchase':
            slots[1] = boots
        if tag == 'after-neutral-sale':
            slots[0] = empty
        result.append({'tag': tag, 'operation': op, 'queued': queued,
                       'snapshot_valid': True, 'slots': copy.deepcopy(slots)})
    return result


class EvidenceTest(unittest.TestCase):
    def test_actual_transition(self):
        checker.check_transactions(records())

    def test_reject_queued_but_not_sold(self):
        rows = records()
        rows[-1]['slots'][0] = copy.deepcopy(rows[0]['slots'][0])
        with self.assertRaisesRegex(ValueError, 'portal remains'):
            checker.check_transactions(rows)

    def test_reject_different_item_generation(self):
        rows = records()
        rows[-1]['slots'][1]['reference'][1] += 1
        with self.assertRaisesRegex(ValueError, 'boots identity'):
            checker.check_transactions(rows)

    def test_reject_missing_stale_or_unqueued_receipt(self):
        for field, value in [('snapshot_valid', False), ('queued', False)]:
            rows = records()
            rows[2][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                checker.check_transactions(rows)
        with self.assertRaises(ValueError):
            checker.check_transactions(records()[:-1])

    def test_reject_reordered_or_duplicate_steps(self):
        rows = records()
        rows[1], rows[2] = rows[2], rows[1]
        with self.assertRaisesRegex(ValueError, 'order'):
            checker.check_transactions(rows)
        rows = records()
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            checker.check_transactions(rows + [rows[0]])

    def test_reject_invalid_item_identity(self):
        for value in [None, [31], [31, -1], [31, True]]:
            rows = records()
            rows[0]['slots'][0]['reference'] = value
            with self.subTest(reference=value), self.assertRaises(ValueError):
                checker.check_transactions(rows)

    def test_capture_hash_and_cleanup_boundaries(self):
        # Synthetic bytes exercise hash validation only; no visual/game claim.
        names = ['run.py', 'input.txt', 'follow.txt', 'commands.txt', 'game.log',
                 'bounded.log', 'shots/merchant-panel.png',
                 'shots/hero-after-purchase.png', 'shots/neutral-sale-start.png',
                 'shots/neutral-sale-result.png']
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'shots').mkdir()
            for name in names:
                (root / name).write_bytes(b'synthetic hash fixture')
            (root / 'receipt.json').write_text(json.dumps(
                {'cleaned': True, 'binary_sha256': 'a' * 64}))
            (root / 'transactions.jsonl').write_text(''.join(
                json.dumps(row) + '\n' for row in records()))
            names += ['receipt.json', 'transactions.jsonl']
            assessment = {'process_cleaned': True, 'binary_sha256': 'a' * 64,
                          'artifacts': {name: hashlib.sha256((root / name).read_bytes()).hexdigest()
                                        for name in names}}
            report = root / 'assessment.json'
            report.write_text(json.dumps(assessment))
            result = checker.check_capture(root)
            self.assertTrue(result['structural_receipts_verified'])
            self.assertFalse(result['physical_acceptance'])
            self.assertFalse(result['complete_match_acceptance'])
            (root / 'input.txt').write_bytes(b'altered')
            with self.assertRaisesRegex(ValueError, 'hash mismatch'):
                checker.check_capture(root)
            (root / 'input.txt').write_bytes(b'synthetic hash fixture')
            assessment['process_cleaned'] = False
            report.write_text(json.dumps(assessment))
            with self.assertRaisesRegex(ValueError, 'cleanup'):
                checker.check_capture(root)


if __name__ == '__main__':
    unittest.main()
