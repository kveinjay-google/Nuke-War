#!/usr/bin/env python3
"""Simulator UI integration with synthetic game data and optional real campaign. Never uses a real device."""
from pathlib import Path
import argparse,json,os,plistlib,re,shutil,subprocess,tempfile,time,uuid,zipfile,runpy,struct
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--simulator',default=os.environ.get('REFROZEN_TEST_SIMULATOR'),required=not os.environ.get('REFROZEN_TEST_SIMULATOR'));p.add_argument('--language',choices=['zh','en'],default='en');p.add_argument('--campaign',type=Path);p.add_argument('--out',type=Path);a=p.parse_args()
if not re.fullmatch(r'[0-9A-Fa-f-]{36}',a.simulator):p.error('explicit simulator UUID required')
out=(a.out or ROOT/'build'/('import-ui-sim-'+a.language)).resolve();out.mkdir(parents=True,exist_ok=True)
bundle='org.refrozen.local.kevin.import-uitest';app=out/'ReFrozenImportUITest.app';app.mkdir(exist_ok=True)
def run(args,timeout=30):
 r=subprocess.run(args,capture_output=True,text=True,timeout=timeout)
 with (out/'commands.log').open('a') as f:f.write(repr(args)+'\n'+r.stdout+r.stderr+'\n')
 r.check_returncode();return r.stdout.strip()
sdk=run(['xcrun','--sdk','iphonesimulator','--show-sdk-path'])
storm_project=out/'storm-project';storm_project.mkdir(exist_ok=True)
(storm_project/'CMakeLists.txt').write_text(
 'cmake_minimum_required(VERSION 3.25)\nproject(MapImportUISupport LANGUAGES C CXX)\n'
 f'include("{ROOT}/platform/ios/game/MapStormLib.cmake")\n')
storm_build=out/'storm-build'
run(['cmake','-S',str(storm_project),'-B',str(storm_build),'-G','Ninja',
     '-DCMAKE_SYSTEM_NAME=iOS','-DCMAKE_OSX_SYSROOT='+sdk,
     '-DCMAKE_OSX_ARCHITECTURES=arm64','-DCMAKE_OSX_DEPLOYMENT_TARGET=16.0',
     '-DCMAKE_BUILD_TYPE=Release','-DCMAKE_TRY_COMPILE_TARGET_TYPE=STATIC_LIBRARY'],120)
run(['cmake','--build',str(storm_build),'--target','storm','--parallel','2'],180)
storm_include=storm_build/'_deps/map_stormlib-src/src'
storm_archive=storm_build/'_deps/map_stormlib-build/libstorm.a'
run(['xcrun','--sdk','iphonesimulator','clang++','-std=c++20','-O2','-fobjc-arc','-target','arm64-apple-ios16.0-simulator','-isysroot',sdk,'-Wno-deprecated-declarations','-I'+str(ROOT/'platform/ios/game'),'-I'+str(ROOT/'tools/x86recomp/src'),str(ROOT/'tests/ios/import-ui/Harness.mm'),str(ROOT/'platform/ios/game/Diagnostics.mm'),'-I'+str(storm_include),str(storm_archive),'-lbz2','-lz','-framework','UIKit','-framework','Foundation','-framework','UniformTypeIdentifiers','-framework','CoreGraphics','-framework','QuartzCore','-o',str(app/'ImportUITest')])
(app/'Info.plist').write_bytes(plistlib.dumps(dict(CFBundleExecutable='ImportUITest',CFBundleIdentifier=bundle,CFBundleName='ImportUITest',CFBundlePackageType='APPL',CFBundleVersion='1',MinimumOSVersion='16.0',UIDeviceFamily=[1,2],UISupportedInterfaceOrientations=['UIInterfaceOrientationLandscapeLeft','UIInterfaceOrientationLandscapeRight'],UIRequiresFullScreen=True,UILaunchScreen={})))
names=runpy.run_path(str(ROOT/'tests/test_ios_game_data_validation.py'))['NAMES']
with zipfile.ZipFile(app/'fixture.zip','w',compression=zipfile.ZIP_DEFLATED) as archive:
 for name in names:archive.writestr('Warcraft/'+name,'synthetic input '+name)
 archive.writestr('Warcraft/Maps/Test.w3x','synthetic map')
with zipfile.ZipFile(app/'maps-fixture.zip','w',compression=zipfile.ZIP_DEFLATED) as archive:
 archive.writestr('Pack/Standalone.w3x',b'HM3W'+bytes(508)+b'MPQ\x1b'+struct.pack('<III',16,512,16)+bytes(496)+b'MPQ\x1a'+struct.pack('<IIHHIIII',32,32,0,3,32,32,0,0))
 archive.writestr('unneeded.txt','must not be imported')
if a.campaign:shutil.copy2(a.campaign,app/'campaign-real.w3n')
shutil.copy2(ROOT/'platform/ios/game/LauncherArt/frozen-citadel.png',app/'frozen-citadel.png')
shutil.copy2(ROOT/'platform/ios/game/LauncherArt/gesture-guide-atlas.png',app/'gesture-guide-atlas.png')
shutil.copytree(ROOT/'platform/ios/game/LauncherLegal',app/'LauncherLegal',dirs_exist_ok=True)
run(['codesign','--force','--sign','-',str(app)])
run(['xcrun','simctl','bootstatus',a.simulator,'-b'],180)
run(['xcrun','simctl','install',a.simulator,str(app)])
run_id=str(uuid.uuid4());launch=run(['xcrun','simctl','launch',a.simulator,bundle,'-AppleLanguages','('+a.language+')',run_id]);pid=int(launch.rsplit(':',1)[1].strip())
peak=0;start=time.monotonic();captured=False;recovery_captured=False
try:
 container=Path(run(['xcrun','simctl','get_app_container',a.simulator,bundle,'data']));result=container/'Documents'/('ui-test-result-'+run_id+'.json')
 while time.monotonic()-start<90:
  ps=subprocess.run(['ps','-M','-p',str(pid)],capture_output=True,text=True,timeout=5);threads=max(0,len(ps.stdout.splitlines())-1);peak=max(peak,threads)
  if threads>32:raise RuntimeError(f'test app thread ceiling exceeded: {threads}>32')
  recovery=container/'Documents'/('ui-test-recovery-'+run_id)
  if recovery.exists() and not recovery_captured:
   layout=json.loads(recovery.read_text());w=layout['screen_width'];h=layout['screen_height']
   assert abs(layout['panel_x']+layout['panel_width']/2-w/2)<2,'recovery panel not centered'
   assert layout['panel_x']>=0 and layout['panel_y']>=0 and layout['panel_x']+layout['panel_width']<=w and layout['panel_y']+layout['panel_height']<=h,'recovery panel overflow'
   assert layout['footer_height']>=44 and layout['footer_y']+layout['footer_height']<=h,'recovery footer unusable'
   temp=Path(tempfile.mkdtemp(prefix='refrozen-recovery-ui-'))/'screen.png'
   run(['xcrun','simctl','io',a.simulator,'screenshot',str(temp)],15);shutil.copy2(temp,out/'recovery.png')
   (out/'recovery-layout.json').write_text(json.dumps(layout,indent=2)+'\n')
   (container/'Documents'/('ui-test-recovery-continue-'+run_id)).write_text('captured\n');recovery_captured=True
  if result.exists():
   data=json.loads(result.read_text());assert data['run_id']==run_id
   if not captured:
    # simctl service may lack external-volume access. Capture locally, then copy.
    temp=Path(tempfile.mkdtemp(prefix='refrozen-import-ui-'))/'screen.png'
    run(['xcrun','simctl','io',a.simulator,'screenshot',str(temp)],15);shutil.copy2(temp,out/'screen.png');captured=True
    (container/'Documents'/('ui-test-continue-'+run_id)).write_text('screenshot captured\n')
   if data.get('resumed'):break
  time.sleep(.2)
 else:raise TimeoutError('synthetic import UI did not return within 90 seconds')
 if data.get('failure'):
  print('FAIL '+data['failure']+' '+json.dumps(data),flush=True)
  raise AssertionError(data['failure'])
 for name in ['standalone_map_imported','pages_checked','offline_licenses_checked','active_data_valid','failed_retry_preserved_start','recovery_pages','synthetic_only','map_copied','start_enabled','old_save_retained','cancel_hidden','layout_widths_valid','resumed']:assert data[name],name
 if a.campaign:assert data['real_campaign_imported'],'real campaign import callback'
 rects=data['rects'];assert rects,'resource layout was not measured'
 for r in rects:
  assert 0<=r['x'] and r['x']+r['width']<=data['screen_width'],'horizontal overflow'
  for other in rects:
   if other is r:continue
   assert min(r['x']+r['width'],other['x']+other['width'])<=max(r['x'],other['x'])+.1 or min(r['y']+r['height'],other['y']+other['height'])<=max(r['y'],other['y'])+.1,'overlap'
  if r['class']=='UIButton':assert r['height']>=44,'touch target too small'
 for name in ['launcher-initial.png','launcher-ready.png','launcher-home-ready.png','launcher-license-reader.png']+['launcher-page-'+page+'.png' for page in ['home','resources','help','about','licenses']]:shutil.copy2(container/'Documents'/name,out/name)
 data.update(peak_threads=peak,elapsed_seconds=time.monotonic()-start,simulator=a.simulator,language=a.language)
 (out/'result.json').write_text(json.dumps(data,indent=2)+'\n');print(json.dumps(data,indent=2))
finally:
 subprocess.run(['xcrun','simctl','terminate',a.simulator,bundle],capture_output=True,timeout=15)
