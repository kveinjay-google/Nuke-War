#!/usr/bin/env python3
"""Offline replay structure checks never certify a winner or physical gameplay."""
import importlib.util
from pathlib import Path
import struct
import unittest
import zlib

PATH = Path(__file__).parent / 'ios/check_replay_structure.py'


def fixture():
    payload = b'owned synthetic replay payload'
    compressed = zlib.compress(payload)
    block = struct.pack('<HHI', len(compressed), len(payload), 0) + compressed
    return (b'Warcraft III recorded game\x1a\x00' +
            struct.pack('<5I4sIHHII', 68, 68 + len(block), 1, len(payload),
                        1, b'PX3W', 26, 6059, 0, 951275, 0) + block)


class ReplayStructureTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not PATH.exists():
            return
        spec = importlib.util.spec_from_file_location('replay_structure', PATH)
        cls.checker = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.checker)

    def setUp(self):
        self.assertTrue(PATH.exists(), 'missing bounded replay inspector')

    def test_synthetic_header_and_blocks(self):
        result = self.checker.inspect(fixture())
        self.assertEqual(result['duration_ms'], 951275)
        self.assertEqual(result['blocks'], 1)
        self.assertEqual(result['version'], 26)
        self.assertEqual(result['build'], 6059)
        self.assertFalse(result['checksums_verified'])
        self.assertFalse(result['gameplay_outcome_verified'])
        self.assertFalse(result['physical_acceptance'])

    def test_truncation_extra_bytes_and_bad_magic(self):
        original = fixture()
        for data in [b'', original[:67], original[:-1], original + b'x',
                     b'X' + original[1:]]:
            with self.subTest(size=len(data)), self.assertRaises(ValueError):
                self.checker.inspect(data)

    def test_unsupported_header_and_unbounded_counts(self):
        for offset, value in [(28, 0xffffffff), (36, 2), (40, 0xffffffff),
                              (44, 0xffffffff)]:
            data = bytearray(fixture())
            struct.pack_into('<I', data, offset, value)
            with self.subTest(offset=offset), self.assertRaises(ValueError):
                self.checker.inspect(data)

    def test_block_length_and_deflate_corruption(self):
        for offset, value in [(68, 0), (68, 0xffff), (70, 1)]:
            data = bytearray(fixture())
            struct.pack_into('<H', data, offset, value)
            with self.subTest(offset=offset, value=value), self.assertRaises(ValueError):
                self.checker.inspect(data)
        data = bytearray(fixture())
        data[76:78] = b'xx'
        with self.assertRaises(ValueError):
            self.checker.inspect(data)

    def test_declared_output_does_not_allow_deflate_expansion(self):
        compressed = zlib.compress(b'x' * 100000)
        data = bytearray(fixture()[:68])
        data += struct.pack('<HHI', len(compressed), 32, 0) + compressed
        struct.pack_into('<I', data, 32, len(data))
        struct.pack_into('<I', data, 40, 32)
        with self.assertRaisesRegex(ValueError, 'block length'):
            self.checker.inspect(data)

    def test_last_block_padding_is_reported_without_outcome_claim(self):
        data = bytearray(fixture())
        struct.pack_into('<I', data, 40, 10)
        result = self.checker.inspect(data)
        self.assertEqual(result['declared_raw_bytes'], 10)
        self.assertEqual(result['decoded_bytes'], 30)
        self.assertFalse(result['gameplay_outcome_verified'])
        struct.pack_into('<I', data, 40, 100)
        with self.assertRaises(ValueError):
            self.checker.inspect(data)


if __name__ == '__main__':
    unittest.main()
