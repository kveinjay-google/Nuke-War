#import <UIKit/UIKit.h>
#include "Diagnostics.h"
#include "DiagnosticLogStore.h"
#include "NativeEntryDiagnostics.h"
#include <mutex>
#include <sys/utsname.h>
#include <mach/mach.h>

namespace {
constexpr size_t partLimit = 4 * 1024 * 1024;
std::mutex logMutex;
refrozen::ios::DiagnosticLogStore store;
dispatch_source_t rotationTimer;
NSURL* sessionDirectory;
NSMutableDictionary* metadata;
bool started = false;

void SaveMetadata() {
  NSData* data = [NSJSONSerialization dataWithJSONObject:metadata options:NSJSONWritingPrettyPrinted error:nil];
  [data writeToURL:[sessionDirectory URLByAppendingPathComponent:@"session.json"] options:NSDataWritingAtomic error:nil];
}
}

void RFDiagnosticPhase(const char* phase) {
  std::lock_guard lock(logMutex);
  if (!started) return;
  metadata[@"phase"] = @(phase);
  metadata[@"updated"] = NSDate.date.description;
  SaveMetadata();
  std::fprintf(stderr, "diagnostics-phase: %s\n", phase);
}

void RFStartDiagnostics(NSURL* support) {
  std::lock_guard lock(logMutex);
  if (started) {
    metadata[@"entry_invocations"] = @(refrozen::ios::RecordNativeEntryDiagnostics(stderr, [metadata[@"phase"] UTF8String]));
    SaveMetadata();
    return;
  }
  NSFileManager* fm = NSFileManager.defaultManager;
  // Fixed private slots bound both session count and disk use. Previous legacy
  // logs are only read during export and are never extended by this version.
  NSURL* root = [support URLByAppendingPathComponent:@"Diagnostics" isDirectory:YES];
  // Choose by durable metadata, rather than a preference that may not have
  // flushed before an abrupt exit. Preserve the two most recent sessions.
  NSInteger slot=0;NSDate* oldest=NSDate.distantFuture;
  for(NSInteger candidate=0;candidate<3;++candidate){
    NSURL* folder=[root URLByAppendingPathComponent:[NSString stringWithFormat:@"session%ld",(long)candidate] isDirectory:YES];
    NSDate* modified=nil;
    [[folder URLByAppendingPathComponent:@"session.json"] getResourceValue:&modified forKey:NSURLContentModificationDateKey error:nil];
    if(!modified){slot=candidate;break;}
    if([modified compare:oldest]==NSOrderedAscending){slot=candidate;oldest=modified;}
  }
  sessionDirectory = [root URLByAppendingPathComponent:[NSString stringWithFormat:@"session%ld",(long)slot] isDirectory:YES];
  NSError* error = nil;
  if (![fm createDirectoryAtURL:sessionDirectory withIntermediateDirectories:YES attributes:nil error:&error] ||
      !store.start(sessionDirectory.fileSystemRepresentation, partLimit, STDERR_FILENO)) {
    std::fprintf(stderr, "diagnostics: cannot open session log errno=%d\n", errno);
    return;
  }
  setvbuf(stderr, nullptr, _IONBF, 0);
  dup2(STDERR_FILENO, STDOUT_FILENO);
  setvbuf(stdout, nullptr, _IONBF, 0);
  struct utsname machine{};uname(&machine);
  NSDictionary* info = NSBundle.mainBundle.infoDictionary;
  metadata = [@{@"session":NSUUID.UUID.UUIDString, @"started":NSDate.date.description,
    @"pid":@(getpid()), @"entry_invocations":@(refrozen::ios::RecordNativeEntryDiagnostics(stderr, "entry")),
    @"phase":@"entry", @"bundle":NSBundle.mainBundle.bundleIdentifier?:@"unknown",
    @"version":info[@"CFBundleShortVersionString"]?:@"unknown", @"build":info[@"CFBundleVersion"]?:@"unknown",
    @"hardware":@(machine.machine), @"os":UIDevice.currentDevice.systemVersion,
    @"retention":@"Three sessions, each startup part plus two rotating tail parts, 4 MiB per part. Rotation polled every 250 ms. System .ips reports require iOS Settings Analytics Data."} mutableCopy];
  SaveMetadata();started = true;
  std::fprintf(stderr, "diagnostics-session: %s\n", metadata.description.UTF8String);
  rotationTimer = dispatch_source_create(DISPATCH_SOURCE_TYPE_TIMER, 0, 0, dispatch_get_global_queue(QOS_CLASS_UTILITY,0));
  dispatch_source_set_timer(rotationTimer, dispatch_time(DISPATCH_TIME_NOW, NSEC_PER_SEC/4), NSEC_PER_SEC/4, NSEC_PER_SEC/20);
  dispatch_source_set_event_handler(rotationTimer, ^{
    std::lock_guard guard(logMutex);
    // Protect stdio record boundaries. FaultHandler's raw write(2) continues
    // to work on this descriptor, including when no UIKit run loop is active.
    flockfile(stderr);flockfile(stdout);
    if (store.rotate()) dup2(STDERR_FILENO, STDOUT_FILENO);
    funlockfile(stdout);funlockfile(stderr);
    static unsigned ticks=0;
    if(++ticks%40==0){
      task_vm_info_data_t vm{};mach_msg_type_number_t count=TASK_VM_INFO_COUNT;
      if(task_info(mach_task_self(),TASK_VM_INFO,reinterpret_cast<task_info_t>(&vm),&count)==KERN_SUCCESS)
        std::fprintf(stderr,"diagnostics-memory: footprint=%llu resident=%llu thermal=%ld\n",(unsigned long long)vm.phys_footprint,(unsigned long long)vm.resident_size,(long)NSProcessInfo.processInfo.thermalState);
    }
  });
  dispatch_resume(rotationTimer);
  for (NSString* name in @[UIApplicationDidEnterBackgroundNotification, UIApplicationWillEnterForegroundNotification,
                           UIApplicationDidReceiveMemoryWarningNotification]) {
    [NSNotificationCenter.defaultCenter addObserverForName:name object:nil queue:nil usingBlock:^(NSNotification* note) {
      std::fprintf(stderr,"diagnostics-lifecycle: %s time=%s thermal=%ld\n",note.name.UTF8String,NSDate.date.description.UTF8String,(long)NSProcessInfo.processInfo.thermalState);
    }];
  }
}

NSURL* RFExportDiagnostics(NSURL* support, NSError** error) {
  std::lock_guard lock(logMutex);
  fflush(stderr);fflush(stdout);
  NSURL* cache = [NSFileManager.defaultManager URLsForDirectory:NSCachesDirectory inDomains:NSUserDomainMask].firstObject;
  NSURL* output = [cache URLByAppendingPathComponent:@"Nuke-War-diagnostics.txt"];
  NSURL* partial = [cache URLByAppendingPathComponent:@"Nuke-War-diagnostics.partial"];
  int fd = open(partial.fileSystemRepresentation, O_WRONLY|O_CREAT|O_NOFOLLOW|O_NONBLOCK|O_CLOEXEC, 0600);
  if (fd < 0) { if(error)*error=[NSError errorWithDomain:NSPOSIXErrorDomain code:errno userInfo:nil];return nil; }
  struct stat st{};
  if(fstat(fd,&st)||!S_ISREG(st.st_mode)||ftruncate(fd,0)){
    close(fd);if(error)*error=[NSError errorWithDomain:NSPOSIXErrorDomain code:EIO userInfo:nil];return nil;
  }
  std::string header = "Nuke War diagnostics v1\nIncludes all retained app log parts. Slots are reused after three launches.\nPart0 preserves startup. Part1/2 are ordered by continuation sequence in each header.\nLegacy/subsystem files are tails with omitted-byte markers. No game files, registry, keys, maps or saves are collected.\nA missing game-return phase indicates an interrupted session, including force quit or OS termination.\nFor native iOS crash/jetsam reports also export the matching .ips from Settings > Privacy & Security > Analytics & Improvements > Analytics Data.\n";
  bool ok = refrozen::ios::WriteDiagnosticBytes(fd, header.data(), header.size());
  auto append = [&](NSURL* path,size_t limit){if(ok)ok=refrozen::ios::AppendDiagnosticFile(fd,path.fileSystemRepresentation,limit);};
  NSURL* root = [support URLByAppendingPathComponent:@"Diagnostics" isDirectory:YES];
  for(unsigned slot=0;slot<3;++slot){
    NSURL* folder=[root URLByAppendingPathComponent:[NSString stringWithFormat:@"session%u",slot] isDirectory:YES];
    const auto label="\n=== session slot "+std::to_string(slot)+" ===\n";
    if(ok)ok=refrozen::ios::WriteDiagnosticBytes(fd,label.data(),label.size());
    append([folder URLByAppendingPathComponent:@"session.json"],16384);
    for(unsigned part=0;part<3;++part)append([folder URLByAppendingPathComponent:[NSString stringWithFormat:@"part%u.log",part]],partLimit);
  }
  for(NSString* name in @[@"refrozen-startup.log",@"refrozen-popup-diagnostic.log",@"refrozen-hud-diagnostic.log"])
    append([support URLByAppendingPathComponent:name],2*1024*1024);
  // The runtime can redirect stderr to its own fatal report. Include its
  // reports separately, plus watchdog reports which never reach stderr.
  for (NSString* kind in @[@"crash", @"hang"]) {
    NSString* directory = [kind isEqualToString:@"crash"] ? @"crashes" : @"hangs";
    NSURL* folder = [[support URLByAppendingPathComponent:@"refrozen" isDirectory:YES]
      URLByAppendingPathComponent:directory isDirectory:YES];
    NSArray<NSURL*>* files = [NSFileManager.defaultManager contentsOfDirectoryAtURL:folder
      includingPropertiesForKeys:@[NSURLContentModificationDateKey] options:0 error:nil];
    NSPredicate* allowed = [NSPredicate predicateWithBlock:^BOOL(NSURL* file, NSDictionary* bindings) {
      (void)bindings;
      return [file.lastPathComponent hasPrefix:[kind stringByAppendingString:@"-"]] &&
        [file.pathExtension isEqualToString:@"txt"];
    }];
    files = [[files filteredArrayUsingPredicate:allowed] sortedArrayUsingComparator:^NSComparisonResult(NSURL* a, NSURL* b) {
      NSDate* left = nil; NSDate* right = nil;
      [a getResourceValue:&left forKey:NSURLContentModificationDateKey error:nil];
      [b getResourceValue:&right forKey:NSURLContentModificationDateKey error:nil];
      return [(right ?: NSDate.distantPast) compare:(left ?: NSDate.distantPast)];
    }];
    const auto label = "\n=== runtime " + std::string(kind.UTF8String) + " reports (latest three) ===\n";
    if (ok) ok = refrozen::ios::WriteDiagnosticBytes(fd, label.data(), label.size());
    for (NSUInteger i = 0; i < MIN(files.count, 3u); ++i) append(files[i], 2*1024*1024);
  }
  if (close(fd)) ok=false;
  if(ok&&rename(partial.fileSystemRepresentation,output.fileSystemRepresentation))ok=false;
  if (!ok) { if(error)*error=[NSError errorWithDomain:NSPOSIXErrorDomain code:EIO userInfo:nil];return nil; }
  return output;
}
