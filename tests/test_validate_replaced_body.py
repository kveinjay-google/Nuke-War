#!/usr/bin/env python3
"""Fixed lifter retains replaced originals as f_VA_lifted, with full coverage."""
from pathlib import Path
import importlib.util
import tempfile
import unittest
ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('validator', ROOT / 'scripts/validate_lift.py')
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)

class ReplacedBody(unittest.TestCase):
    def test_original_body_is_audited_and_markers_keep_its_owner(self):
        with tempfile.TemporaryDirectory() as directory:
            Path(directory, 'gen_test.cpp').write_text('''void f_00401000(::recomp::Ctx& c) {
L_00401000:
  { // 00401000 nop
void f_00402000_lifted(::recomp::Ctx& c) {
L_00402000:
  { // 00402000 femms
    ::recomp::Unimplemented(c, 0x00402000u, "femms");
void f_00403000(::recomp::Ctx& c) {
L_00403000:
  { // 00403000 ret
''')
            functions, instructions, labels, marks, _, _, owners = validator.parse_generated(directory)
            self.assertEqual(functions, {0x401000, 0x402000, 0x403000})
            self.assertEqual(set(instructions), functions)
            self.assertEqual(labels, functions)
            self.assertEqual(owners[0x402000], 0x402000)
            self.assertEqual(marks['unimplemented'], [(0x402000, 'femms')])

if __name__ == '__main__':
    unittest.main()
