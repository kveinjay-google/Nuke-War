#!/usr/bin/env python3
"""Sign and inspect only this project's built UI-test runner; never installs/tests."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import plistlib
import shutil
import subprocess
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'build/ios-game-acceptance'
PRODUCTS=OUT/'DerivedData/Build/Products'
APP=PRODUCTS/'Debug-iphoneos/ReFrozenGameAcceptance-Runner.app'
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--device-udid',required=True,help='Explicit authorized target UDID')
parser.add_argument('--profile',required=True,type=Path,help='Existing development profile')
parser.add_argument('--identity',required=True,help='SHA-1 of matching signing identity')
args=parser.parse_args()
PROFILE=args.profile
IDENTITY=args.identity.upper()
info=plistlib.loads((APP/'Info.plist').read_bytes())
assert info['CFBundleIdentifier']=='org.refrozen.local.kevin.gameacceptance.xctrunner'
assert set(info['UIDeviceFamily'])=={1,2},'runner must support the explicitly selected iPhone or iPad'
profile=plistlib.loads(subprocess.check_output(['security','cms','-D','-i',str(PROFILE)]))
spec=importlib.util.spec_from_file_location('policy',ROOT/'scripts/ios/sign_probe.py');policy=importlib.util.module_from_spec(spec);spec.loader.exec_module(policy)
ent=policy.signing_entitlements(profile,info['CFBundleIdentifier'],args.device_udid)
assert ent.get('get-task-allow') is True
assert len(profile['TeamIdentifier']) == 1
assert IDENTITY in subprocess.check_output(['security','find-identity','-v','-p','codesigning'],text=True)
assert IDENTITY in [hashlib.sha1(c).hexdigest().upper() for c in profile['DeveloperCertificates']]
ent_path=OUT/'runner-entitlements.plist';ent_path.write_bytes(plistlib.dumps(ent))
# Sign nested code inside-out; do not use --deep to guess signing order.
nested=[p for p in APP.rglob('*') if p.suffix in ['.framework','.dylib','.xctest']]
for code in sorted(nested,key=lambda p:len(p.parts),reverse=True):
    subprocess.run(['codesign','--force','--sign',IDENTITY,'--generate-entitlement-der',str(code)],check=True)
shutil.copy2(PROFILE,APP/'embedded.mobileprovision')
subprocess.run(['codesign','--force','--sign',IDENTITY,'--entitlements',str(ent_path),'--generate-entitlement-der',str(APP)],check=True)
subprocess.run(['codesign','--verify','--deep','--strict','--verbose=2',str(APP)],check=True)
runfiles=list(PRODUCTS.glob('ReFrozenGameAcceptance_*.xctestrun'));assert len(runfiles)==1
run=plistlib.loads(runfiles[0].read_bytes());test=run['ReFrozenGameAcceptance']
assert test['UseUITargetAppProvidedByTests'] is True
assert test['IsUITestBundle'] is True and test['IsXCTRunnerHostedTestBundle'] is True
assert test['TestHostBundleIdentifier']==info['CFBundleIdentifier']
assert all('ReFrozenGameAcceptance' in p for p in test['DependentProductPaths'])
assert not test.get('UITargetAppPath') and not test.get('UITargetAppBundleIdentifier')
exe=APP/info['CFBundleExecutable']
load=subprocess.check_output(['xcrun','vtool','-show-build',str(exe)],text=True)
assert 'IOS' in load and 'IOSSIMULATOR' not in load
plugin=APP/'PlugIns/ReFrozenGameAcceptance.xctest/ReFrozenGameAcceptance'
for name in [b'test01HomeIconColdLaunch',b'test02BootyBayWorkerTouch']:
    assert name in plugin.read_bytes(),name
report={'schema':'refrozen.external-game-ui-test-build.v1','built':True,'signed':True,'signature_verified_deep':True,
 'device_families':info['UIDeviceFamily'],
 'device_run':False,'installed':False,'game_modified':False,'host_app_dependency':False,
 'runner_bundle':info['CFBundleIdentifier'],'test_bundle':'org.refrozen.local.kevin.gameacceptance',
 'target_external_app':'org.refrozen.local.kevin.game','device_udid':args.device_udid,'profile_uuid':profile['UUID'],
 'signing_identity_sha1':IDENTITY,'runner':str(APP),'xctestrun':str(runfiles[0]),
 'runner_executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),
 'test_plugin_sha256':hashlib.sha256(plugin.read_bytes()).hexdigest(),
 'build_xcresult':(OUT/'latest-build-xcresult.txt').read_text().strip(),
 'test_source_sha256':hashlib.sha256((ROOT/'platform/ios/game-acceptance/Tests/GameAcceptanceTests.swift').read_bytes()).hexdigest(),
 'test_sources_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/'platform/ios/game-acceptance/Tests').glob('*.swift'))},
 'tests':['test01HomeIconColdLaunch','test02BootyBayWorkerTouch'],
 'assertion_scope':'foreground and normal UI actions; economy tests additionally check original HUD balances; screenshot review and full match acceptance remain required'}
(OUT/'build-report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
