#!/usr/bin/env python3
"""Run production preference validation against malformed legacy values on Mac."""
from pathlib import Path
import os
import re
import subprocess
import sys

ROOT = Path(os.environ.get("REFROZEN_ROOT", Path(__file__).resolve().parents[1]))
source = Path(os.environ.get('REFROZEN_TOUCH_SOURCE', ROOT / 'platform/ios/game/TouchControls.mm')).read_text()
start = source.index('struct Key {')
end = source.index('\n}\n#include "CommandPopupPanel.inc"', start)
native_tables = source[start:end]
scans = sorted(set(re.findall(r'SDL_SCANCODE_\w+', native_tables)) - {'SDL_SCANCODE_UNKNOWN'})
validator = source[source.index('- (void)validatePreferences {'):source.index('- (NSString*)text:')]
out = ROOT / 'build/touch-preferences-validation'
out.mkdir(parents=True, exist_ok=True)
fixture = '''#import <Foundation/Foundation.h>
#include "TouchControlsModel.h"
#include "CameraFollow.h"
#include "CameraGesturePreferences.h"
#include "HudPresentation.h"
#include "PortraitLayout.h"
#include "SkillGesturePreferences.h"
using namespace refrozen::ios;
enum SDL_Scancode { SDL_SCANCODE_UNKNOWN=0, ''' + ','.join(scans) + ''' };
''' + native_tables + '''
@interface RFControls:NSObject
@property(nonatomic,strong) NSMutableDictionary* preferences;
- (void)validatePreferences;
@end
@implementation RFControls
''' + validator + r'''
@end
static void check(BOOL ok,const char* message){if(!ok){fprintf(stderr,"FAIL %s\n",message);exit(1);}}
int main(){@autoreleasepool {@try {
  RFControls* c=[RFControls new];
  c.preferences=[@{@"scale":@1.25,@"opacity":@.5,@"left":@YES,@"language":@"en",
    @"raceMode":@"manual",@"race":@3,
    @"positions":[@{@"attack":@[@.2,@.7],@"utility.settings":@[@.8,@.3],@"utility.collapse":@[@.7,@.3],@"utility.group.2":@[@.6,@.3],@"utility.done":@[@.9,@.2],@"utility.picker":@[@.4,@.2],@"palette":@[@.5,@.5]} mutableCopy],
    @"groups":[@{@"2":@YES} mutableCopy],
    @"hiddenIcons":[@{@"stop":@YES} mutableCopy],
    @"bindings":[@{@"attack":@"Q"} mutableCopy]} mutableCopy];
  [c validatePreferences];
  check([c.preferences[@"cameraFollowMode"] intValue]==0&&[c.preferences[@"cameraFollowBuffer"] intValue]==120,"follow defaults absolute and 120ms");
  check(!cameraFollowEnabled.load(),"follow defaults off");
  c.preferences[@"cameraFollow"]=@YES;[c validatePreferences];check(cameraFollowEnabled.load(),"saved follow intent restored");
  c.preferences[@"cameraFollow"]=@"yes";[c validatePreferences];check(!cameraFollowEnabled.load(),"malformed follow intent defaults off");
  c.preferences[@"cameraFollowMode"]=@1;c.preferences[@"cameraFollowBuffer"]=@240;
  [c validatePreferences];
  check(cameraFollowMode.load()==FollowMode::Buffered&&cameraFollowHalfLifeMs.load()==240,"follow mode and strength restored");
  c.preferences[@"cameraFollowBuffer"]=@(NAN);c.preferences[@"cameraFollowMode"]=@"buffered";
  [c validatePreferences];
  check(cameraFollowMode.load()==FollowMode::Absolute&&cameraFollowHalfLifeMs.load()==120,"malformed follow values default");
  c.preferences[@"cameraFollowBuffer"]=@10000;[c validatePreferences];
  check(cameraFollowHalfLifeMs.load()==300,"follow maximum bounded");
  c.preferences[@"cameraFollowBuffer"]=@-100;[c validatePreferences];
  check(cameraFollowHalfLifeMs.load()==60,"follow minimum bounded");
  check([c.preferences[@"language"] isEqual:@"en"]&&[c.preferences[@"race"] intValue]==3,"valid language and race survive");
  check([c.preferences[@"scale"] doubleValue]==1.25&&[c.preferences[@"opacity"] doubleValue]==.5,"valid sizes survive");
  check([c.preferences[@"joystickScale"] doubleValue]==1.25,"legacy joystick size inherited");
  c.preferences[@"scale"]=@.75;[c validatePreferences];
  check([c.preferences[@"joystickScale"] doubleValue]==1.25,"joystick size independent of button scale");
  c.preferences[@"joystickScale"]=@10;[c validatePreferences];
  check([c.preferences[@"joystickScale"] doubleValue]==2,"joystick maximum bounded");
  c.preferences[@"joystickScale"]=@-1;[c validatePreferences];
  check([c.preferences[@"joystickScale"] doubleValue]==.5,"joystick minimum bounded");
  for(id invalid in @[@(NAN),@(INFINITY),NSNull.null,@"large"]){
    c.preferences[@"joystickScale"]=invalid;[c validatePreferences];
    check([c.preferences[@"joystickScale"] doubleValue]==1,"malformed joystick size defaults");
  }
  check([c.preferences[@"positions"][@"attack"][0] doubleValue]==.2,"valid position survives");
  c.preferences[@"positions"][@"portrait.hero.0"]=@[@.42,@.24];
  c.preferences[@"positions"][@"portrait.worker"]=@[@.61,@.48];
  c.preferences[@"positions"][@"portrait.hero.7"]=@[@.42,@.24];
  [c validatePreferences];
  check(c.preferences[@"positions"][@"portrait.hero.0"]&&c.preferences[@"positions"][@"portrait.worker"]&&!c.preferences[@"positions"][@"portrait.hero.7"],"native portrait positions survive reload with bounded IDs");
  for(NSString* key in @[@"utility.settings",@"utility.collapse",@"utility.group.2",@"utility.done",@"utility.picker",@"palette"])check(c.preferences[@"positions"][key]!=nil,"movable utility/palette position survives reload");
  check([c.preferences[@"groups"][@"2"] boolValue]&&[c.preferences[@"hiddenIcons"][@"stop"] boolValue],"visibility survives");
  check([c.preferences[@"bindings"][@"attack"] isEqual:@"Q"],"custom key survives");
  c.preferences[@"showPerformance"]=NSNull.null;c.preferences[@"hideControls"]=@"yes";c.preferences[@"invertMouseY"]=@YES;
  [c validatePreferences];
  check(![c.preferences[@"showPerformance"] boolValue]&&![c.preferences[@"hideControls"] boolValue]&&[c.preferences[@"invertMouseY"] boolValue],"runtime option types validated");
  c.preferences[@"groups"]=[@{@"2":NSNull.null,@"9":@YES} mutableCopy];
  [c validatePreferences];
  check([c.preferences[@"groups"] count]==0,"invalid visibility values and group IDs removed");
  c.preferences=[@{@"scale":@(NAN),@"opacity":@(INFINITY),@"left":NSNull.null,
    @"language":@17,@"raceMode":@"manual",@"race":NSNull.null,
    @"positions":@[@1],@"bindings":@"bad",@"groups":@5,@"hiddenIcons":NSNull.null} mutableCopy];
  [c validatePreferences];
  check([c.preferences[@"scale"] doubleValue]==1&&[c.preferences[@"opacity"] doubleValue]==1,"nonfinite sizes default");
  check(![c.preferences[@"left"] boolValue]&&c.preferences[@"language"]==nil,"malformed language and handedness default");
  check([c.preferences[@"raceMode"] isEqual:@"auto"],"invalid manual race falls back to auto");
  for(NSString* key in @[@"positions",@"bindings",@"groups",@"hiddenIcons"]){
    check([c.preferences[key] isKindOfClass:NSMutableDictionary.class],"nested preference containers mutable");
    check([c.preferences[key] count]==([key isEqual:@"hiddenIcons"]?13:0),"invalid containers replaced by bounded reserve defaults");
  }
  c.preferences=[@{@"positions":@{@"attack":@[@-2,@2],@"stop":@[@1],@"bad":@[@.2,@.3],@1:@[@0,@1]},
    @"bindings":@{@"bad":@"Q",@"attack":NSNull.null,@"stop":@"INVALID"},
    @"hiddenIcons":@{@1:@YES,@"bad":@YES,@"attack":NSNull.null},
    @"groups":@{@1:@YES,@"2":NSNull.null},@"language":@"xx",@"raceMode":@"unsupported"} mutableCopy];
  [c validatePreferences];
  check([c.preferences[@"positions"] count]==1,"only known valid action positions retained");
  check([c.preferences[@"positions"][@"attack"][0] doubleValue]==0&&[c.preferences[@"positions"][@"attack"][1] doubleValue]==1,"position bounded");
  check([c.preferences[@"bindings"] count]==0&&[c.preferences[@"hiddenIcons"] count]==13&&!c.preferences[@"hiddenIcons"][@"bad"]&&!c.preferences[@"hiddenIcons"][@"attack"],"bad bindings and hidden entries removed");
  check(c.preferences[@"language"]==nil&&[c.preferences[@"raceMode"] isEqual:@"auto"],"unknown modes default");
  c.preferences[@"positions"][@"attack"]=@[@.3,@.4];
  c.preferences[@"groups"][@"2"]=@YES;
  [c validatePreferences];
  check([c.preferences[@"positions"][@"attack"][0] doubleValue]==.3&&[c.preferences[@"groups"][@"2"] boolValue],"validated dictionaries remain editable");
  for(NSString* ident in @[@"group6",@"group7",@"group8",@"group9",@"group0"])
    check(ActionFor(ident)!=nullptr,"all ten control groups registered");
  for(NSString* key in @[@"6",@"7",@"8",@"9",@"0",@"L",@"I",@"J",@"K",@"N",@"U",@"Y",@"INSERT",@"DELETE",@"F12",@"UP",@"NUM0"])
    check(Scan(key)!=SDL_SCANCODE_UNKNOWN,"extended keyboard keys available");
  for(int i=1;i<=8;++i)check(ActionFor([NSString stringWithFormat:@"custom%d",i])!=nullptr,"eight bounded custom controls registered");
  check(!ActionFor(@"custom9"),"custom action bound rejects ninth slot");
  c.preferences[@"keyModifiers"]=@{@"custom1":@3,@"custom2":@7,@"custom3":@-1,@"custom4":@8,@"custom5":@1.5,@"custom6":NSNull.null,@"attack":@1,@"unknown":@2};
  [c validatePreferences];
  check([c.preferences[@"keyModifiers"] count]==2,"only bounded custom modifier masks retained");
  check([c.preferences[@"keyModifiers"][@"custom1"] intValue]==3&&[c.preferences[@"keyModifiers"][@"custom2"] intValue]==7,"valid custom masks survive");
  c.preferences[@"keyModifiers"]=@{@"custom1":@(NAN),@"custom2":@(INFINITY),@"custom3":@0};[c validatePreferences];
  check([c.preferences[@"keyModifiers"] count]==1&&[c.preferences[@"keyModifiers"][@"custom3"] intValue]==0,"nonfinite masks rejected and zero retained");
  c.preferences[@"keyModifiers"]=@"invalid";[c validatePreferences];
  check([c.preferences[@"keyModifiers"] isKindOfClass:NSMutableDictionary.class]&&[c.preferences[@"keyModifiers"] count]==0,"malformed custom mask container reset");
  puts("PASS production touch preference validation / malformed legacy values");
} @catch(NSException* e){fprintf(stderr,"FAIL unexpected preference exception: %s\n",e.name.UTF8String);return 1;}}}
'''
path = out / 'validation.mm'
path.write_text(fixture)
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-flto','-fobjc-arc','-fblocks','-Wall','-Wextra',
                '-I'+str(ROOT/'platform/ios/game'),'-framework','Foundation',str(path),'-o',str(out/'validation')],check=True,timeout=30)
sys.exit(subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),
                       '--seconds','10','--threads','8',str(out/'validation')],timeout=15).returncode)
