#!/usr/bin/env python3
"""Sign the probe using an explicitly supplied existing development profile."""
import argparse
import importlib.util
from copy import deepcopy
from pathlib import Path
import plistlib
import shutil
import subprocess

EXTENDED_VA = 'com.apple.developer.kernel.extended-virtual-addressing'


def validate_full_game_launch(app, info):
    """Reject a withheld full game before touching signing material or the App.

    Share the distribution guard; a scoped startup observation never certifies
    complete optimized exception handling or a full game.
    """
    if info.get('CFBundleExecutable') != 'ReFrozenIOS':
        return
    spec = importlib.util.spec_from_file_location(
        'game_launch_gate', Path(__file__).with_name('package_testflight.py'))
    gate = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gate)
    gate.validate_launch_stamp(app)


def signing_entitlements(profile, bundle, device_udid=None, allow_extended_virtual_addressing=False):
    """Validate before changing any signing artifacts; never grant a capability."""
    if device_udid and device_udid not in profile.get('ProvisionedDevices', []):
        raise ValueError('profile does not include the explicitly selected device')
    ent = deepcopy(profile['Entitlements'])
    prefix = profile['ApplicationIdentifierPrefix'][0]
    allowed = ent['application-identifier']
    identifier = prefix + '.' + bundle
    if allowed != identifier and not (allowed.endswith('.*') and identifier.startswith(allowed[:-1])):
        raise ValueError('profile does not permit this Bundle ID')
    if allow_extended_virtual_addressing:
        if ent.get(EXTENDED_VA) is not True:
            raise ValueError('extended virtual addressing opt-in requires profile authorization true')
    elif EXTENDED_VA in ent:
        raise ValueError('ordinary signing requires a profile without extended virtual addressing; '
                         'use --allow-extended-virtual-addressing only with an authorized profile')
    ent['application-identifier'] = identifier
    ent['keychain-access-groups'] = [identifier]
    return ent


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--profile', type=Path, required=True)
    p.add_argument('--identity', required=True)
    p.add_argument('--app', type=Path, help='explicit full game App; default remains the probe')
    p.add_argument('--device-udid', help='require this exact device in the development profile')
    p.add_argument('--allow-extended-virtual-addressing', action='store_true',
                   help='opt in only when the supplied profile authorizes this entitlement as true')
    a = p.parse_args()
    root = Path(__file__).resolve().parents[2]
    app = a.app or root / 'build/ios-probe/Build/Products/Debug-iphoneos/ReFrozenProbe.app'
    info = plistlib.loads((app / 'Info.plist').read_bytes())
    try:
        validate_full_game_launch(app, info)
    except ValueError as error:
        p.error(str(error))
    profile = plistlib.loads(subprocess.check_output(['security', 'cms', '-D', '-i', str(a.profile)]))
    try:
        ent = signing_entitlements(profile, info['CFBundleIdentifier'], a.device_udid,
                                   a.allow_extended_virtual_addressing)
    except ValueError as error:
        p.error(str(error))
    path = root / ('build/ios-game-entitlements.plist' if a.app else 'build/ios-probe-entitlements.plist')
    path.write_bytes(plistlib.dumps(ent))
    shutil.copy2(a.profile, app / 'embedded.mobileprovision')
    subprocess.run(['codesign', '--force', '--sign', a.identity, '--entitlements', str(path),
                    '--generate-entitlement-der', str(app)], check=True)
    subprocess.run(['codesign', '--verify', '--strict', '--verbose=2', str(app)], check=True)


if __name__ == '__main__':
    main()
