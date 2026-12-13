#!/usr/bin/env python3
"""Execute the renderer's real initialization/allocation/owner-read gates.

The independent truth table distinguishes display feedback from detailed GPU
timing. The fixture supplies SDL's documented 0/1 environment-hint contract;
the existing ARC test owns callback and mutex lifetime verification.
"""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
metal = Path(os.environ.get('REFROZEN_METAL_SOURCE',
    ROOT/'tools/ios-media/.sources/SDL3-3.4.18/src/gpu/metal'))
source = (metal/'SDL_gpu_metal.m').read_text()
out = ROOT/'build/ios-performance-plan/presented-gate-test'
out.mkdir(parents=True, exist_ok=True)

def between(start, end, offset=0):
    first = source.index(start, offset)
    return source[first:source.index(end, first)]

fields = between('    bool nukewarTimingEnabled;', '    NWMetalTiming nukewarTiming;')
initialize = between('        renderer->nukewarTimingEnabled =',
                     '        renderer->device = device;')
allocate = between('    if (', '#ifdef SDL_PLATFORM_MACOS',
    source.index('    windowData->layer.device = renderer->device;'))
owner = between('        if (renderer->', '        // Give the caller',
    source.index('static bool METAL_INTERNAL_Submit('))
release = between('        (void)CFBridgingRelease(windowData->nukewarPresentedState);',
                  '        windowData->layer = nil;')
fixture = r'''
#import <Foundation/Foundation.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef uint64_t Uint64;
static int allocated, released, ownerReads;
static bool failAllocation;
void check(bool value, const char *message) {
 if (!value) { fprintf(stderr, "FAIL %s\n", message); exit(1); }
}
static bool SDL_GetHintBoolean(const char *name, bool fallback) {
 check(!fallback, "diagnostic hints default off");
 const char *value = getenv(name);
 return value ? strcmp(value, "0") != 0 && strcmp(value, "false") != 0 : fallback;
}
static void *SDL_GetGPUDeviceProperties(void *device) { return device; }
static Uint64 SDL_GetNumberProperty(void *properties, const char *name, int fallback) {
 (void)properties; (void)name; (void)fallback; ++ownerReads; return 42;
}
@interface NWPresentedState : NSObject
{ bool initialized; }
@end
@implementation NWPresentedState
- (instancetype)init {
 if (failAllocation) return nil;
 self = [super init];
 if (self) { ++allocated; initialized = true; }
 return self;
}
- (void)dealloc { if (initialized) ++released; }
@end
typedef struct { @FIELDS@ void *sdlGPUDevice; } MetalRenderer;
typedef struct { void *nukewarPresentedState; } MetalWindowData;
typedef struct { Uint64 nukewarOwnerFrame; } MetalCommandBuffer;
static void initialize(MetalRenderer *renderer) { @INITIALIZE@ }
static void allocate(MetalRenderer *renderer, MetalWindowData *windowData) { (void)renderer; @ALLOCATE@ }
static void readOwner(MetalRenderer *renderer, MetalCommandBuffer *metalCommandBuffer) { @OWNER@ }
static void release(MetalWindowData *windowData) { @RELEASE@ }
static void trial(const char *timing, const char *presented, bool detailed,
                  bool feedback, const char *message) { @autoreleasepool {
 if (timing) setenv("NUKEWAR_METAL_TIMING", timing, 1); else unsetenv("NUKEWAR_METAL_TIMING");
 if (presented) setenv("NUKEWAR_METAL_PRESENTED", presented, 1); else unsetenv("NUKEWAR_METAL_PRESENTED");
 MetalRenderer renderer = {0}; MetalWindowData window = {0}; MetalCommandBuffer command = {0};
 const int oldAllocated = allocated, oldReleased = released, oldReads = ownerReads;
 initialize(&renderer);
 check(renderer.nukewarTimingEnabled == detailed,
       "presented-only does not enable detailed timing");
 @autoreleasepool { allocate(&renderer, &window); }
 check((window.nukewarPresentedState != NULL) == feedback, message);
 check(allocated - oldAllocated == (int)feedback, "at most one state per swapchain");
 readOwner(&renderer, &command);
 check(ownerReads - oldReads == (int)detailed,
       "presented-only avoids per-submit owner property reads");
 @autoreleasepool { release(&window); }
 check(window.nukewarPresentedState == NULL && released - oldReleased == (int)feedback,
       "swapchain teardown releases independent state");
}}
int main(void) { @autoreleasepool {
 trial("0", "0", false, false, "both off allocate no feedback state");
 trial("0", "1", false, true, "presented-only receives drawable state");
 trial("1", "0", true, true, "detailed timing retains feedback compatibility");
 trial("1", "1", true, true, "both enabled allocate one feedback state");
 trial(NULL, NULL, false, false, "unset environment leaves feedback off");
 trial("false", "false", false, false, "explicit false leaves feedback off");
 failAllocation = true;
 trial("0", "1", false, false, "failed feedback allocation is safe");
 check(allocated == released, "every allocated state released");
 puts("PASS independent display-feedback and detailed-timing gates");
}}
'''
for token, value in [('FIELDS', fields), ('INITIALIZE', initialize),
                     ('ALLOCATE', allocate), ('OWNER', owner), ('RELEASE', release)]:
    fixture = fixture.replace('@'+token+'@', value)
(out/'fixture.m').write_text(fixture)

def run(seconds, threads, command):
    subprocess.run([sys.executable, '-I', ROOT/'scripts/ios/run_bounded.py',
        '--seconds', str(seconds), '--threads', str(threads), *command],
        check=True, timeout=seconds+10)

run(45, 24, ['xcrun', 'clang', '-O2', '-Wall', '-Wextra', '-Werror',
    '-fobjc-arc', '-fsanitize=address,undefined', '-fno-sanitize-recover=all',
    '-framework', 'Foundation', out/'fixture.m', '-o', out/'test'])
run(10, 8, [out/'test'])
