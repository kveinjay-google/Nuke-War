#!/usr/bin/env python3
"""Release must retain the five authored touch atlases, never arbitrary files."""
import importlib.util
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('package', ROOT / 'scripts/ios/package_testflight.py')
package = importlib.util.module_from_spec(spec)
spec.loader.exec_module(package)
# Independently specified by the shipped racial UI and joystick asset contract.
ART = ('TouchBadgesHuman-v2.png', 'TouchBadgesOrc-v2.png',
       'TouchBadgesNightElf-v2.png', 'TouchBadgesUndead-v2.png', 'TouchChrome-v3.png')


class ReleasePayload(unittest.TestCase):
    def fixture(self, directory):
        app = Path(directory) / 'Game.app'
        art = app / 'TouchArt'
        art.mkdir(parents=True)
        for name in ART:
            shutil.copy2(ROOT / 'platform/ios/game/Art' / name, art / name)
        return app

    def test_authored_racial_atlases_package(self):
        with tempfile.TemporaryDirectory() as directory:
            app = self.fixture(directory)
            try:
                package.validate_payload(app)
            except AssertionError as error:
                self.fail('FAIL release accepts authored racial atlases: ' + str(error))

    def test_extra_game_file_rejected(self):
        for name in ('game.dll', 'War3.mpq', 'extra.png', 'nested/file.png'):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                app = self.fixture(directory)
                extra = app / 'TouchArt' / name
                extra.parent.mkdir(parents=True, exist_ok=True)
                extra.write_bytes(b'not a release resource')
                with self.assertRaisesRegex(AssertionError, 'TouchArt inventory',
                                            msg='FAIL release rejects unlisted touch assets'):
                    package.validate_payload(app)

    def test_missing_atlas_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            app = self.fixture(directory)
            # Move into the test-owned temporary directory, without deleting it.
            (app / 'TouchArt' / ART[0]).rename(Path(directory) / ART[0])
            with self.assertRaisesRegex(AssertionError, 'TouchArt inventory',
                                        msg='FAIL release rejects missing racial atlas'):
                package.validate_payload(app)

    def test_replaced_atlas_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            app = self.fixture(directory)
            (app / 'TouchArt' / ART[0]).write_bytes(b'not the authored atlas')
            with self.assertRaisesRegex(AssertionError, 'TouchArt content',
                                        msg='FAIL release rejects replaced touch atlas'):
                package.validate_payload(app)

    def test_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            app = self.fixture(directory)
            original = app / 'TouchArt' / ART[0]
            moved = Path(directory) / ART[0]
            original.rename(moved)
            original.symlink_to(moved)
            with self.assertRaisesRegex(AssertionError, 'symlinks'):
                package.validate_payload(app)

    def test_original_pe_at_bundle_root_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            app = Path(directory) / 'Game.app'
            app.mkdir()
            (app / 'game.dll').write_bytes(b'not allowed')
            with self.assertRaisesRegex(AssertionError, 'Unexpected payload entry',
                                        msg='FAIL release rejects unexpected bundle entry'):
                package.validate_payload(app)


if __name__ == '__main__':
    result = unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(ReleasePayload))
    for _, detail in result.failures + result.errors:
        for check in ('release accepts authored racial atlases',
                      'release rejects unlisted touch assets',
                      'release rejects missing racial atlas',
                      'release rejects replaced touch atlas',
                      'release rejects unexpected bundle entry'):
            if 'FAIL ' + check in detail:
                print('FAIL ' + check)
    sys.exit(not result.wasSuccessful())
