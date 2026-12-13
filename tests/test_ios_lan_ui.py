#!/usr/bin/env python3
"""Production launcher and LAN modal; dedicated explicit simulator only."""
from pathlib import Path
import os,argparse,json,plistlib,subprocess,time,uuid,shutil,tempfile
r=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--simulator',required=True);p.add_argument('--language',choices=['zh','en'],required=True);a=p.parse_args()
o=r/'build/lan-investigation'/('panel-'+a.simulator[:8]+'-'+a.language);o.mkdir(parents=True,exist_ok=True)
app=o/'LanUI.app';app.mkdir(exist_ok=True);bundle='org.refrozen.local.kevin.lan-ui.'+uuid.uuid4().hex[:8]
def run(cmd,t=30):
 c=subprocess.run(cmd,capture_output=True,text=True,timeout=t);(o/'commands.log').open('a').write(repr(cmd)+'\n'+c.stdout+c.stderr);c.check_returncode();return c.stdout.strip()
storm=Path(os.environ.get('REFROZEN_SIM_STORM_BUILD',r/'build/import-ui-sim-zh/storm-build'))
assert (storm/'_deps/map_stormlib-build/libstorm.a').is_file(),'Run test_ios_game_import_ui.py first or set REFROZEN_SIM_STORM_BUILD'
sdk=run(['xcrun','--sdk','iphonesimulator','--show-sdk-path'])
run(['xcrun','clang++','-std=c++20','-O2','-fobjc-arc','-target','arm64-apple-ios16.0-simulator','-isysroot',sdk,'-Wno-deprecated-declarations','-I'+str(r/'platform/ios/game'),'-I'+str(r/'tools/x86recomp/src'),str(r/'tests/ios/lan-ui/Harness.mm'),str(r/'platform/ios/game/Diagnostics.mm'),'-I'+str(storm/'_deps/map_stormlib-src/src'),str(storm/'_deps/map_stormlib-build/libstorm.a'),'-lbz2','-lz','-framework','QuartzCore','-framework','UIKit','-framework','Foundation','-framework','CoreGraphics','-framework','UniformTypeIdentifiers','-o',str(app/'LanUI')],60)
(app/'Info.plist').write_bytes(plistlib.dumps(dict(CFBundleExecutable='LanUI',CFBundleIdentifier=bundle,CFBundleName='LanUI',CFBundlePackageType='APPL',CFBundleVersion='1',MinimumOSVersion='16.0',UIDeviceFamily=[1,2],UISupportedInterfaceOrientations=['UIInterfaceOrientationLandscapeLeft','UIInterfaceOrientationLandscapeRight'],UIRequiresFullScreen=True,UILaunchScreen={})))
shutil.copy2(r/'platform/ios/game/LauncherArt/frozen-citadel.png',app/'frozen-citadel.png')
run(['codesign','--force','--sign','-',str(app)]);run(['xcrun','simctl','bootstatus',a.simulator,'-b'],180);run(['xcrun','simctl','install',a.simulator,str(app)])
launch=run(['xcrun','simctl','launch',a.simulator,bundle,'-AppleLanguages','('+a.language+')']);pid=int(launch.rsplit(':',1)[1])
try:
 container=Path(run(['xcrun','simctl','get_app_container',a.simulator,bundle,'data']));deadline=time.monotonic()+25;peak=0
 while time.monotonic()<deadline:
  threads=max(0,len(run(['ps','-M','-p',str(pid)]).splitlines())-1);peak=max(peak,threads);assert threads<=32,'thread ceiling'
  path=container/'Documents/lan-result.json'
  if path.exists():break
  time.sleep(.2)
 else:raise TimeoutError('LAN panel test timed out')
 result=json.loads(path.read_text());result.update(peak_threads=peak,simulator=a.simulator,language=a.language);(o/'result.json').write_text(json.dumps(result,indent=2)+'\n')
 shutil.copy2(container/'Documents/lan-panel.png',o/'panel.png');print(result);assert result['pass'],result
finally:run(['xcrun','simctl','terminate',a.simulator,bundle])
