// The self-authored guest is exactly the host regression fixture; one real
// RunProcess per launch, because its guest ExitProcess really calls _Exit.
#include <SDL3/SDL.h>
#include <SDL3/SDL_main.h>
#import <Foundation/Foundation.h>
#import <UIKit/UIKit.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include "runtime/runtime.h"
#include "runtime/hle/hle.h"
#include "runtime/lifted.h"
#include "fault-build-id.h"
#ifndef RECOMP_FAULTABLE_MEMORY
#error This controlled fixture requires the opt-in faultable memory boundary
#endif
namespace {
int mode = -1, touched = 0, finished = 0;
NSString* reportPath;
NSString* logPath;
NSString* runID;
NSTimeInterval started;
uint32_t Mode(recomp::Ctx&) { return uint32_t(mode); }
uint32_t Touch(recomp::Ctx&) { ++touched; return 0; }
uint32_t Callback(recomp::Ctx& c) {
  return recomp::CallGuest(c, recomp::hle::Arg(c, 0), {});
}
uint32_t Finish(recomp::Ctx& c) {
  ++finished;
  const unsigned resumed = recomp::hle::Arg(c, 0);
  const unsigned faults = recomp::Rd32(0x402F08), invalid = recomp::Rd32(0x402F0C);
  const bool main = [NSThread isMainThread];
  const bool passed = main && finished == 1 && recomp::kLiftedFunctionCount == 5 &&
      faults == unsigned(1 + bool(mode & 32) + bool(mode & 64)) && !invalid &&
      resumed == unsigned(mode & 1) && recomp::hle::t_hle_depth == 1 &&
      touched == int((mode & 2) != 0 && !(mode & 16));
  NSData* buildJSON = [[NSString stringWithUTF8String:kFaultBuildMetadata] dataUsingEncoding:NSUTF8StringEncoding];
  NSDictionary* build = [NSJSONSerialization JSONObjectWithData:buildJSON options:0 error:nil];
  NSDictionary* report = @{
    @"build": build, @"build_id": build[@"build_id"],
    @"schema": @"refrozen.optimized-fault-runtime.v1", @"phase": @"finished",
    @"run_id": runID, @"started_unix": @(started), @"finished_unix": @([NSDate date].timeIntervalSince1970), @"mode": @(mode),
    @"passed": @(passed), @"main_thread": @(main), @"finished": @(finished),
    @"linked_functions": @(recomp::kLiftedFunctionCount), @"faults": @(faults),
    @"invalid_record": @(invalid), @"resumed": @(resumed), @"touched": @(touched),
    @"hle_depth": @(recomp::hle::t_hle_depth), @"boundary_enabled": @YES,
    @"runtime_gate": @"full-runtime/synthetic-PE/generated-five-functions/one-process-per-mode",
    @"runtime_optimization": @"Release default -O3; dispatch/HLE/process -O2; -DNDEBUG -flto=thin",
    @"generated_optimization": @"-O2 -flto=thin -fnon-call-exceptions -fno-omit-frame-pointer -mno-omit-leaf-frame-pointer",
    @"platform": @"iPhoneOS arm64", @"os_version": UIDevice.currentDevice.systemVersion,
    @"device_model": UIDevice.currentDevice.model, @"compiler": [NSString stringWithUTF8String:__clang_version__],
    @"log": logPath.lastPathComponent,
    @"whole_game_seh_accepted": @NO,
    @"exclusions": @[@"raw atomics", @"arbitrary HLE raw memory", @"all nested-unwind combinations", @"performance"]
  };
  NSError* error = nil;
  NSData* json = [NSJSONSerialization dataWithJSONObject:report options:NSJSONWritingPrettyPrinted error:&error];
  bool saved = json && [json writeToFile:reportPath options:NSDataWritingAtomic error:&error];
  std::fprintf(stderr, "FAULT_RUNTIME %s mode=%d faults=%u resumed=%u touched=%d depth=%d main=%d saved=%d\n",
      passed ? "PASS" : "FAIL", mode, faults, resumed, touched, recomp::hle::t_hle_depth, main, saved);
  if (!saved) std::fprintf(stderr, "report write failed: %s\n", error.description.UTF8String);
  std::fflush(stderr);
  if (!passed || !saved) std::abort();
  return 0;
}
recomp::hle::Registrar a("faulttest.dll", "Mode", 0, Mode),
    b("faulttest.dll", "Finish", 1, Finish), c("faulttest.dll", "Touch", 0, Touch),
    d("faulttest.dll", "Callback", 1, Callback);
}
int main(int argc, char** argv) {
  @autoreleasepool {
    for (int i = 1; i < argc; ++i) {
      constexpr const char* prefix = "--fault-mode=";
      if (!std::strncmp(argv[i], prefix, std::strlen(prefix))) {
        char* end = nullptr;
        long value = std::strtol(argv[i] + std::strlen(prefix), &end, 10);
        if (end && !*end) mode = int(value);
      }
    }
    bool valid = false;
    for (int candidate : {0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,32,33,40,41,65,73,97})
      valid |= mode == candidate;
    if (!valid || ![NSThread isMainThread]) {
      std::fprintf(stderr, "FAULT_RUNTIME requires main thread and --fault-mode=N (one of the 25 fixture modes)\n");
      return 2;
    }
    NSFileManager* fm = NSFileManager.defaultManager;
    NSString* documents = [fm URLsForDirectory:NSDocumentDirectory inDomains:NSUserDomainMask].firstObject.path;
    NSString* support = [fm URLsForDirectory:NSApplicationSupportDirectory inDomains:NSUserDomainMask].firstObject.path;
    [fm createDirectoryAtPath:support withIntermediateDirectories:YES attributes:nil error:nil];
    reportPath = [documents stringByAppendingPathComponent:[NSString stringWithFormat:@"fault-runtime-mode-%d.json", mode]];
    logPath = [documents stringByAppendingPathComponent:[NSString stringWithFormat:@"fault-runtime-mode-%d.log", mode]];
    freopen(logPath.fileSystemRepresentation, "a", stderr);
    setvbuf(stderr, nullptr, _IONBF, 0);
    setenv("XDG_DATA_HOME", support.fileSystemRepresentation, 1);
    runID = NSUUID.UUID.UUIDString;
    started = [NSDate date].timeIntervalSince1970;
    // Replace any previous success before guest execution; a crash cannot
    // leave an old passing JSON looking like this launch's result.
    NSDictionary* pending = @{@"schema": @"refrozen.optimized-fault-runtime.v1",
      @"phase": @"started", @"passed": @NO, @"mode": @(mode), @"run_id": runID,
      @"started_unix": @(started)};
    NSData* pendingJSON = [NSJSONSerialization dataWithJSONObject:pending options:NSJSONWritingPrettyPrinted error:nil];
    if (![pendingJSON writeToFile:reportPath options:NSDataWritingAtomic error:nil]) return 5;
    std::fprintf(stderr, "FAULT_RUNTIME START mode=%d argc=%d main=%d linked=%u boundary=1\n", mode, argc, [NSThread isMainThread], recomp::kLiftedFunctionCount);
    NSString* pe = [NSBundle.mainBundle pathForResource:@"t" ofType:@"exe"];
    if (!pe) { std::fprintf(stderr, "missing self-authored t.exe resource\n"); return 3; }
    recomp::GameConfig config;
    config.id = "faultfixture"; config.guest_dir = "C:\\T"; config.exe_name = "t.exe";
    int status = recomp::RunProcess(config, pe.fileSystemRepresentation,
        pe.stringByDeletingLastPathComponent.fileSystemRepresentation, " ");
    // Reaching this line is unexpected: the real guest ExitProcess exits.
    std::fprintf(stderr, "FAULT_RUNTIME unexpected RunProcess return=%d finished=%d\n", status, finished);
    return status ? status : 4;
  }
}
