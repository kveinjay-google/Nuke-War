#!/usr/bin/env python3
"""Execute production palette visibility/persistence mutations using Foundation."""
from pathlib import Path
import re, subprocess, sys, os
root=Path(os.environ.get("REFROZEN_ROOT",Path(__file__).resolve().parents[1]))
s=Path(os.environ.get('REFROZEN_TOUCH_SOURCE',root/'platform/ios/game/TouchControls.mm')).read_text()
assert '- (void)setControl:(NSString*)ident visible:(BOOL)visible {' in s, 'missing palette add/remove behavior'
tables=s[s.index('struct Key {'):s.index('\n}\n#include "CommandPopupPanel.inc"')]
scans=sorted(set(re.findall(r'SDL_SCANCODE_\w+',tables))-{'SDL_SCANCODE_UNKNOWN'})
def method(start,end):return s[s.index(start):s.index(end,s.index(start))]
fixture='''#import <Foundation/Foundation.h>
#include "PortraitLayout.h"
using namespace refrozen::ios;
static void check(bool ok,const char* label){if(!ok){fprintf(stderr,"FAIL %s\\n",label);exit(1);}}
enum SDL_Scancode { SDL_SCANCODE_UNKNOWN=0,'''+','.join(scans)+'''};
'''+tables+'''
@interface RFControls:NSObject
@property(nonatomic,strong) NSMutableDictionary* preferences;
@property(nonatomic) int saves;
@end
@implementation RFControls
- (void)save {self.saves++;}
- (void)setNeedsLayout {}
'''+method('- (BOOL)groupVisible:','- (BOOL)shortcutsVisible')+method('- (void)setControl:(NSString*)ident visible:(BOOL)visible {','- (NSString*)symbolFor:')+r'''
@end
int main(){@autoreleasepool {
 RFControls* c=[RFControls new];c.preferences=[@{@"groups":[NSMutableDictionary dictionary],@"hiddenIcons":[NSMutableDictionary dictionary]} mutableCopy];
 assert([c groupVisible:2]);assert(![c groupVisible:5]);
 [c setControl:@"move" visible:YES];check([c groupVisible:5],"reserved control enables its group");
 assert(![c.preferences[@"hiddenIcons"][@"move"] boolValue]);
 check([c.preferences[@"hiddenIcons"][@"build"] boolValue],"adding control leaves reserve neighbors hidden");
 assert([c.preferences[@"hiddenIcons"][@"health"] boolValue]);
 [c setControl:@"build" visible:YES];assert(![c.preferences[@"hiddenIcons"][@"move"] boolValue]);
 assert(![c.preferences[@"hiddenIcons"][@"build"] boolValue]);
 [c setControl:@"move" visible:NO];assert([c.preferences[@"hiddenIcons"][@"move"] boolValue]);
 assert(![c.preferences[@"hiddenIcons"][@"build"] boolValue]);assert(c.saves==3);
 [c setControl:@"not-a-control" visible:YES];assert(c.saves==3);
 c.preferences[@"groups"][@"2"]=@NO;[c setControl:@"group3" visible:YES];assert([c groupVisible:2]);
 assert([c.preferences[@"hiddenIcons"][@"group1"] boolValue]);assert(![c.preferences[@"hiddenIcons"][@"group3"] boolValue]);
 puts("PASS production palette enables one reserved control, removes/restores without altering neighbors, saves changes");
}}
'''
out=root/'build/touch-palette-tests';out.mkdir(parents=True,exist_ok=True)
(out/'palette.mm').write_text(fixture)
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-fobjc-arc','-I'+str(Path(os.environ.get('REFROZEN_TOUCH_SOURCE',root/'platform/ios/game/TouchControls.mm')).parent),'-framework','Foundation',str(out/'palette.mm'),'-o',str(out/'palette')],check=True,timeout=30)
sys.exit(subprocess.run([str(out/'palette')],timeout=10).returncode)
