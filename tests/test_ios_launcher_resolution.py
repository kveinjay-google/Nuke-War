#!/usr/bin/env python3
"""Run the real launcher settings in a specified, isolated simulator at -O2."""
import argparse
from pathlib import Path
import os, plistlib, shutil, subprocess, time

ROOT=Path(os.environ.get('REFROZEN_ROOT',Path(__file__).resolve().parents[1]))
p=argparse.ArgumentParser();p.add_argument('--simulator',required=True);p.add_argument('--language',choices=['zh','en'],default='en');a=p.parse_args()
out=ROOT/'build/launcher-resolution'/a.simulator/a.language;out.mkdir(parents=True,exist_ok=True)
app=out/'ResolutionTest.app';app.mkdir(exist_ok=True)
bundle='org.refrozen.local.public.resolution-test'
def run(args,timeout=60):
    result=subprocess.run(list(map(str,args)),capture_output=True,text=True,timeout=timeout)
    with (out/'commands.log').open('a') as log:log.write(repr(args)+'\n'+result.stdout+result.stderr+'\n')
    result.check_returncode();return result.stdout.strip()
sdk=run(['xcrun','--sdk','iphonesimulator','--show-sdk-path'])
# Reuse the existing pinned simulator archive; bootstrap it on a clean cache.
storm=ROOT/'build/map-compat/ui-auto-en/storm-build'
if not (storm/'_deps/map_stormlib-build/libstorm.a').exists():
    project=out/'storm-project';project.mkdir(exist_ok=True)
    (project/'CMakeLists.txt').write_text('cmake_minimum_required(VERSION 3.25)\nproject(ResolutionTestSupport LANGUAGES C CXX)\n'+f'include("{ROOT}/platform/ios/game/MapStormLib.cmake")\n')
    storm=out/'storm-build'
    run(['cmake','-S',project,'-B',storm,'-G','Ninja','-DCMAKE_SYSTEM_NAME=iOS','-DCMAKE_OSX_SYSROOT='+sdk,'-DCMAKE_OSX_ARCHITECTURES=arm64','-DCMAKE_OSX_DEPLOYMENT_TARGET=16.0','-DCMAKE_BUILD_TYPE=Release','-DCMAKE_TRY_COMPILE_TARGET_TYPE=STATIC_LIBRARY'],120)
    run(['cmake','--build',storm,'--target','storm','--parallel','2'],180)
run(['xcrun','clang++','-std=c++20','-O2','-fobjc-arc','-target','arm64-apple-ios16.0-simulator',
     '-isysroot',sdk,'-Wno-deprecated-declarations','-I'+str(ROOT/'platform/ios/game'),'-I'+str(ROOT/'tools/x86recomp/src'),
     '-I'+str(storm/'_deps/map_stormlib-src/src'),
     ROOT/'tests/ios/launcher_resolution.mm',ROOT/'platform/ios/game/Diagnostics.mm',
     storm/'_deps/map_stormlib-build/libstorm.a',
     '-lz','-lbz2','-framework','UIKit','-framework','CoreGraphics','-framework','QuartzCore','-framework','Foundation','-framework','UniformTypeIdentifiers','-o',app/'ResolutionTest'])
(app/'Info.plist').write_bytes(plistlib.dumps(dict(CFBundleExecutable='ResolutionTest',CFBundleIdentifier=bundle,CFBundleName='ResolutionTest',CFBundleVersion='1',CFBundlePackageType='APPL',MinimumOSVersion='16.0',UIDeviceFamily=[1,2],UISupportedInterfaceOrientations=['UIInterfaceOrientationLandscapeLeft','UIInterfaceOrientationLandscapeRight'],UIRequiresFullScreen=True,UILaunchScreen={})))
shutil.copy2(ROOT/'platform/ios/game/LauncherArt/frozen-citadel.png',app/'frozen-citadel.png')
run(['codesign','--force','--sign','-',app]);run(['xcrun','simctl','bootstatus',a.simulator,'-b'],180)
run(['xcrun','simctl','install',a.simulator,app])
container=Path(run(['xcrun','simctl','get_app_container',a.simulator,bundle,'data']))
try:
    result=container/'Documents/result.txt';original=result.stat().st_mtime_ns if result.exists() else 0
    launch=run(['xcrun','simctl','launch','--terminate-running-process',a.simulator,bundle,'-AppleLanguages','('+a.language+')'])
    pid=int(launch.rsplit(':',1)[1]);peak=0
    for _ in range(100):
        if result.exists() and result.stat().st_mtime_ns!=original:break
        proc=subprocess.run(['ps','-M','-p',str(pid)],capture_output=True,text=True,timeout=5)
        if proc.returncode:raise AssertionError('launcher UI test exited; inspect simulator crash report')
        peak=max(peak,len(proc.stdout.splitlines())-1)
        if peak>32:raise RuntimeError('launcher UI test exceeds 32-thread ceiling')
        if result.exists() and result.stat().st_mtime_ns!=original:break
        time.sleep(.2)
    else:raise TimeoutError('launcher resolution result missing')
    shutil.copy2(result,out/'result.txt')
    assert result.read_text().startswith('PASS '),result.read_text()
    media=out/'media';media.mkdir(parents=True,exist_ok=True)
    shutil.copy2(container/'Documents/resolution.png',media/(a.simulator+'-'+a.language+'.png'))
    print(result.read_text()+f'; peak_threads={peak}; simulator={a.simulator}; language={a.language}')
finally:
    subprocess.run(['xcrun','simctl','terminate',a.simulator,bundle],capture_output=True,timeout=20)
