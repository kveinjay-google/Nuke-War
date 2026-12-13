#pragma once
#import <Foundation/Foundation.h>
namespace refrozen::ios::skillgestures {
// One canonical preference makes conflicting assignments unrepresentable.
// 0 = downward swipe, 1 = stationary hold; detail inspection is the complement.
inline bool holdForAutocast(NSDictionary* preferences) {
 id value=preferences[@"skillAutoGesture"];
 return [value isKindOfClass:NSString.class]&&[value isEqualToString:@"hold"];
}
inline void normalize(NSMutableDictionary* preferences) {
 preferences[@"skillAutoGesture"]=holdForAutocast(preferences)?@"hold":@"swipe";
}
inline NSInteger selectedIndex(NSDictionary* preferences,bool inspect) {
 const bool hold=holdForAutocast(preferences);
 return (inspect?!hold:hold)?1:0;
}
inline void setChoice(NSMutableDictionary* preferences,bool inspect,NSInteger index) {
 if(index<0||index>1)return;
 const bool hold=inspect?index==0:index==1;
 preferences[@"skillAutoGesture"]=hold?@"hold":@"swipe";
}
}
