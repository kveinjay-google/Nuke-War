#!/usr/bin/env python3
"""Package an existing verified iPhoneOS build for Nuke War TestFlight.

Never modifies the input App or uploads anything. Output must be a new directory.
Apple's validation and processing remain separate mandatory release steps.
"""
import argparse
import hashlib
import json
from pathlib import Path
import plistlib
import re
import shutil
import subprocess
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[2]
BUNDLE = 'com.nukehour.nukewar'
TEAM = '267KQ4A3N4'
VA = 'com.apple.developer.kernel.extended-virtual-addressing'


def validate_launch_stamp(app):
    """Reject a package SDL_main would withhold, without changing its permission.

    An explicitly issued, input-bound observation certificate remains scoped;
    this check does not certify optimized SEH or full-match acceptance.
    """
    try:
        stamp = json.loads((app / 'compiled-inputs.json').read_text())
    except (OSError, ValueError) as error:
        raise ValueError('invalid compiled-input stamp: ' + str(error)) from error
    if not isinstance(stamp, dict) or stamp.get('schema') != 1:
        raise ValueError('invalid compiled-input stamp schema')
    if stamp.get('host_preflight_passed') is not True:
        raise ValueError('launch preflight is pending; rebuild with the matching validated certificate')
    scope = stamp.get('host_preflight_scope')
    if not isinstance(scope, str) or scope.strip() in ('', 'pending', 'unspecified'):
        raise ValueError('launch preflight has no validated scope')
    hashes = stamp.get('sha256')
    if not isinstance(hashes, dict) or not hashes or any(
            not isinstance(name, str) or not isinstance(digest, str) or
            re.fullmatch(r'[0-9a-f]{64}', digest) is None
            for name, digest in hashes.items()):
        raise ValueError('invalid compiled-input hashes')
    return stamp


def run(*args):
    return subprocess.check_output([str(a) for a in args])


def validate_payload(app):
    allowed = {'ReFrozenIOS', 'Info.plist', 'compiled-inputs.json', 'frozen-citadel.png', 'gesture-guide-atlas.png',
               'RaceActionAtlas.png', 'AppIcon60x60@2x.png', 'AppIcon60x60@3x.png',
               'AppIcon76x76@2x.png', 'AppIcon83.5x83.5@2x.png', 'LauncherLegal',
               '_CodeSignature', 'embedded.mobileprovision', 'TouchArt'}
    assert {x.name for x in app.iterdir()} <= allowed, 'Unexpected payload entry'
    for f in app.rglob('*'):
        assert not f.is_symlink(), 'No payload symlinks permitted'
        if f.is_file() and f.parent.name == 'LauncherLegal':
            assert f.suffix in {'.txt', '.json'}
    art = app / 'TouchArt'
    expected = {'TouchBadgesHuman-v2.png', 'TouchBadgesOrc-v2.png',
                'TouchBadgesNightElf-v2.png', 'TouchBadgesUndead-v2.png',
                'TouchChrome-v3.png', 'SettingsMetalBackground-v1.png', 'SettingsLion-v1.png'}
    assert art.is_dir() and {f.name for f in art.iterdir()} == expected, 'TouchArt inventory mismatch'
    for name in expected:
        file = art / name
        authored = ROOT / 'platform/ios/game/Art' / name
        assert file.is_file() and hashlib.sha256(file.read_bytes()).digest() == hashlib.sha256(authored.read_bytes()).digest(), 'TouchArt content mismatch: ' + name

    tutorial = app / 'gesture-guide-atlas.png'
    authored_tutorial = ROOT / 'platform/ios/game/LauncherArt/gesture-guide-atlas.png'
    assert tutorial.is_file() and hashlib.sha256(tutorial.read_bytes()).digest() == hashlib.sha256(authored_tutorial.read_bytes()).digest(), 'Gesture tutorial art missing or changed'


def toolchain_metadata():
    """Read genuine selected toolchain values, never a hand-written release label."""
    sdk = Path(run('xcrun', '--sdk', 'iphoneos', '--show-sdk-path').decode().strip())
    platform = sdk.parents[2]
    developer = platform.parents[1]
    version = plistlib.loads((developer.parent / 'version.plist').read_bytes())
    platform_version = plistlib.loads((platform / 'version.plist').read_bytes())
    parts = [int(n) for n in version['CFBundleShortVersionString'].split('.')]
    parts += [0] * (3 - len(parts))
    sdk_version = run('xcrun', '--sdk', 'iphoneos', '--show-sdk-version').decode().strip()
    return dict(DTXcode=f'{parts[0]:02d}{parts[1]}{parts[2]}',
                DTXcodeBuild=version['ProductBuildVersion'],
                DTCompiler='com.apple.compilers.llvm.clang.1_0',
                BuildMachineOSBuild=run('sw_vers', '-buildVersion').decode().strip(),
                DTPlatformName='iphoneos', DTPlatformVersion=sdk_version,
                DTPlatformBuild=platform_version['ProductBuildVersion'],
                DTSDKName='iphoneos' + sdk_version,
                DTSDKBuild=run('xcrun', '--sdk', 'iphoneos', '--show-sdk-build-version').decode().strip())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--app', required=True, type=Path)
    p.add_argument('--profile', required=True, type=Path)
    p.add_argument('--identity', required=True)
    p.add_argument('--output', required=True, type=Path)
    p.add_argument('--build', required=True, type=int)
    a = p.parse_args()
    if a.build < 1 or a.output.exists():
        p.error('positive build number and a new output directory required')
    try:
        launch_stamp = validate_launch_stamp(a.app)
    except ValueError as error:
        p.error(str(error))
    metadata = toolchain_metadata()
    # Relabelling an executable built with a different SDK is not a rebuild.
    load_commands = run('xcrun', 'vtool', '-show-build', a.app / 'ReFrozenIOS').decode()
    assert 'platform IOS\n' in load_commands
    assert any(line.split() == ['sdk', metadata['DTPlatformVersion']]
               for line in load_commands.splitlines()), 'Executable SDK differs; rebuild first'
    profile = plistlib.loads(run('security', 'cms', '-D', '-i', a.profile))
    ent = profile['Entitlements']
    assert profile['ExpirationDate'] > datetime.now(timezone.utc).replace(tzinfo=None)
    assert ent['application-identifier'] == TEAM + '.' + BUNDLE
    assert ent.get('get-task-allow') is False and ent.get('beta-reports-active') is True
    assert ent.get(VA) is True and not profile.get('ProvisionedDevices')
    assert not profile.get('ProvisionsAllDevices')
    assert a.identity.upper() in [hashlib.sha1(c).hexdigest().upper() for c in profile['DeveloperCertificates']]
    validate_payload(a.app)
    a.output.mkdir(parents=True)
    app = a.output / 'Payload/Nuke War.app'
    app.parent.mkdir()
    shutil.copytree(a.app, app)
    catalog = a.output / 'Assets.xcassets/AppIcon.appiconset'
    catalog.mkdir(parents=True)
    icons = []
    for idiom, size, scales in [('iphone',20,[2,3]), ('iphone',29,[2,3]),
                                ('iphone',40,[2,3]), ('iphone',60,[2,3]),
                                ('ipad',20,[1,2]), ('ipad',29,[1,2]),
                                ('ipad',40,[1,2]), ('ipad',76,[1,2]),
                                ('ipad',83.5,[2]), ('ios-marketing',1024,[1])]:
        for scale in scales:
            filename = f'{idiom}-{size}-{scale}.png'
            pixels = str(int(size * scale))
            run('sips', '-z', pixels, pixels,
                ROOT / 'platform/ios/game/LauncherArt/app-icon-master.png', '--out', catalog / filename)
            icons.append(dict(idiom=idiom, size=f'{size}x{size}', scale=f'{scale}x', filename=filename))
    (catalog / 'Contents.json').write_text(json.dumps(dict(images=icons, info=dict(version=1,author='xcode'))))
    partial = a.output / 'asset-info.plist'
    run('xcrun', 'actool', catalog.parent, '--compile', app, '--platform', 'iphoneos',
        '--minimum-deployment-target', '16.0', '--target-device', 'iphone', '--target-device', 'ipad',
        '--app-icon', 'AppIcon', '--output-partial-info-plist', partial)
    info = plistlib.loads((app / 'Info.plist').read_bytes())
    info.update(plistlib.loads(partial.read_bytes()))
    info.update(CFBundleIdentifier=BUNDLE, CFBundleName='Nuke War',
                CFBundleDisplayName='Nuke War', CFBundleVersion=str(a.build),
                NSBluetoothAlwaysUsageDescription='用于连接兼容的蓝牙游戏控制器。你可以拒绝授权并继续使用触控操作。',
                NSCameraUsageDescription='游戏不使用相机；底层多媒体库包含相机接口。如果系统请求相机权限，你可以拒绝，不影响游戏。',
                CFBundleSupportedPlatforms=['iPhoneOS'], UIRequiredDeviceCapabilities=['arm64'],
                **metadata)
    (app / 'Info.plist').write_bytes(plistlib.dumps(info))
    shutil.copy2(ROOT / 'platform/ios/game/PrivacyInfo.xcprivacy', app)
    # The supplied app has a local development signature; replace it only in the copy.
    run('xcrun', 'strip', '-S', app / 'ReFrozenIOS')
    shutil.copy2(a.profile, app / 'embedded.mobileprovision')
    signed_ent = dict(ent)
    signed_ent['keychain-access-groups'] = [TEAM + '.' + BUNDLE]
    ent_path = a.output / 'entitlements.plist'
    ent_path.write_bytes(plistlib.dumps(signed_ent))
    run('codesign','--force','--sign',a.identity,'--entitlements',ent_path,
        '--generate-entitlement-der',app)
    run('codesign','--verify','--strict','--verbose=2',app)
    ipa = a.output / f'Nuke-War-0.1.0-{a.build}.ipa'
    # Finder/download metadata must not become AppleDouble payload sidecars.
    run('ditto','--norsrc','--noextattr','-c','-k','--keepParent',app.parent,ipa)
    manifest = {str(f.relative_to(app)): hashlib.sha256(f.read_bytes()).hexdigest()
                for f in sorted(app.rglob('*')) if f.is_file()}
    report = dict(bundle=BUNDLE, build=a.build, source_app=str(a.app.resolve()),
                  source_executable_sha256=hashlib.sha256((a.app/'ReFrozenIOS').read_bytes()).hexdigest(),
                  ipa_sha256=hashlib.sha256(ipa.read_bytes()).hexdigest(), files=manifest,
                  upload_status='not uploaded', toolchain_metadata=metadata,
                  launch_preflight_scope=launch_stamp['host_preflight_scope'],
                  runtime_exception_gate=launch_stamp.get('runtime_exception_gate'),
                  payload_note='Statically linked generated game logic; no original PE/MPQ/keys/maps/saves bundled.')
    (a.output/'package-report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(ipa.resolve())


if __name__ == '__main__':
    main()
