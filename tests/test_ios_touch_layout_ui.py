#!/usr/bin/env python3
"""Simulator-only integration of production TouchControls.mm (no game runtime)."""
from pathlib import Path
import argparse,json,plistlib,subprocess,time,shutil,tempfile,os,sys,hashlib
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--simulator',required=True);p.add_argument('--fixtures',type=Path,required=True);p.add_argument('--language',choices=['zh','en'],default='zh');p.add_argument('--production-bridge',action='store_true');p.add_argument('--text-prompt',action='store_true');p.add_argument('--text-interaction',action='store_true');p.add_argument('--chat-interaction',action='store_true');p.add_argument('--chat-edge-cases',action='store_true');p.add_argument('--hardware-refresh',action='store_true');p.add_argument('--palette-interaction',action='store_true');p.add_argument('--portraits',action='store_true');p.add_argument('--hero-skills',action='store_true');p.add_argument('--menu-controls',action='store_true');p.add_argument('--settings-pages',action='store_true');p.add_argument('--inventory',action='store_true');p.add_argument('--display-refresh',action='store_true');p.add_argument('--compile-only',action='store_true');a=p.parse_args()
if a.chat_edge_cases:a.chat_interaction=True
if sum((a.text_prompt,a.text_interaction,a.chat_interaction,a.hardware_refresh,a.palette_interaction,a.portraits,a.hero_skills,a.menu_controls,a.settings_pages,a.inventory,a.display_refresh))>1:p.error('choose one isolated fixture mode')
if (a.hardware_refresh or a.chat_interaction or a.portraits or a.inventory) and not a.production_bridge:p.error('hardware/chat/portrait fixture requires --production-bridge')
def run(cmd,timeout=45):
 result=subprocess.run(cmd,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=timeout)
 if result.returncode:print(result.stdout,flush=True)
 result.check_returncode();return result.stdout.strip()
devices=json.loads(run(['xcrun','simctl','list','devices','available','-j']))
assert any(d['udid']==a.simulator for ds in devices['devices'].values() for d in ds),'explicit simulator required'
out=ROOT/'build'/('touch-layout-ui-'+a.simulator[:8]+'-'+a.language+('-bridge' if a.production_bridge else '')+('-text' if a.text_prompt else '')+('-text-actions' if a.text_interaction else '')+('-hardware' if a.hardware_refresh else '')+('-chat' if a.chat_interaction else '')+('-edges' if a.chat_edge_cases else '')+('-palette' if a.palette_interaction else '')+('-portraits' if a.portraits else '')+('-hero' if a.hero_skills else '')+('-menu' if a.menu_controls else '')+('-settings' if a.settings_pages else '')+('-inventory' if a.inventory else '')+('-display' if a.display_refresh else ''));out.mkdir(parents=True,exist_ok=True)
app=out/'LayoutTest.app';app.mkdir(exist_ok=True);bundle='org.refrozen.local.touch-layout-test'
shutil.copy2(ROOT/'platform/ios/game/LauncherArt/gesture-guide-atlas.png',app/'gesture-guide-atlas.png')
sdk=run(['xcrun','--sdk','iphonesimulator','--show-sdk-path'])
cmd=['xcrun','--sdk','iphonesimulator','clang++','-std=c++20','-O2','-fobjc-arc','-target','arm64-apple-ios16.0-simulator','-isysroot',sdk,'-Wno-deprecated-declarations']
if not a.production_bridge:cmd+=['-DREFROZEN_IOS=1']
if a.inventory:cmd+=['-DRF_TEST_INVENTORY=1']
if a.menu_controls:cmd+=['-DRF_TEST_MENU_CONTROLS=1']
if a.settings_pages:cmd+=['-DRF_TEST_SETTINGS_PAGES=1']
if a.hero_skills:cmd+=['-DRF_TEST_HERO_SKILLS=1']
if a.display_refresh:cmd+=['-DRF_TEST_DISPLAY_REFRESH=1']
if a.portraits:cmd+=['-DRF_TEST_PORTRAITS=1']
if a.text_prompt:cmd+=['-DRF_TEST_TEXT_PROMPT=1']
if a.text_interaction or a.chat_interaction:cmd+=['-DRF_TEST_TEXT_INTERACTION=1']
if a.chat_interaction:cmd+=['-DRF_TEST_CHAT_INTERACTION=1']
if a.chat_edge_cases:cmd+=['-DRF_TEST_CHAT_EDGE_CASES=1']
if a.hardware_refresh:cmd+=['-DRF_TEST_HARDWARE_REFRESH=1']
if a.palette_interaction:cmd+=['-DRF_TEST_PALETTE_INTERACTION=1']
if a.production_bridge:
 shim=out/'shim';(shim/'runtime/gfx').mkdir(parents=True,exist_ok=True)
 (shim/'runtime/runtime.h').write_text('#pragma once\n#include "runtime/ctx.h"\n#include <initializer_list>\nnamespace recomp {struct Process;extern Process* g_proc;const char* Env(const char*);uint32_t Rd32(uint32_t);void Wr32(uint32_t,uint32_t);uint32_t CallGuest(Ctx&,uint32_t,std::initializer_list<uint32_t>);bool EvalGuestExpr(const char*,uint32_t*);}\n')
 (shim/'runtime/gfx/device.h').write_text('#pragma once\n#include <cstdint>\n#include <memory>\nstruct SDL_Window;\nnamespace recomp::gfx {struct Rect {int left,top,right,bottom;};enum class Format{X8R8G8B8};enum class Backend{};struct Device{virtual ~Device()=default;std::shared_ptr<const void> life=std::make_shared<int>(0);std::weak_ptr<const void> ReadBackLifetime()const{return life;}virtual uint32_t StartReadBack(const Rect&)=0;virtual bool ReadBackReady(uint32_t)=0;virtual void FinishReadBack(uint32_t,void*,uint32_t,Format)=0;virtual void ReadBack(const Rect&,void*,uint32_t,Format)=0;};struct Presentation {int src_w,src_h,out_w,out_h;Rect rect;};Presentation LastPresentation();}\n')
 cmd+=['-DRF_POPUP_PRODUCTION_BRIDGE=1','-I'+str(shim),'-I'+str(ROOT/'tests/ios')]
cmd+=['-I'+os.environ.get('REFROZEN_TOUCH_SOURCE',str(ROOT/'platform/ios/game'))]
cmd+=['-I'+str(ROOT/x) for x in ['platform/ios/game','tools/x86recomp/src','tools/ios-media/include']]
cmd+=[str(ROOT/'tests/ios/touch-layout-ui'/x) for x in ['Harness.mm','Stubs.cpp']]
cmd+=[str(Path(os.environ.get('REFROZEN_TOUCH_SOURCE',ROOT/'platform/ios/game'))/'CheatActionButton.mm')]
if a.production_bridge:cmd+=[str(Path(os.environ.get('REFROZEN_TOUCH_SOURCE',ROOT/'platform/ios/game'))/'CommandPopup.cpp')]
for fw in ['UIKit','Foundation','CoreGraphics','GameController','QuartzCore','AudioToolbox']:cmd+=['-framework',fw]
cmd+=['-o',str(app/'LayoutTest')]
(out/'compile-argv.json').write_text(json.dumps(dict(argv=cmd,source_sha256={
 str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in [
 ROOT/'tests/ios/touch-layout-ui/Harness.mm',ROOT/'tests/ios/touch-layout-ui/Stubs.cpp',
 ROOT/'tests/ios/touch-layout-ui/InventoryTests.inc',
 ROOT/'tests/ios/touch-layout-ui/DisplayRefreshTests.inc',
 Path(os.environ.get('REFROZEN_TOUCH_SOURCE',ROOT/'platform/ios/game'))/'InventoryActionsPanel.inc',
 Path(os.environ.get('REFROZEN_TOUCH_SOURCE',ROOT/'platform/ios/game'))/'TouchButtonArtwork.h',
 Path(os.environ.get('REFROZEN_TOUCH_SOURCE',ROOT/'platform/ios/game'))/'TouchControls.mm',
 Path(os.environ.get('REFROZEN_TOUCH_SOURCE',ROOT/'platform/ios/game'))/'ControlGroups.h',
 Path(os.environ.get('REFROZEN_TOUCH_SOURCE',ROOT/'platform/ios/game'))/'HeroSkillModel.h',
 Path(os.environ.get('REFROZEN_TOUCH_SOURCE',ROOT/'platform/ios/game'))/'HeroSkillPanel.inc',
 Path(os.environ.get('REFROZEN_TOUCH_SOURCE',ROOT/'platform/ios/game'))/'CommandPopupPanel.inc',
 Path(os.environ.get('REFROZEN_TOUCH_SOURCE',ROOT/'platform/ios/game'))/'CommandPresentation.h',
 Path(os.environ.get('REFROZEN_TOUCH_SOURCE',ROOT/'platform/ios/game'))/'TouchControlsModel.h',
 Path(os.environ.get('REFROZEN_TOUCH_SOURCE',ROOT/'platform/ios/game'))/'CommandPopup.cpp',
 Path(os.environ.get('REFROZEN_TOUCH_SOURCE',ROOT/'platform/ios/game'))/'CustomKeyPanel.inc',
 Path(os.environ.get('REFROZEN_TOUCH_SOURCE',ROOT/'platform/ios/game'))/'SettingsPanel.inc',
 Path(os.environ.get('REFROZEN_TOUCH_SOURCE',ROOT/'platform/ios/game'))/'GraphicsSettingsPanel.inc',
 Path(os.environ.get('REFROZEN_TOUCH_SOURCE',ROOT/'platform/ios/game'))/'GraphicsPreferences.h',
 Path(os.environ.get('REFROZEN_TOUCH_SOURCE',ROOT/'platform/ios/game'))/'MobileGraphics.h',
 Path(os.environ.get('REFROZEN_TOUCH_SOURCE',ROOT/'platform/ios/game'))/'GameCheatPanel.inc',
 Path(os.environ.get('REFROZEN_TOUCH_SOURCE',ROOT/'platform/ios/game'))/'CheatActionButton.mm',
 Path(os.environ.get('REFROZEN_TOUCH_SOURCE',ROOT/'platform/ios/game'))/'ControlsHelpPanel.inc']}),indent=2)+'\n')
(out/'compile.log').write_text(run(cmd))
if a.compile_only:
 print('COMPILE_ONLY',app/'LayoutTest');sys.exit(0)
(app/'Info.plist').write_bytes(plistlib.dumps(dict(CFBundleExecutable='LayoutTest',CFBundleIdentifier=bundle,CFBundleName='LayoutTest',CFBundlePackageType='APPL',CFBundleVersion='1',MinimumOSVersion='16.0',UIDeviceFamily=[1,2],UIRequiresFullScreen=True,UILaunchScreen={},UISupportedInterfaceOrientations=['UIInterfaceOrientationLandscapeLeft','UIInterfaceOrientationLandscapeRight'])))
# Captures stay ignored/local: original game artwork never enters Git.
shutil.copytree(a.fixtures,app/'PopupFixtures',dirs_exist_ok=True)
art=ROOT/'platform/ios/game/Art'
(app/'TouchArt').mkdir(exist_ok=True)
for asset in art.glob('TouchBadges*-v2.png'):shutil.copy2(asset,app/'TouchArt'/asset.name)
for asset in art.glob('Settings*.png'):shutil.copy2(asset,app/'TouchArt'/asset.name)
for asset in art.glob('TouchChrome*-v3.png'):shutil.copy2(asset,app/'TouchArt'/asset.name)
run(['codesign','--force','--sign','-',str(app)])
run(['xcrun','simctl','bootstatus',a.simulator,'-b'],120)
actions=[sys.executable,'-I',str(ROOT/'tests/ios/touch_text_actions.py')]
actions_args=['--simulator',a.simulator,'--out',str(ROOT/'build/touch-text-actions-runner')]
if a.chat_interaction:actions_args+=['--chat']
if a.chat_edge_cases:actions_args+=['--chat-edge-cases']
if a.palette_interaction:actions_args+=['--palette']
interactive=a.text_interaction or a.chat_interaction or a.palette_interaction
if interactive:run(actions+['build']+actions_args,270)
run(['xcrun','simctl','install',a.simulator,str(app)])
container=Path(run(['xcrun','simctl','get_app_container',a.simulator,bundle,'data']))
result=container/'Documents/result.json'
# Harness resets only its own isolated test preferences. Run id prevents stale result.
if result.exists():result.rename(result.with_name('previous-result.json'))
launch=run(['xcrun','simctl','launch',a.simulator,bundle,'-AppleLanguages','('+a.language+')']);pid=int(launch.rsplit(':',1)[1]);peak=0;start=time.monotonic()
try:
 if interactive:
  with (out/'text-actions.log').open('w') as log:
   activity=subprocess.Popen(actions+['test']+actions_args,stdout=log,stderr=subprocess.STDOUT)
   try:
    while activity.poll() is None:
     peak=max(peak,max(0,len(run(['ps','-M','-p',str(pid)]).splitlines())-1))
     assert peak<=32,f'test thread ceiling exceeded: {peak}'
     if time.monotonic()-start>190:raise TimeoutError('native text XCTest driver')
     time.sleep(.2)
   finally:
    if activity.poll() is None:
     subprocess.run(['xcrun','simctl','terminate',a.simulator,'org.refrozen.local.textactions.xctrunner'],capture_output=True,timeout=15)
     try:activity.wait(timeout=15)
     except subprocess.TimeoutExpired:activity.terminate();activity.wait(timeout=5)
  if activity.returncode:
   print((out/'text-actions.log').read_text(),flush=True)
   if result.exists():print(result.read_text(),flush=True)
  assert activity.returncode==0,'native text XCTest driver failed'
  start=time.monotonic()
 while time.monotonic()-start<45:
  peak=max(peak,max(0,len(run(['ps','-M','-p',str(pid)]).splitlines())-1))
  assert peak<=32,f'test thread ceiling exceeded: {peak}'
  if result.exists():break
  time.sleep(.2)
 else:raise TimeoutError('production UIKit overlay test')
 data=json.loads(result.read_text());data.update(simulator=a.simulator,language=a.language,peak_threads=peak)
 (out/'result.json').write_text(json.dumps(data,indent=2)+'\n')
 names=['text-prompt.png'] if a.text_prompt else [] if interactive else ['centered.png','moved.png','hall-popup.png','worker-popup.png','hall-compact-popup.png','worker-compact-popup.png','militia-popup.png','militia-compact-popup.png','worker-buildings-first.png','worker-other-page.png','edge-popup-inward.png','follow-settings.png','custom-controls.png','controls-help.png','touch-artwork-gallery.png','control-group.png']
 if a.text_interaction or a.chat_interaction:names+=['text-events.json']
 if a.hardware_refresh:names=['hardware-connected.png','hardware-disconnected.png']
 if not interactive and not a.text_prompt:names+=['touch-system-gallery.png']+['touch-system-race-%d.png'%i for i in range(4)]
 if not interactive and not a.text_prompt:names+=['touch-settings-race-%d.png'%i for i in range(4)]+['touch-options-race-%d.png'%i for i in range(4)]
 if a.inventory:names=['inventory-actions.png','inventory-target.png','inventory-help.png']
 if a.hero_skills:names=['hero-skills.png','hero-aim.png']
 if a.display_refresh:names=[]
 if a.menu_controls:names=['menu-settings.png','menu-close.png','menu-grid-hidden-hud.png']
 if a.settings_pages:names=['settings-page-%d.png'%i for i in range(8)]+['settings-metal-race-%d.png'%i for i in range(4)]+['settings-reference-restored.png','settings-key-editor.png','settings-custom-editor.png','settings-custom-buttons.png','settings-cheats-ready.png','settings-cheat-pressed.png']
 for name in names:
  if (container/'Documents'/name).exists():shutil.copy2(container/'Documents'/name,out/name)
 print(json.dumps(data,indent=2));assert data['passed'],data
finally:subprocess.run(['xcrun','simctl','terminate',a.simulator,bundle],capture_output=True,timeout=15)
