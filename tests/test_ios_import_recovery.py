#!/usr/bin/env python3
"""Foundation recovery ordering/paging with synthetic folders; no devices/game."""
from pathlib import Path
import os,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
out=ROOT/'build/import-recovery-tests';out.mkdir(parents=True,exist_ok=True)
source=out/'recovery.mm'
source.write_text(r'''#import <Foundation/Foundation.h>
#include "GameImportRecovery.h"
static void check(bool ok,const char* name){if(!ok){fprintf(stderr,"FAIL %s\n",name);exit(1);}}
int main(){@autoreleasepool{
 NSURL* root=[NSURL fileURLWithPath:[NSTemporaryDirectory() stringByAppendingPathComponent:NSUUID.UUID.UUIDString] isDirectory:YES];
 NSFileManager* fm=NSFileManager.defaultManager;NSError* error=nil;
 [fm createDirectoryAtURL:root withIntermediateDirectories:YES attributes:nil error:&error];check(!error,"fixture");
 for(int i=0;i<25;i++){
  NSURL* f=[root URLByAppendingPathComponent:[NSString stringWithFormat:@"import-%02d",i]];
  [fm createDirectoryAtURL:f withIntermediateDirectories:NO attributes:nil error:&error];
  [fm setAttributes:@{NSFileModificationDate:[NSDate dateWithTimeIntervalSince1970:100000+i]} ofItemAtPath:f.path error:&error];
 }
 [fm createDirectoryAtURL:[root URLByAppendingPathComponent:@"other"] withIntermediateDirectories:NO attributes:nil error:&error];
 [@"not a directory" writeToURL:[root URLByAppendingPathComponent:@"import-file"] atomically:YES encoding:NSUTF8StringEncoding error:&error];
 [fm createSymbolicLinkAtURL:[root URLByAppendingPathComponent:@"import-link"] withDestinationURL:[root URLByAppendingPathComponent:@"import-24"] error:&error];
 NSArray<NSURL*>* folders=RFImportRecoveryFolders(root,&error);check(folders.count==25&&!error,"recovery-filter");
 check([folders.firstObject.lastPathComponent isEqual:@"import-24"]&&[folders.lastObject.lastPathComponent isEqual:@"import-00"],"newest-first");
 NSArray* p0=RFImportRecoveryPage(folders,0);NSArray* p1=RFImportRecoveryPage(folders,1);NSArray* p2=RFImportRecoveryPage(folders,2);
 check(p0.count==12&&p1.count==12&&p2.count==1,"recovery-pages");
 NSMutableSet* all=[NSMutableSet setWithArray:p0];[all addObjectsFromArray:p1];[all addObjectsFromArray:p2];check(all.count==25,"recovery-all-reachable");
 check(RFImportRecoveryPage(folders,NSUIntegerMax).count==0,"page-overflow");
 check(RFImportRecoveryPage(@[],0).count==0,"empty-page");
 NSString* title=RFImportRecoveryTitle(folders.firstObject,[NSLocale localeWithLocaleIdentifier:@"en_US_POSIX"]);
 check([title containsString:@"1970"]&&[title containsString:@"24"],"dated-label");
 NSError* missing=nil;check(!RFImportRecoveryFolders([root URLByAppendingPathComponent:@"missing"],&missing)&&missing,"recovery-read-error");
 puts("PASS recovery-filter newest-first recovery-pages recovery-all-reachable page-overflow empty-page dated-label recovery-read-error");
}}
''')
binary=out/'recovery'
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-fobjc-arc','-framework','Foundation','-I'+str(ROOT/'platform/ios/game'),str(source),'-o',str(binary)],check=True,timeout=30)
subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(binary)],check=True,timeout=15)
