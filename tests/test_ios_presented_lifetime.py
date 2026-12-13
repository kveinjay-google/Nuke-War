#!/usr/bin/env python3
"""ARC lifetime of the production presented handler; no GPU or display needed."""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
metal = Path(os.environ.get('REFROZEN_METAL_SOURCE', ROOT/'tools/ios-media/.sources/SDL3-3.4.18/src/gpu/metal'))
out = ROOT/'build/ios-performance-plan/presented-lifetime-test'
out.mkdir(parents=True, exist_ok=True)
fixture = r'''
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <pthread.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
typedef uint64_t Uint64;
typedef struct { int value; } SDL_AtomicInt;
typedef pthread_mutex_t SDL_Mutex;
static uint64_t clockNS;
static int locks, destroyed, logCount;
static bool allocationFails;
static char lastLog[16384];
static Uint64 SDL_GetTicksNS(void) { return clockNS; }
static int SDL_AddAtomicInt(SDL_AtomicInt *a, int n) {int old=a->value; a->value+=n; return old;}
static SDL_Mutex *SDL_CreateMutex(void) {
 if(allocationFails)return NULL;
 SDL_Mutex *m=malloc(sizeof(*m)); pthread_mutex_init(m,NULL); ++locks; return m;
}
static void SDL_DestroyMutex(SDL_Mutex*m){if(m){pthread_mutex_destroy(m);free(m);++destroyed;}}
static void SDL_LockMutex(SDL_Mutex*m){pthread_mutex_lock(m);}
static void SDL_UnlockMutex(SDL_Mutex*m){pthread_mutex_unlock(m);}
static void SDL_Log(const char*fmt,...){va_list a;va_start(a,fmt);vsnprintf(lastLog,sizeof(lastLog),fmt,a);va_end(a);++logCount;}
#define SDL_snprintf snprintf
#include "SDL_nukewar_presented_objc.h"
@interface TestDrawable : NSObject<MTLDrawable>
@property(nonatomic) CFTimeInterval presentedTime;
@property(nonatomic) NSUInteger drawableID;
@property(nonatomic,copy) MTLDrawablePresentedHandler handler;
- (void)deliver;
@end
@implementation TestDrawable
- (void)present {}
- (void)presentAtTime:(CFTimeInterval)t {(void)t;}
- (void)presentAfterMinimumDuration:(CFTimeInterval)t {(void)t;}
- (void)addPresentedHandler:(MTLDrawablePresentedHandler)block {self.handler=block;}
- (void)deliver {MTLDrawablePresentedHandler h=self.handler; self.handler=nil; if(h)h(self);}
@end
void check(bool b,const char*s){if(!b){fprintf(stderr,"FAIL %s\n",s);exit(1);}}
int main(void){@autoreleasepool {
 TestDrawable *d=[TestDrawable new];
 NWPresentedAttach(d,nil);
 check(d.handler==nil&&locks==0,"disabled attaches no handler or lock");
 allocationFails=true;
 check([NWPresentedState new]==nil,"failed mutex allocation disables diagnostics");
 allocationFails=false;
 NWPresentedState *state=[NWPresentedState new];
 __weak NWPresentedState *weakState=state;
 void *windowOwner=(void*)CFBridgingRetain(state);
 state=nil;
 NWPresentedAttach(d,(__bridge NWPresentedState*)windowOwner);
 check(d.handler!=nil,"enabled registers presented handler");
 (void)CFBridgingRelease(windowOwner);
 check(weakState!=nil&&destroyed==0,"callback retains state after window release");
 d.drawableID=0;d.presentedTime=1.;clockNS=1;
 [d deliver];
 check(weakState==nil&&destroyed==1,"last callback releases diagnostic state");
 state=[NWPresentedState new];
 d.drawableID=0;d.presentedTime=1.;clockNS=10;
 NWPresentedAttach(d,state);[d deliver];
 check(logCount==0,"no per-frame logging");
 d.drawableID=2;d.presentedTime=1.030;clockNS=11;
 NWPresentedAttach(d,state);[d deliver];
 d.drawableID=1;d.presentedTime=1.010;clockNS=5000000010ull;
 NWPresentedAttach(d,state);[d deliver];
 check(logCount==1&&strstr(lastLog,"valid=1")&&strstr(lastLog,"intervals=2")&&strstr(lastLog,"duration_ms=30.000000")&&strstr(lastLog,"40:1,80:1"),"callback uses actual presentation times not callback clock");
 d.drawableID=3;d.presentedTime=0;clockNS=10000000010ull;
 NWPresentedAttach(d,state);[d deliver];
 check(logCount==2&&strstr(lastLog,"skipped=1")&&strstr(lastLog,"intervals=0"),"skipped drawable excluded from throughput");
 state=nil;
 check(locks==destroyed,"all created diagnostic locks released");
 puts("PASS presented handler ARC lifecycle and callback timestamps");
}}
'''
(out/'fixture.m').write_text(fixture)
def run(seconds, threads, command):
    subprocess.run([sys.executable, '-I', ROOT/'scripts/ios/run_bounded.py', '--seconds', str(seconds),
                    '--threads', str(threads), *command], check=True, timeout=seconds+10)
# Apple clang/ld peaked at 19 aggregate threads while compiling this single
# translation unit. Keep its measured compiler allowance separate from the
# executable's strict eight-thread ceiling below; no test worker pool grows.
run(45, 24, ['xcrun', 'clang', '-O2', '-Wall', '-Wextra', '-Werror', '-Wno-unused-function',
             '-fobjc-arc', '-fsanitize=address,undefined', '-fno-sanitize-recover=all',
             '-I'+str(metal), '-framework', 'Foundation', '-framework', 'Metal',
             out/'fixture.m', '-o', out/'test'])
run(10, 8, [out/'test'])
