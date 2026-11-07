#!/usr/bin/env python3
"""Actual Foundation/codepage conversion; no keyboard/device required."""
from pathlib import Path
import subprocess,sys,os
root=Path(os.environ.get('REFROZEN_ROOT',Path(__file__).resolve().parents[1]))
scratch=os.environ.get('REFROZEN_X86RECOMP')
source_dir=Path(scratch).parent/'platform/ios/game' if scratch else root/'platform/ios/game'
out=root/'build/touch-text-tests';out.mkdir(exist_ok=True)
source=out/'text.mm'
source.write_text(r'''
#import "TouchTextInput.h"
#include <cstdio>
#include <cstdlib>
static void check(bool ok,const char* name){if(!ok){fprintf(stderr,"FAIL %s\n",name);exit(1);}}
int main(){@autoreleasepool {
 NSData* ascii=RFEncodeTouchText(@"Air30",1252);
 check(ascii.length==5&&!memcmp(ascii.bytes,"Air30",5),"ASCII preserved");
 NSData* chinese=RFEncodeTouchText(@"你好",936);
 const unsigned char expected[]={0xc4,0xe3,0xba,0xc3};
 check(chinese.length==4&&!memcmp(chinese.bytes,expected,4),"Chinese CP936 preserved");
 check(!RFEncodeTouchText(@"你好",1252),"unrepresentable text rejected");
 check(!RFEncodeTouchText(@"😀",936),"emoji rejected without substitution");
 check(!RFEncodeTouchText(@"",936),"empty input rejected");
 check(!RFEncodeTouchText(@"a\nb",936),"control input rejected");
 check(!RFEncodeTouchText([@"" stringByPaddingToLength:129 withString:@"a" startingAtIndex:0],936),"bounded input");
 check(RFEncodeTouchChatText([@"" stringByPaddingToLength:127 withString:@"a" startingAtIndex:0],936).length==127,"chat accepts 127 bytes");
 check(!RFEncodeTouchChatText([@"" stringByPaddingToLength:128 withString:@"a" startingAtIndex:0],936),"chat rejects 128 bytes");
 check(RFEncodeTouchChatText([@"" stringByPaddingToLength:63 withString:@"你" startingAtIndex:0],936).length==126,"chat accepts 126 CP936 bytes");
 check(!RFEncodeTouchChatText([@"" stringByPaddingToLength:64 withString:@"你" startingAtIndex:0],936),"chat bounds encoded bytes not characters");
 check(RFEncodeTouchText([@"" stringByPaddingToLength:128 withString:@"你" startingAtIndex:0],936).length==256,"generic text retains existing limit");
 puts("PASS actual native text encoding");
}}
''')
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-fobjc-arc','-Wall','-Wextra','-Werror','-I'+str(source_dir),str(source),'-framework','Foundation','-o',str(out/'text')],check=True,timeout=40)
sys.exit(subprocess.run([sys.executable,'-I',str(root/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'text')],timeout=15).returncode)
