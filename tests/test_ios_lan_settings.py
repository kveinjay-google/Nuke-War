#!/usr/bin/env python3
"""Production Foundation LAN preferences; real shared IPv4 parser, no network."""
from pathlib import Path
import os, subprocess
r=Path(os.environ.get('REFROZEN_ROOT',Path(__file__).resolve().parents[1]))
x=Path(os.environ.get('REFROZEN_X86RECOMP',r/'tools/x86recomp'))
o=r/'build/lan-settings-tests';o.mkdir(parents=True,exist_ok=True)
s=o/'test.mm'
s.write_text(r'''
#import <Foundation/Foundation.h>
#include "LanSettings.h"
static void check(bool ok,const char* label){printf("%s %s\n",ok?"ok":"FAIL",label);if(!ok)exit(1);}
int main(){@autoreleasepool{
 NSString* suite=[@"nuke-lan-test-" stringByAppendingString:NSUUID.UUID.UUIDString];
 NSUserDefaults* d=[[NSUserDefaults alloc] initWithSuiteName:suite];
 check([RFStoredLanPeers(d) isEqualToString:@""],"empty default");
 check(RFSaveLanPeers(d,@" 127.0.0.1, 192.168.1.22,127.0.0.1 "),"IPv4 saved");
 check([RFStoredLanPeers(d) isEqualToString:@"127.0.0.1,192.168.1.22"],"canonical deduplicated peers");
 NSArray* bad=@[@"255.255.255.255",@"224.0.0.1",@"0.0.0.0",@"300.1.1.1",@"host.local",@"1.2.3.4,",@"1.2.3.4,,2.3.4.5",@"::1",@"1.2.3.4:6112",@"1.2.3.4/24",[NSString stringWithCharacters:(unichar[]){'1',0,'2'} length:3]];
 for(NSString* text in bad){check(!RFSaveLanPeers(d,text),"invalid peers rejected");check([RFStoredLanPeers(d) isEqualToString:@"127.0.0.1,192.168.1.22"],"invalid preserves saved setting");}
 NSMutableArray* many=[NSMutableArray array];for(int i=1;i<=17;i++)[many addObject:[NSString stringWithFormat:@"192.168.1.%d",i]];
 check(!RFSaveLanPeers(d,[many componentsJoinedByString:@","]),"17 peers rejected");
 [many removeLastObject];check(RFSaveLanPeers(d,[many componentsJoinedByString:@","]),"16 peers allowed");
 check(RFApplyLanPeers(d)&&strcmp(getenv("REFROZEN_LAN_PEERS"),RFStoredLanPeers(d).UTF8String)==0,"startup applies saved peers");
 check(RFSaveLanPeers(d,@" \n\t")&&RFApplyLanPeers(d)&&getenv("REFROZEN_LAN_PEERS")==nullptr,"empty restores broadcast");
 [d setObject:@42 forKey:kRFLanPeersKey];check([RFStoredLanPeers(d) isEqualToString:@""],"wrong preference type safe");
 [d setObject:@"bad" forKey:kRFLanPeersKey];check([RFStoredLanPeers(d) isEqualToString:@""],"corrupt preference safe");
 [d removePersistentDomainForName:suite];puts("PASS production LAN preferences");
}}
''')
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-flto','-Wl,-mllvm,-threads=1','-fobjc-arc','-Wall','-Wextra','-Werror','-I'+str(r/'platform/ios/game'),'-I'+str(x/'src'),str(s),'-framework','Foundation','-o',str(o/'test')],check=True,timeout=60)
subprocess.run([str(o/'test')],check=True,timeout=15)
