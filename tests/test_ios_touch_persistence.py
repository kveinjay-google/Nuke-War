#!/usr/bin/env python3
"""Production save/load/validation with real isolated Foundation preferences.

No UIKit/device. Does not certify gesture delivery or iOS lifecycle.
"""
from pathlib import Path
import os,re,subprocess,sys
TREE=Path(__file__).resolve().parents[1]
ROOT=Path(os.environ.get('REFROZEN_ROOT',TREE))
source=Path(os.environ.get('REFROZEN_TOUCH_SOURCE',TREE/'platform/ios/game/TouchControls.mm')).read_text()
def section(start,end):
 return source[source.index(start):source.index(end,source.index(start))]
tables=section('struct Key {','\n}\n#include "CommandPopupPanel.inc"')
scans=sorted(set(re.findall(r'SDL_SCANCODE_\w+',tables))-{'SDL_SCANCODE_UNKNOWN'})
fixture=r'''#import <Foundation/Foundation.h>
#include "TouchControlsModel.h"
#include "CameraGesturePreferences.h"
#include "SkillGesturePreferences.h"
#include "CameraFollow.h"
#include "HudPresentation.h"
#include "PortraitLayout.h"
#include "runtime/hle/native_runtime_options.h"
using namespace refrozen::ios;
static NSUserDefaults* isolated;
@interface RFStorage:NSObject
+ (NSUserDefaults*)standardUserDefaults;
@end
@interface UISlider:NSObject
@property(nonatomic) NSInteger tag;
@property(nonatomic) float value;
@end
@implementation UISlider
@end
@implementation RFStorage
+ (NSUserDefaults*)standardUserDefaults{return isolated;}
@end
// Redirect only the domain. Storage itself is the real Foundation implementation.
#define NSUserDefaults RFStorage
NSString* const kPreferences=@"ReFrozen.TouchControls.v1";
'''+ 'enum SDL_Scancode { SDL_SCANCODE_UNKNOWN=0,'+','.join(scans)+'};\n'+tables+r'''
@interface RFControls:NSObject
@property(nonatomic,strong) NSMutableDictionary* preferences;
@property(nonatomic) BOOL collapsed;
- (void)validatePreferences;
- (void)save;
- (void)reload;
- (void)resetSettings;
- (void)slider:(UISlider*)slider;
- (double)joystickDiameterForHeight:(double)height;
@end
@implementation RFControls
- (void)reload {
'''+section('    NSDictionary* stored=','    self.buttons=')+r'''
}
- (void)setNeedsLayout {}
- (void)releaseInputs {}
- (void)buildSettings {}
'''+section('- (void)validatePreferences {','- (NSString*)text:')+section('- (void)syncPortraits {','- (void)toggleCollapse')+section('- (double)joystickDiameterForHeight:','- (void)safeAreaInsetsDidChange {')+section('- (void)slider:','- (void)leftHand:')+section('- (void)resetSettings {','#include "CustomKeyPanel.inc"')+r'''
@end
#undef NSUserDefaults
static void check(bool ok,const char* label){if(!ok){fprintf(stderr,"FAIL %s\n",label);exit(1);}}
int main(int argc,const char** argv){@autoreleasepool {
 check(argc==3,"storage invocation");
 isolated=[[NSUserDefaults alloc] initWithSuiteName:@(argv[1])];
 RFControls* c=[RFControls new];[c reload];
 if(!strcmp(argv[2],"write")){
  check([c.preferences[@"popupAutoHide"] boolValue],"idle default on");
  c.preferences[@"popupAutoHide"]=@NO;
  c.preferences[@"hideHUD"]=@YES;c.preferences[@"positions"][@"utility.minimap"]=@[@.72,@.28];
  c.preferences[@"cameraFollow"]=@YES;
  c.preferences[@"showPerformance"]=@YES;c.preferences[@"hideControls"]=@YES;c.preferences[@"invertMouseY"]=@YES;
  c.preferences[@"positions"][@"attack"]=@[@.23,@.71];
  c.preferences[@"hiddenIcons"][@"stop"]=@YES;
  c.preferences[@"language"]=@"en";c.preferences[@"left"]=@YES;
  c.preferences[@"scale"]=@1.25;c.preferences[@"opacity"]=@.65;
  UISlider* slider=[UISlider new];slider.tag=3;slider.value=1.75;[c slider:slider];
  check([c.preferences[@"joystickScale"] doubleValue]==1.75&&[c.preferences[@"scale"] doubleValue]==1.25&&[c.preferences[@"opacity"] doubleValue]==.65,"joystick slider changes only stick size");
  check(fabs([c joystickDiameterForHeight:768]-186.55)<.001&&fabs([c joystickDiameterForHeight:360]-157.85)<.001,"independent joystick diameter on tablet and phone");
  slider.tag=1;slider.value=.75;[c slider:slider];
  check(fabs([c joystickDiameterForHeight:768]-186.55)<.001,"button slider preserves joystick diameter");
  slider.tag=1;slider.value=1.25;[c slider:slider];
  c.preferences[@"raceMode"]=@"manual";c.preferences[@"race"]=@0;
  c.preferences[@"bindings"][@"attack"]=@"Q";
  c.preferences[@"groups"][@"4"]=@YES;
  c.preferences[@"hiddenIcons"][@"group0"]=@NO;c.preferences[@"hiddenIcons"][@"custom1"]=@NO;
  c.preferences[@"positions"][@"custom1"]=@[@.61,@.52];
  c.preferences[@"bindings"][@"custom1"]=@"L";c.preferences[@"keyModifiers"][@"custom1"]=@7;
  c.preferences[@"mousePointerSpeed"]=@1.5;c.preferences[@"cameraDragSpeed"]=@0.5;
  [c save];check([isolated synchronize],"storage flush");
 }else{
  check(c.collapsed&&recomp::hle::PhysicalMouseY(2,false)==-2&&[c.preferences[@"showPerformance"] boolValue],"runtime options survive process restart");
  check(hud::requested.load()&&[c.preferences[@"positions"][@"utility.minimap"] isEqual:@[@.72,@.28]],"HUD and minimap position survive process restart");
  check(![c.preferences[@"popupAutoHide"] boolValue],"idle setting survives process restart");
  check(cameraFollowEnabled.load()&&[c.preferences[@"cameraFollow"] boolValue],"follow intent survives process restart");
  check([c.preferences[@"positions"][@"attack"] isEqual:@[@.23,@.71]],"persisted custom position");
  check([c.preferences[@"hiddenIcons"][@"stop"] boolValue],"persisted hidden icon");
  check([c.preferences[@"language"] isEqual:@"en"]&&[c.preferences[@"left"] boolValue],"persisted language and handedness");
  check([c.preferences[@"scale"] doubleValue]==1.25&&[c.preferences[@"opacity"] doubleValue]==.65,"persisted size and opacity");
  check([c.preferences[@"joystickScale"] doubleValue]==1.75,"joystick size survives process restart");
  check([c.preferences[@"raceMode"] isEqual:@"manual"]&&[c.preferences[@"race"] intValue]==0,"persisted Human theme");
  check([c.preferences[@"bindings"][@"attack"] isEqual:@"Q"]&&[c.preferences[@"groups"][@"4"] boolValue],"persisted bindings and groups");
  check(![c.preferences[@"hiddenIcons"][@"group0"] boolValue]&&![c.preferences[@"hiddenIcons"][@"custom1"] boolValue],"added reserve controls survive process restart");
  check([c.preferences[@"positions"][@"custom1"] isEqual:@[@.61,@.52]]&&[c.preferences[@"bindings"][@"custom1"] isEqual:@"L"]&&[c.preferences[@"keyModifiers"][@"custom1"] intValue]==7,"custom position key and modifiers survive process restart");
  c.preferences[@"positions"][@"attack"]=@[@.4,@.5];[c save];
  RFControls* second=[RFControls new];[second reload];
  check([second.preferences[@"positions"][@"attack"] isEqual:@[@.4,@.5]],"restored layout remains editable");
  check(recomp::hle::nativeMouseSpeed.load()==1.5f&&[second.preferences[@"cameraDragSpeed"] isEqual:@0.5],"speeds survive reload");
  [second resetSettings];RFControls* third=[RFControls new];[third reload];
  check(recomp::hle::nativeMouseSpeed.load()==1.f&&[third.preferences[@"cameraDragSpeed"] isEqual:@1],"reset speeds");
  check(!hud::requested.load(),"reset restores full HUD");
  check([third.preferences[@"popupAutoHide"] boolValue],"reset restores idle default");
  check([third.preferences[@"joystickScale"] doubleValue]==1,"reset restores joystick size");
  check(!cameraFollowEnabled.load()&&![third.preferences[@"cameraFollow"] boolValue],"reset clears persisted follow intent");
  check(!third.collapsed&&recomp::hle::PhysicalMouseY(2,false)==2&&![third.preferences[@"showPerformance"] boolValue],"reset clears runtime options");
  check([third.preferences[@"positions"] count]==0&&[third.preferences[@"hiddenIcons"] count]==13&&[third.preferences[@"keyModifiers"] count]==0&&[third.preferences[@"bindings"] count]==0,"reset persists cleared layout");
  check([third.preferences[@"language"] isEqual:@"en"],"reset persists language");
 }
 puts("PASS actual Foundation touch persistence");
}}
'''
out=ROOT/'build/touch-persistence-tests';out.mkdir(parents=True,exist_ok=True)
path=out/'persistence.mm';path.write_text(fixture)
binary=out/'persistence'
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-flto','-fobjc-arc','-fblocks','-Wall','-Wextra','-Werror','-I'+str(TREE/'platform/ios/game'),'-I'+str(Path(os.environ.get('REFROZEN_X86RECOMP',ROOT/'tools/x86recomp'))/'src'),str(path),'-framework','Foundation','-o',str(binary)],check=True,timeout=45)
import uuid
suite='org.refrozen.tests.touch.'+str(uuid.uuid4())
for mode in ['write','read']:
 subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(binary),suite,mode],check=True,timeout=15)
