#pragma once
#import <Foundation/Foundation.h>
#include "MobileGraphics.h"
#if defined(REFROZEN_IOS)
#include "runtime/runtime.h"
#endif
#include <cstdio>

namespace refrozen::ios::graphics {
// Separate from touch layout preferences: resetting button layout cannot
// erase a pending graphics request or restore an obsolete resolution.
inline NSString* const preferenceKey=@"NukeWar.Graphics.Pending.v1";
inline int pending(NSUserDefaults* defaults) {
  id request=[defaults objectForKey:preferenceKey];
  if(![request isKindOfClass:NSDictionary.class])return 0;
  id value=request[@"percent"],revision=request[@"revision"];
  if(![value isKindOfClass:NSNumber.class]||![revision isKindOfClass:NSString.class]||![revision length])return 0;
  const double n=[value doubleValue];
  if(!std::isfinite(n)||n<50||n>100||n!=std::floor(n))return 0;
  return validPercent(int(n))?int(n):0;
}
inline void select(NSUserDefaults* defaults,int percent) {
  if(!validPercent(percent))return;
  @synchronized(defaults){[defaults setObject:@{@"percent":@(percent),@"revision":NSUUID.UUID.UUIDString} forKey:preferenceKey];}
}
inline void cancel(NSUserDefaults* defaults) { @synchronized(defaults){[defaults removeObjectForKey:preferenceKey];} }
inline bool failed(NSUserDefaults* defaults) {
  if(!pending(defaults))return false;
  id value=[defaults dictionaryForKey:preferenceKey][@"failed"];
  return [value isKindOfClass:NSNumber.class]&&[value boolValue];
}
#if defined(REFROZEN_IOS)
inline void configureStartup(recomp::GameConfig& game,DisplaySize native,NSUserDefaults* defaults) {
  @synchronized(defaults){
  const int percent=pending(defaults);
  if(!percent)return; // No pending request: original in-game preferences win.
  NSString* revision=[defaults dictionaryForKey:preferenceKey][@"revision"];
  const auto size=scaled(native,percent);
  constexpr const char* key="HKCU\\Software\\Blizzard Entertainment\\Warcraft III\\Video";
  game.registry_startup_update={{key,"reswidth",uint32_t(size.width)},{key,"resheight",uint32_t(size.height)}};
  game.registry_startup_update_complete=[defaults,revision,size](bool saved){
    std::fprintf(stderr,"mobile-graphics: startup %dx%d %s\n",size.width,size.height,saved?"saved":"save failed; request retained");
    @synchronized(defaults){
      if(saved&&[[defaults dictionaryForKey:preferenceKey][@"revision"] isEqual:revision])cancel(defaults);
      else if(!saved&&[[defaults dictionaryForKey:preferenceKey][@"revision"] isEqual:revision]){
        NSMutableDictionary* request=[[defaults dictionaryForKey:preferenceKey] mutableCopy];request[@"failed"]=@YES;
        [defaults setObject:request forKey:preferenceKey];
      }
    }
  };
  }
}
#endif
}
