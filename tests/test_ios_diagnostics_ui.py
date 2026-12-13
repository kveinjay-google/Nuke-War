#!/usr/bin/env python3
"""Actual launcher export after an abrupt process exit. Explicit simulator only."""
from pathlib import Path
import argparse
import json
import os
import plistlib
import shutil
import sys
import subprocess
import time
import tempfile
import uuid

ROOT=Path(os.environ.get('REFROZEN_ROOT',Path(__file__).resolve().parents[1]))
SOURCE=Path(os.environ.get('REFROZEN_DIAGNOSTIC_SOURCE',ROOT/'platform/ios/game'))
p=argparse.ArgumentParser()
p.add_argument('--simulator',default=os.environ.get('REFROZEN_TEST_SIMULATOR'),required=not os.environ.get('REFROZEN_TEST_SIMULATOR'))
p.add_argument('--language',choices=['zh','en'],default='en')
a=p.parse_args()
out=ROOT/'build/mouse-placement-diagnostics'/('ui-'+a.language)
out.mkdir(parents=True,exist_ok=True)
app=out/'DiagnosticTest.app';app.mkdir(exist_ok=True)
bundle='org.refrozen.local.kevin.diagnostics-test'
def run(command,timeout=40):
    result=subprocess.run(command,capture_output=True,text=True,timeout=timeout)
    with (out/'commands.log').open('a') as log:log.write(repr(command)+'\n'+result.stdout+result.stderr+'\n')
    result.check_returncode()
    return result.stdout.strip()
sdk=run(['xcrun','--sdk','iphonesimulator','--show-sdk-path'])
storm=Path(os.environ.get('REFROZEN_SIM_STORM_BUILD',ROOT/'build/import-ui-sim-zh/storm-build'))
assert (storm/'_deps/map_stormlib-build/libstorm.a').is_file(),'Run test_ios_game_import_ui.py first or set REFROZEN_SIM_STORM_BUILD'
run(['xcrun','clang++','-std=c++20','-O2','-fobjc-arc','-target','arm64-apple-ios16.0-simulator',
     '-isysroot',sdk,'-Wno-deprecated-declarations','-I'+str(SOURCE),
     '-I'+str(ROOT/'tools/x86recomp/src'),
     str(ROOT/'tests/ios/diagnostics-ui/Harness.mm'),str(SOURCE/'Diagnostics.mm'),
     '-I'+str(storm/'_deps/map_stormlib-src/src'),str(storm/'_deps/map_stormlib-build/libstorm.a'),'-lbz2','-lz','-framework','CoreGraphics','-framework','QuartzCore','-framework','UIKit','-framework','Foundation','-framework','UniformTypeIdentifiers',
     '-o',str(app/'DiagnosticTest')],60)
(app/'Info.plist').write_bytes(plistlib.dumps(dict(CFBundleExecutable='DiagnosticTest',CFBundleIdentifier=bundle,
    CFBundleName='DiagnosticTest',CFBundleVersion='1',CFBundlePackageType='APPL',MinimumOSVersion='16.0',
    UIDeviceFamily=[1,2],UISupportedInterfaceOrientations=['UIInterfaceOrientationLandscapeLeft',
    'UIInterfaceOrientationLandscapeRight'],UIRequiresFullScreen=True,UILaunchScreen={})))
shutil.copy2(ROOT/'platform/ios/game/LauncherArt/frozen-citadel.png',app/'frozen-citadel.png')
run(['codesign','--force','--sign','-',str(app)])
run(['xcrun','simctl','bootstatus',a.simulator,'-b'],180)
run(['xcrun','simctl','install',a.simulator,str(app)])
container=Path(run(['xcrun','simctl','get_app_container',a.simulator,bundle,'data']))
run_id=uuid.uuid4().hex
peak=0
def await_file(path,pid,seconds):
    global peak
    start=time.monotonic()
    while time.monotonic()-start<seconds:
        # The crash phase is expected to exit between samples. ps may lose
        # that race even after kill(0), so an ended process is not a test error.
        sample=subprocess.run(['ps','-M','-p',str(pid)],capture_output=True,text=True,timeout=5)
        threads=sample.stdout.splitlines() if sample.returncode==0 else []
        peak=max(peak,max(0,len(threads)-1))
        if peak>32:raise RuntimeError('diagnostic test exceeded 32 threads')
        if path.exists():return
        time.sleep(.2)
    raise TimeoutError(str(path))
try:
    launch=run(['xcrun','simctl','launch',a.simulator,bundle,'crash',run_id]);pid=int(launch.rsplit(':',1)[1])
    await_file(container/'Documents'/(run_id+'-crash'),pid,10)
    for _ in range(30):
        if subprocess.run(['kill','-0',str(pid)],capture_output=True).returncode:break
        time.sleep(.1)
    else:raise AssertionError('abrupt-exit fixture still running')
    launch=run(['xcrun','simctl','launch',a.simulator,bundle,'-AppleLanguages','('+a.language+')','share',run_id]);pid=int(launch.rsplit(':',1)[1])
    path=container/'Documents'/(run_id+'-result.json')
    await_file(path,pid,30)
    data=json.loads(path.read_text())
    for key in ['sheet','anchor','previous_session','private_excluded','phases','localized','runtime_reports','native_entries']:
        if not data[key]:
            print('FAIL '+key,flush=True)
            sys.exit(1)
    data.update(peak_threads=peak,simulator=a.simulator,language=a.language)
    (out/'result.json').write_text(json.dumps(data,indent=2)+'\n')
    # Export is retained as a synthetic test artifact, contains no real game data.
    shutil.copy2(container/'Library/Caches/Nuke-War-diagnostics.txt',out/'export.txt')
    screenshot=container/'Documents'/(run_id+'-sheet.png')
    for _ in range(20):
        if screenshot.exists():break
        time.sleep(.1)
    time.sleep(.8)
    # Simulator helpers cannot write directly to this external workspace.
    with tempfile.TemporaryDirectory(prefix='nukewar-diagnostics-screen-') as temporary:
        captured=Path(temporary)/'share-sheet.png'
        run(['xcrun','simctl','io',a.simulator,'screenshot',str(captured)],20)
        shutil.copy2(captured,out/'share-sheet.png')
    print(json.dumps(data,indent=2))
finally:
    subprocess.run(['xcrun','simctl','terminate',a.simulator,bundle],capture_output=True,timeout=20)
