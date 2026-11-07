#!/usr/bin/env python3
"""Compile the production recognizer initializer with a recording UIKit boundary.

This verifies the assigned UIKit device policy, not actual iOS event delivery.
"""
from pathlib import Path
import os
import subprocess
import sys
root = Path(os.environ.get('REFROZEN_ROOT', Path(__file__).resolve().parents[1]))
scratch_x86 = os.environ.get('REFROZEN_X86RECOMP')
source_default = Path(scratch_x86).parent / 'platform/ios/game/TouchControls.mm' if scratch_x86 else root / 'platform/ios/game/TouchControls.mm'
source = Path(os.environ.get('REFROZEN_TOUCH_SOURCE', source_default)).read_text()
start = source.index('- (instancetype)initWithOwner:')
initializer = source[start:source.index('- (void)touchesBegan:', start)]
out = root / 'build/touch-device-filter'; out.mkdir(parents=True, exist_ok=True)
fixture = r'''
#import <Foundation/Foundation.h>
enum { UITouchTypeDirect=0, UITouchTypeIndirect=1, UITouchTypePencil=2, UITouchTypeIndirectPointer=3 };
@interface UIGestureRecognizer:NSObject
@property(nonatomic) BOOL cancelsTouchesInView,delaysTouchesBegan,delaysTouchesEnded;
@property(nonatomic,strong) NSArray* allowedTouchTypes;
- (instancetype)initWithTarget:(id)target action:(SEL)action;
@end
@implementation UIGestureRecognizer
- (instancetype)initWithTarget:(id)target action:(SEL)action {return [super init];}
@end
@interface RFControls:NSObject
@end
@implementation RFControls
@end
@interface RFGameGesture:UIGestureRecognizer
@property(nonatomic,strong) RFControls* owner;
- (instancetype)initWithOwner:(RFControls*)owner;
@end
@implementation RFGameGesture
'''+initializer+r'''
@end
int main(){@autoreleasepool {
 RFControls* owner=[RFControls new];
 RFGameGesture* gesture=[[RFGameGesture alloc] initWithOwner:owner];
 if(![gesture.allowedTouchTypes isEqualToArray:@[@(UITouchTypeDirect)]]){
   fprintf(stderr,"FAIL physical pointers must bypass finger gesture recognizer\n");return 1;
 }
 if(gesture.owner!=owner)return 2;
 puts("PASS production recognizer admits direct finger touches only");
}}
'''
(out/'filter.mm').write_text(fixture)
subprocess.run(['xcrun','clang++','-O2','-flto','-fobjc-arc','-Wall','-Wextra','-Werror',str(out/'filter.mm'),'-framework','Foundation','-o',str(out/'filter')],check=True,timeout=30)
sys.exit(subprocess.run([sys.executable,'-I',str(root/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'filter')],timeout=15).returncode)
