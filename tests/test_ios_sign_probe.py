#!/usr/bin/env python3
"""Pure signing-policy checks; never invokes codesign or changes an App."""
import importlib.util
import json
from pathlib import Path
import plistlib
import subprocess
import sys
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parents[1] / 'scripts/ios/sign_probe.py'
spec = importlib.util.spec_from_file_location('sign_probe', SOURCE)
module = importlib.util.module_from_spec(spec)

class SigningPolicy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec.loader.exec_module(module)

    def profile(self, authorization=None, allowed='TEAM.org.refrozen.local.kevin.game'):
        ent = {'application-identifier': allowed, 'get-task-allow': True}
        if authorization is not None:
            ent[module.EXTENDED_VA] = authorization
        return {'Entitlements': ent, 'ApplicationIdentifierPrefix': ['TEAM'],
                'ProvisionedDevices': ['device']}

    def validate(self, profile, opt=False, bundle='org.refrozen.local.kevin.game', device='device'):
        return module.signing_entitlements(profile, bundle, device, opt)

    def test_ordinary_default_and_profile_unchanged(self):
        profile = self.profile()
        result = self.validate(profile)
        self.assertNotIn(module.EXTENDED_VA, result)
        self.assertEqual(result['keychain-access-groups'], ['TEAM.org.refrozen.local.kevin.game'])
        self.assertNotIn('keychain-access-groups', profile['Entitlements'])

    def test_extended_default_rejected(self):
        for value in [True, False, 1, 'true']:
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.validate(self.profile(value))

    def test_opt_in_requires_exact_boolean_authorization(self):
        for value in [None, False, 1, 'true']:
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.validate(self.profile(value), opt=True)
        self.assertIs(self.validate(self.profile(True), opt=True)[module.EXTENDED_VA], True)

    def test_wrong_bundle_or_device_always_rejected(self):
        for opt in [False, True]:
            profile = self.profile(True if opt else None)
            with self.assertRaises(ValueError):
                self.validate(profile, opt, bundle='org.other.app')
            with self.assertRaises(ValueError):
                self.validate(profile, opt, device='other-device')

    def test_wildcard_remains_supported_without_escalation(self):
        self.assertNotIn(module.EXTENDED_VA,
                         self.validate(self.profile(allowed='TEAM.org.refrozen.local.*')))
        with self.assertRaises(ValueError):
            self.validate(self.profile(allowed='TEAM.org.refrozen.local.*'), opt=True)

    def test_full_game_requires_validated_launch_stamp(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = Path(tmp)
            validate = getattr(module, 'validate_full_game_launch', None)
            self.assertIsNotNone(validate, 'FAIL sign-game-launch-gate')
            info = {'CFBundleExecutable': 'ReFrozenIOS'}
            with self.assertRaises(ValueError, msg='FAIL sign-game-launch-gate'):
                validate(app, info)
            stamp = {'schema': 1, 'host_preflight_passed': True,
                     'host_preflight_scope': 'bounded-startup-observation',
                     'sha256': {'game.dll': 'a' * 64}}
            (app / 'compiled-inputs.json').write_text(json.dumps(stamp))
            validate(app, info)
            # Standalone probes do not use the full game's data/launch gate.
            validate(app, {'CFBundleExecutable': 'ReFrozenProbe'})
            stamp['host_preflight_passed'] = False
            (app / 'compiled-inputs.json').write_text(json.dumps(stamp))
            with self.assertRaises(ValueError, msg='FAIL sign-game-launch-gate'):
                validate(app, info)

    def test_pending_game_rejected_before_profile_tools_or_mutation(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = Path(tmp) / 'Game.app'
            app.mkdir()
            (app / 'Info.plist').write_bytes(plistlib.dumps({
                'CFBundleExecutable': 'ReFrozenIOS',
                'CFBundleIdentifier': 'org.refrozen.local.kevin.game'}))
            (app / 'compiled-inputs.json').write_text(json.dumps({
                'schema': 1, 'host_preflight_passed': False,
                'host_preflight_scope': 'pending'}))
            before = {p.name: p.read_bytes() for p in app.iterdir()}
            result = subprocess.run([sys.executable, '-I', str(SOURCE),
                '--app', str(app), '--profile', str(Path(tmp) / 'missing-profile'),
                '--identity', 'unused'], capture_output=True, text=True, timeout=10)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('launch preflight is pending', result.stderr,
                          'FAIL sign-pending-before-tools')
            self.assertEqual(before, {p.name: p.read_bytes() for p in app.iterdir()})

if __name__ == '__main__':
    result = unittest.TextTestRunner().run(
        unittest.defaultTestLoader.loadTestsFromTestCase(SigningPolicy))
    # The mutation harness accepts only the named assertion, never a tool error.
    for _, detail in result.failures:
        for check in ['sign-game-launch-gate', 'sign-pending-before-tools']:
            if 'FAIL ' + check in detail:
                print('FAIL ' + check)
    sys.exit(not result.wasSuccessful())
