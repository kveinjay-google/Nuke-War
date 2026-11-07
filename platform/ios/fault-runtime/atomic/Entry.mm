// One full RunProcess per launch: the real guest ExitProcess calls _Exit.
#include <SDL3/SDL.h>
#include <SDL3/SDL_main.h>
#import <Foundation/Foundation.h>
#import <UIKit/UIKit.h>
#include <cstdio>
#include <climits>
#include <cerrno>
#include <sys/utsname.h>
#include "Fixture.h"
#include "atomic-build-id.h"
using namespace atomic_fixture;
namespace {
NSString *reportPath, *logPath, *runID;
NSTimeInterval started;
NSDictionary* Build() {
  NSData* data = [[NSString stringWithUTF8String:kAtomicBuildMetadata] dataUsingEncoding:NSUTF8StringEncoding];
  return [NSJSONSerialization JSONObjectWithData:data options:0 error:nil];
}
bool Save(NSDictionary* report) {
  NSError* error = nil;
  NSData* json = [NSJSONSerialization dataWithJSONObject:report options:NSJSONWritingPrettyPrinted error:&error];
  bool saved = json && [json writeToFile:reportPath options:NSDataWritingAtomic error:&error];
  if (!saved) std::fprintf(stderr, "report write failed: %s\n", error.description.UTF8String);
  return saved;
}
uint32_t Finish(recomp::Ctx& c) {
  auto r = Check(c);
  bool main = [NSThread isMainThread]; r.passed &= main;
  auto e = expected[operation];
  NSDictionary* build = Build();
  struct utsname systemInfo{};
  if (uname(&systemInfo)) std::abort();
  NSDictionary* report = @{
    @"schema": @"refrozen.optimized-atomic-runtime.v1", @"phase": @"finished",
    @"build": build, @"build_id": build[@"build_id"],
    @"operation": [NSString stringWithUTF8String:operations[operation]], @"operation_index": @(operation),
    @"mode": @(mode), @"run_id": runID, @"started_unix": @(started),
    @"finished_unix": @([NSDate date].timeIntervalSince1970),
    @"passed": @(r.passed), @"main_thread": @(main), @"finished": @(finished),
    @"linked_functions": @(recomp::kLiftedFunctionCount), @"faults": @(r.faults),
    @"invalid_record": @(r.invalid), @"resumed": @(r.resumed), @"touched": @(touched),
    @"hle_depth": @(recomp::hle::t_hle_depth), @"boundary_enabled": @YES,
    @"result_checked": @(r.checked), @"memory": @(r.memory), @"eax": @(r.eax), @"edx": @(r.edx), @"flags": @(r.flags),
    @"expected_memory": @(e.memory), @"expected_eax": @(e.eax), @"expected_edx": @(e.edx), @"expected_flags": @(e.flags),
    @"runtime_gate": @"full-runtime/combined-atomic-PE/generated-five-functions/one-process-per-case",
    @"platform": @"iPhoneOS arm64", @"os_version": UIDevice.currentDevice.systemVersion,
    @"device_model": UIDevice.currentDevice.model, @"hardware_machine": [NSString stringWithUTF8String:systemInfo.machine], @"compiler": [NSString stringWithUTF8String:__clang_version__],
    @"log": logPath.lastPathComponent, @"whole_game_seh_accepted": @NO,
    @"exclusions": @[@"unaligned atomics", @"8/16-bit opaque atomics", @"cross-page atomic semantics", @"arbitrary HLE raw memory", @"guest VirtualProtect enforcement", @"performance"]
  };
  bool saved = Save(report);
  std::fprintf(stderr, "ATOMIC_RUNTIME %s op=%s mode=%d faults=%u resumed=%u checked=%d depth=%d main=%d saved=%d\n",
    r.passed ? "PASS" : "FAIL", operations[operation], mode, r.faults, r.resumed, r.checked, recomp::hle::t_hle_depth, main, saved);
  std::fflush(stderr);
  if (!r.passed || !saved) std::abort();
  return 0;
}
recomp::hle::Registrar finishRegistrar("faulttest.dll", "Finish", 1, Finish);
}
int main(int argc, char** argv) {
  @autoreleasepool {
    bool bad = false, haveOperation = false, haveMode = false;
    for (int i = 1; i < argc; ++i) {
      constexpr const char* op = "--atomic-operation=";
      constexpr const char* flag = "--fault-mode=";
      if (!std::strncmp(argv[i], op, std::strlen(op))) {
        bad |= haveOperation || !SelectOperation(argv[i] + std::strlen(op)); haveOperation = true;
      } else if (!std::strncmp(argv[i], flag, std::strlen(flag))) {
        char* end = nullptr; errno = 0;
        long value = std::strtol(argv[i] + std::strlen(flag), &end, 10);
        bool valid = end && end != argv[i] + std::strlen(flag) && !*end && !errno && value >= 0 && value <= INT_MAX;
        bad |= haveMode || !valid;
        if (valid) mode = int(value);
        haveMode = true;
      }
    }
    if (bad || !haveOperation || !haveMode || !ValidMode(mode) || ![NSThread isMainThread]) {
      std::fprintf(stderr, "ATOMIC_RUNTIME requires main thread, --atomic-operation=NAME and --fault-mode=N\n"); return 2;
    }
    NSFileManager* fm = NSFileManager.defaultManager;
    NSString* documents = [fm URLsForDirectory:NSDocumentDirectory inDomains:NSUserDomainMask].firstObject.path;
    NSString* support = [fm URLsForDirectory:NSApplicationSupportDirectory inDomains:NSUserDomainMask].firstObject.path;
    [fm createDirectoryAtPath:support withIntermediateDirectories:YES attributes:nil error:nil];
    NSString* stem = [NSString stringWithFormat:@"atomic-%s-mode-%d", operations[operation], mode];
    reportPath = [documents stringByAppendingPathComponent:[stem stringByAppendingString:@".json"]];
    logPath = [documents stringByAppendingPathComponent:[stem stringByAppendingString:@".log"]];
    freopen(logPath.fileSystemRepresentation, "a", stderr); setvbuf(stderr, nullptr, _IONBF, 0);
    setenv("XDG_DATA_HOME", support.fileSystemRepresentation, 1);
    runID = NSUUID.UUID.UUIDString; started = [NSDate date].timeIntervalSince1970;
    NSDictionary* build = Build();
    if (!Save(@{@"schema": @"refrozen.optimized-atomic-runtime.v1", @"phase": @"started", @"passed": @NO,
                @"build_id": build[@"build_id"], @"operation": [NSString stringWithUTF8String:operations[operation]],
                @"mode": @(mode), @"run_id": runID, @"started_unix": @(started)})) return 5;
    std::fprintf(stderr, "ATOMIC_RUNTIME START op=%s mode=%d linked=%u build=%s\n",
                 operations[operation], mode, recomp::kLiftedFunctionCount, [build[@"build_id"] UTF8String]);
    NSString* pe = [NSBundle.mainBundle pathForResource:@"t" ofType:@"exe"];
    if (!pe) return 3;
    recomp::GameConfig config; config.id="atomicfixture"; config.guest_dir="C:\\T"; config.exe_name="t.exe";
    int status = recomp::RunProcess(config, pe.fileSystemRepresentation, pe.stringByDeletingLastPathComponent.fileSystemRepresentation, " ");
    std::fprintf(stderr, "ATOMIC_RUNTIME unexpected RunProcess return=%d finished=%d\n", status, finished);
    return status ? status : 4;
  }
}
