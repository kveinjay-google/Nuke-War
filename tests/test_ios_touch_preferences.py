#!/usr/bin/env python3
"""Execute actual UI language/reset methods with Foundation; no UIKit or device."""
from pathlib import Path
import subprocess
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
source = (ROOT / 'platform/ios/game/TouchControls.mm').read_text()

def method(start, end):
    return source[source.index(start):source.index(end, source.index(start))]

out = ROOT / 'build/touch-preferences-tests'
out.mkdir(parents=True, exist_ok=True)
fixture = r'''
#import <Foundation/Foundation.h>
static NSString* const kPreferences=@"ReFrozen.TouchControls.Test";
@interface RFControls:NSObject
@property(nonatomic,strong) NSMutableDictionary* preferences;
- (NSString*)text:(NSString*)source;
- (void)resetSettings;
@end
@implementation RFControls
- (void)releaseInputs {}
// Preference scalar validation is exercised separately by test_ios_touch_preferences_validation.py.
- (void)validatePreferences {}
- (void)save {}
- (void)buildSettings {}
'''
fixture += method('- (NSString*)text:', '- (void)chooseLanguage:')
fixture += method('- (void)resetSettings {', '#include "CustomKeyPanel.inc"')
fixture += r'''
@end
static void check(BOOL ok, const char* message) {
  if(!ok){fprintf(stderr,"FAIL %s\n",message);exit(1);}
}
int main(){@autoreleasepool {
  RFControls* controls=[RFControls new];
  controls.preferences=[@{@"language":@"en",@"scale":@1.5,
    @"positions":[@{@"attack":@[@.2,@.3]} mutableCopy]} mutableCopy];
  check([[controls text:@"取消"] isEqual:@"Cancel"],"English action label");
  check([[controls text:@"战斗命令 · 显示"] isEqual:@"Combat commands · Visible"],"composite English label");
  check([[controls text:@"物品栏"] isEqual:@"Inventory"],"longest translation wins");
  check([[controls text:@"暗夜精灵 · 月银翡翠"] isEqual:@"Night Elf · Moon & Jade"],"race theme translation");
  [controls resetSettings];
  check([controls.preferences[@"language"] isEqual:@"en"],"reset preserves explicit English");
  check([[controls text:@"取消"] isEqual:@"Cancel"],"reset keeps English interface");
  check([controls.preferences[@"scale"] doubleValue]==1,"reset restores scale");
  check([controls.preferences[@"positions"] count]==0,"reset clears custom positions");
  controls.preferences[@"positions"][@"attack"]=@[@.2,@.3];
  controls.preferences[@"language"]=@"zh";
  [controls resetSettings];
  check([controls.preferences[@"language"] isEqual:@"zh"],"reset preserves explicit Chinese");
  check([[controls text:@"取消"] isEqual:@"取消"],"Chinese interface unchanged");
  [controls.preferences removeObjectForKey:@"language"];
  [controls resetSettings];
  check(controls.preferences[@"language"]==nil,"automatic language stays automatic");
  puts("PASS touch preferences and actual Foundation localization methods");
}}
'''
# Exercise every Chinese UI literal through the production translator. The
# language picker deliberately keeps the native language name recognizable.
# Native prompts/gesture help already choose an explicit zh/en pair rather than
# passing through text:. Check that each such pair has a non-Han alternative,
# then exclude only those paired literals from the translator inventory.
pair = r'\?\s*(@"(?:\\.|[^"\\])*")\s*:\s*(@"(?:\\.|[^"\\])*")'
paired = set()
for left, right in re.findall(pair, source):
    if bool(re.search(r'[\u3400-\u9fff]', left)) != bool(re.search(r'[\u3400-\u9fff]', right)):
        paired.update((left, right))
literals = sorted(set(re.findall(r'@"(?:\\.|[^"\\])*"', source)) - paired)
checks = []
for literal in literals:
    if literal == '@"中文"' or not re.search(r'[\u3400-\u9fff]', literal):
        continue
    checks.append('check([[controls text:' + literal + '] rangeOfCharacterFromSet:han].location==NSNotFound,"English UI contains untranslated Chinese: ' + literal[2:-1] + '");')
fixture = fixture.replace('  [controls resetSettings];',
    '  NSCharacterSet* han=[NSCharacterSet characterSetWithRange:NSMakeRange(0x3400,0x6c00)];\n' +
    '\n'.join(checks) + '\n  [controls resetSettings];', 1)
path = out / 'preferences.m'
path.write_text(fixture)
subprocess.run(['xcrun','clang','-fobjc-arc','-fblocks','-Wall','-Wextra',
                '-framework','Foundation',str(path),'-o',str(out/'preferences')],check=True,timeout=30)
sys.exit(subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),
                       '--seconds','10','--threads','8',str(out/'preferences')],timeout=15).returncode)
