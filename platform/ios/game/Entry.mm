// SDL's iOS application bootstrap invokes SDL_main on the UIKit main thread.
// Guest execution retains the upstream synchronous main-thread stack path.
#include <SDL3/SDL.h>
#include <SDL3/SDL_main.h>
#import <Foundation/Foundation.h>
#import <UIKit/UIKit.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include "runtime/hle/hle.h"
#include "runtime/lifted.h"
#include "GameArguments.h"
#include "GameDataValidation.h"
#include "GameImportUI.h"
#include "TouchControls.h"
#include "Diagnostics.h"
#include "MouseDiagnostics.h"
#include "LanDiscovery.h"

int rf_game_main(int, char**);
namespace {
refrozen::ios::GameDataCheck VerifyFiles(NSURL* folder,id hashes,std::map<std::string,std::string>* normalized=nullptr) {
  if(normalized)normalized->clear();
  if(![hashes isKindOfClass:NSDictionary.class])return {refrozen::ios::GameDataError::Manifest,{},0};
  std::map<std::string,std::string> inputs;
  for(id name in hashes){
    id hash=hashes[name];
    if(![name isKindOfClass:NSString.class]||![hash isKindOfClass:NSString.class])
      return {refrozen::ios::GameDataError::Manifest,{},0};
    // Preserve byte lengths: a NUL suffix must not alias a canonical input.
    NSData* nameBytes=[name dataUsingEncoding:NSUTF8StringEncoding allowLossyConversion:NO];
    NSData* hashBytes=[hash dataUsingEncoding:NSUTF8StringEncoding allowLossyConversion:NO];
    if(!nameBytes.length||!hashBytes.length)
      return {refrozen::ios::GameDataError::Manifest,{},0};
    inputs.emplace(std::string(static_cast<const char*>(nameBytes.bytes),nameBytes.length),
                   std::string(static_cast<const char*>(hashBytes.bytes),hashBytes.length));
  }
  auto checked=refrozen::ios::ValidateGameData(folder.fileSystemRepresentation,inputs);
  if(normalized&&checked.error!=refrozen::ios::GameDataError::Manifest)*normalized=inputs;
  return checked;
}
const char* DataErrorDescription(refrozen::ios::GameDataError error){
  using refrozen::ios::GameDataError;
  switch(error){
    case GameDataError::Manifest:return "The App contains an invalid compiled-input manifest. Rebuild the App using the matching validated game copy.";
    case GameDataError::Folder:return "The game folder is unavailable or is a symbolic link. Place the validated TFT 1.26a files in Documents/Game.";
    case GameDataError::Missing:return "A required game file is missing. Restore the complete validated TFT 1.26a copy to Documents/Game.";
    case GameDataError::Unsafe:return "A required game path is not a regular file or contains a symbolic link. Import a regular local copy.";
    case GameDataError::Read:return "A required game file could not be read. Check file access and restore the validated local copy.";
    case GameDataError::Hash:return "The game data does not match this App's compiled TFT 1.26a input. Restore the exact validated copy used to build this App.";
    case GameDataError::None:return "Game data verified.";
  }
  return "Game data validation failed.";
}
}
int main(int argc, char** argv) {
  @autoreleasepool {
    NSFileManager* fm = NSFileManager.defaultManager;
    NSURL* support = [fm URLsForDirectory:NSApplicationSupportDirectory inDomains:NSUserDomainMask].firstObject;
    NSURL* data = [fm URLsForDirectory:NSDocumentDirectory inDomains:NSUserDomainMask].firstObject;
    NSURL* game = [data URLByAppendingPathComponent:@"Game" isDirectory:YES];
    [fm createDirectoryAtURL:support withIntermediateDirectories:YES attributes:nil error:nil];
    [fm createDirectoryAtURL:game withIntermediateDirectories:YES attributes:nil error:nil];
    RFStartDiagnostics(support);
    setenv("XDG_DATA_HOME", support.fileSystemRepresentation, 1);
    if (std::getenv("REFROZEN_AUDIO_CAPTURE")) {
      NSString* pcm = [NSTemporaryDirectory() stringByAppendingPathComponent:[NSString stringWithFormat:@"refrozen-audio-%@.pcm", NSUUID.UUID.UUIDString]];
      setenv("REFROZEN_AUDIO_DUMP", pcm.fileSystemRepresentation, 1);
    }
    std::fprintf(stderr, "ios-entry: main-thread=%d SDL=%d linked-functions=%u\n",
      [NSThread isMainThread], SDL_GetVersion(), recomp::kLiftedFunctionCount);
    // ModuleHandle is a fixed DLL-name list, not evidence of a registrar.
    struct Required { const char* dll; const char* name; };
    for (const Required& api : {Required{"kernel32.dll", "GetProcAddress"},
         Required{"opengl32.dll", "glBegin"}, Required{"dsound.dll", "#11"},
         Required{"dbghelp.dll", "MiniDumpWriteDump"}}) {
      bool found = recomp::hle::HasHandler(api.dll, api.name);
      std::fprintf(stderr, "ios-entry: registered %s!%s=%d\n", api.dll, api.name, found);
      if (!found) return 3;
    }
    NSURL* stampURL = [NSBundle.mainBundle URLForResource:@"compiled-inputs" withExtension:@"json"];
    NSData* stampData = stampURL ? [NSData dataWithContentsOfURL:stampURL] : nil;
    id parsedStamp = stampData ? [NSJSONSerialization JSONObjectWithData:stampData options:0 error:nil] : nil;
    NSDictionary* stamp = [parsedStamp isKindOfClass:NSDictionary.class] ? parsedStamp : nil;
    if (![stamp[@"host_preflight_passed"] isKindOfClass:NSNumber.class] || ![stamp[@"host_preflight_passed"] boolValue]) {
      std::fprintf(stderr, "ios-entry: host preflight or matching input check has not passed; guest execution withheld\n");
      SDL_ShowSimpleMessageBox(SDL_MESSAGEBOX_ERROR, "reFrozen", "The host preflight and matching game data must pass before starting the game. See refrozen-startup.log.", nullptr);
      return 4;
    }
    std::map<std::string,std::string> importHashes;
    std::fprintf(stderr,"ios-entry: starting data validation\n");
    auto checked=VerifyFiles(game,stamp[@"sha256"],&importHashes);
    std::fprintf(stderr,"ios-entry: data validation complete error=%d\n",static_cast<int>(checked.error));
    if((!(std::getenv("REFROZEN_AUTOMATION_SKIP_LAUNCHER")&&std::strcmp(std::getenv("REFROZEN_AUTOMATION_SKIP_LAUNCHER"),"1")==0)||!checked||std::getenv("REFROZEN_IMPORT_DATA"))&&checked.error!=refrozen::ios::GameDataError::Manifest){
      RFDiagnosticPhase("launcher");
      if(RFPresentGameImport(data,support,importHashes,@(DataErrorDescription(checked.error)),bool(checked)))
        checked=VerifyFiles(game,stamp[@"sha256"]);
    }
    if(!checked){
      const char* description=DataErrorDescription(checked.error);
      std::fprintf(stderr,"ios-entry: data-check error=%d file=%s errno=%d: %s\n",
        static_cast<int>(checked.error),checked.file.c_str(),checked.systemError,description);
      NSString* detail=checked.file.empty()?@(description):[NSString stringWithFormat:@"%s\n\nFile: %s",description,checked.file.c_str()];
      SDL_ShowSimpleMessageBox(SDL_MESSAGEBOX_ERROR,"reFrozen",detail.UTF8String,nullptr);
      return 4;
    }
    NSString* locale = stamp[@"guest_locale"];
    if (![locale isKindOfClass:NSString.class] || (![locale isEqualToString:@"en-US"] && ![locale isEqualToString:@"zh-CN"])) return 5;
    setenv("REFROZEN_GUEST_LOCALE", locale.UTF8String, 1);
    std::fprintf(stderr, "ios-entry: guest-locale=%s host-scope=%s; optimized full-game SEH acceptance remains pending\n", locale.UTF8String, [stamp[@"host_preflight_scope"] isKindOfClass:NSString.class]?[stamp[@"host_preflight_scope"] UTF8String]:"unspecified");
    // Capture uses the real presented frame and stays opt-in for diagnostics.
    if (std::getenv("REFROZEN_SHOT_EVERY")) {
      NSURL* captures = [support URLByAppendingPathComponent:@"captures" isDirectory:YES];
      [fm createDirectoryAtURL:captures withIntermediateDirectories:YES attributes:nil error:nil];
      setenv("REFROZEN_SHOT_DIR", captures.fileSystemRepresentation, 1);
    }
    // Recovery copied and activated only a private, validated snapshot above.
    std::vector<std::string> arguments;
    try {
      arguments = refrozen::ios::BuildGameArguments(game.fileSystemRepresentation, argc, argv);
    } catch (const std::invalid_argument& error) {
      std::fprintf(stderr, "ios-entry: rejected launch arguments: %s\n", error.what());
      return 6;
    }
    // Populate pointers only after owned strings are finalized; both remain
    // alive for the entire synchronous rf_game_main call.
    std::vector<char*> forwarded;
    for (std::string& argument : arguments) forwarded.push_back(argument.data());
    forwarded.push_back(nullptr);
    std::fprintf(stderr, "ios-entry: entering complete RunProcess guest-arguments=%d\n", argc - 1);
    RFDiagnosticPhase("game-running");
    SDL_AddEventWatch(RFDiagnosticMouseEvent, nullptr);
    RFInstallTouchControls();
    RFLanDiscovery* lanDiscovery=[RFLanDiscovery new];
    [lanDiscovery start];
    const int result = rf_game_main(static_cast<int>(arguments.size()), forwarded.data());
    std::fprintf(stderr, "ios-entry: complete RunProcess returned result=%d\n", result);
    [lanDiscovery stop];
    RFUninstallTouchControls();
    SDL_RemoveEventWatch(RFDiagnosticMouseEvent, nullptr);
    RFDiagnosticPhase("game-returned");
    return result;
  }
}
