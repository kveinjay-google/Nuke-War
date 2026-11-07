#!/usr/bin/env python3
"""Compile the actual Foundation entry adapter; no game resources or device."""
from pathlib import Path
import os
import subprocess
ROOT=Path(os.environ.get('REFROZEN_ROOT',Path(__file__).resolve().parents[1]))
source=Path(os.environ.get('REFROZEN_GAME_ENTRY',ROOT/'platform/ios/game/Entry.mm')).read_text()
start=source.index('refrozen::ios::GameDataCheck VerifyFiles(')
end=source.index('const char* DataErrorDescription',start)
out=ROOT/'build/game-data-bridge';out.mkdir(parents=True,exist_ok=True)
fixture=out/'bridge.mm'
fixture.write_text('''#import <Foundation/Foundation.h>
#include "GameDataValidation.h"
'''+source[start:end]+r'''
static void Expect(NSURL* folder,id manifest,refrozen::ios::GameDataError error){
 if(VerifyFiles(folder,manifest).error!=error){fprintf(stderr,"FAIL manifest bridge validation\n");exit(1);}
}
int main(){@autoreleasepool{
 using refrozen::ios::GameDataError;
 NSURL* folder=[NSURL fileURLWithPath:@"/nonexistent-refrozen-test-folder"];
 NSMutableDictionary* hashes=[NSMutableDictionary dictionary];
 for(const char* name:refrozen::ios::kRequiredGameInputs)hashes[@(name)]=[@"" stringByPaddingToLength:64 withString:@"0" startingAtIndex:0];
 Expect(folder,hashes,GameDataError::Folder);
 std::map<std::string,std::string> normalized;
 if(VerifyFiles(folder,hashes,&normalized).error!=GameDataError::Folder||normalized.size()!=15){fprintf(stderr,"FAIL import manifest handoff\n");return 1;}
 normalized.clear();VerifyFiles(folder,@[],&normalized);
 if(!normalized.empty()){fprintf(stderr,"FAIL rejected manifest handoff\n");return 1;}
 Expect(folder,nil,GameDataError::Manifest);
 Expect(folder,@[],GameDataError::Manifest);
 NSMutableDictionary* bad=[hashes mutableCopy];bad[@"game.dll"]=NSNull.null;
 Expect(folder,bad,GameDataError::Manifest);
 bad=[hashes mutableCopy];bad[@42]=bad[@"game.dll"];[bad removeObjectForKey:@"game.dll"];
 Expect(folder,bad,GameDataError::Manifest);
 unichar nul=0;NSString* suffix=[NSString stringWithCharacters:&nul length:1];
 bad=[hashes mutableCopy];bad[[@"game.dll" stringByAppendingString:suffix]]=bad[@"game.dll"];[bad removeObjectForKey:@"game.dll"];
 Expect(folder,bad,GameDataError::Manifest);
 bad=[hashes mutableCopy];bad[@"game.dll"]=[bad[@"game.dll"] stringByAppendingString:suffix];
 Expect(folder,bad,GameDataError::Manifest);
 unichar surrogate=0xD800;NSString* invalid=[NSString stringWithCharacters:&surrogate length:1];
 bad=[hashes mutableCopy];bad[@"game.dll"]=invalid;
 Expect(folder,bad,GameDataError::Manifest);
 puts("PASS actual Foundation manifest bridge");
}}
''')
binary=out/'bridge'
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-fobjc-arc','-Wno-deprecated-declarations','-framework','Foundation','-I'+str(ROOT/'platform/ios/game'),str(fixture),'-o',str(binary)],check=True,timeout=30)
subprocess.run([str(binary)],check=True,timeout=5)
