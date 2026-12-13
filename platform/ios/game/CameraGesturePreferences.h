#pragma once
#import <Foundation/Foundation.h>
namespace refrozen::ios::cameragestures {
// Missing or malformed preferences use two fingers; old installs have no
// explicit choice to migrate. A saved one-finger choice survives validation.
inline NSInteger fingers(NSDictionary* preferences) {
 id value=preferences[@"cameraDragFingers"];
 return [value isKindOfClass:NSNumber.class]&&[value doubleValue]==1?1:2;
}
inline constexpr float minimumSpeed=.5f, maximumSpeed=5.f;
inline float roundedSpeed(double value) {
 if(!(value>=minimumSpeed && value<=maximumSpeed))return 1.f;
 return static_cast<int>(value*20+.5)/20.f;
}
inline float speed(NSDictionary* preferences, NSString* key) {
 id value=preferences[key];
 return [value isKindOfClass:NSNumber.class] ? roundedSpeed([value doubleValue]) : 1.f;
}
inline void normalize(NSMutableDictionary* preferences) {
 for(NSString* key in @[@"cameraDragSpeed",@"mousePointerSpeed"]) preferences[key]=@(speed(preferences,key));
 preferences[@"cameraDragFingers"]=@(fingers(preferences));
}
}
