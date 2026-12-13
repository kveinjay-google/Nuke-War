import importlib.util
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

class MapFileLimit(unittest.TestCase):
    def test_guard_and_scope(self):
        spec = importlib.util.spec_from_file_location('limit', ROOT / 'scripts/map_file_limit.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        original = 'prefix 0x800000u\n' + module.ORIGINAL + '\nsuffix 0x800000u\n'
        result = module.transform(original)
        self.assertEqual(result, original.replace(module.ORIGINAL, module.REPLACEMENT))
        self.assertIn('prefix 0x800000u', result)
        for invalid in ('', original + module.ORIGINAL, original.replace('6F6577E3', '6F6577E4')):
            with self.assertRaises(ValueError):
                module.transform(invalid)
        # Independently check the emitted unsigned comparison boundary.
        limit = int(re.search(r'F, eax, (0x[0-9a-fA-F]+)u', module.REPLACEMENT).group(1), 16)
        self.assertEqual(limit, 67108864)
        for size, accepted in [(1, True), (8388608, True), (30398100, True),
                               (67108864, True), (67108865, False), (0xffffffff, False)]:
            self.assertEqual(size <= limit, accepted)
        self.assertIn('6F6577E3', result)

if __name__ == '__main__':
    result = unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(MapFileLimit))
    if not result.wasSuccessful():
        print('FAIL bounded map reader adaptation')
        raise SystemExit(1)
