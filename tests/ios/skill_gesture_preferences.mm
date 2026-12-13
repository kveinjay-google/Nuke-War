#import <Foundation/Foundation.h>
#include "SkillGesturePreferences.h"
#include "CameraGesturePreferences.h"
#include <cstdio>
#include <cstdlib>
using namespace refrozen::ios::skillgestures;
static void check(bool ok,const char* message){if(!ok){fprintf(stderr,"FAIL %s\n",message);exit(1);}}
int main(){@autoreleasepool {
 for(id value in @[@0,@(-1),@5.01,@0.49,@"2",@[],@{},NSNull.null,@(NAN),@(INFINITY)]){
  NSMutableDictionary* settings=[@{@"cameraDragSpeed":value,@"mousePointerSpeed":@0.75} mutableCopy];
  refrozen::ios::cameragestures::normalize(settings);
  check([settings[@"cameraDragSpeed"] isEqual:@1]&&[settings[@"mousePointerSpeed"] isEqual:@0.75],"independent speed validation");
 }
 for(NSNumber* value in @[@0.5,@0.75,@1,@1.5,@2,@3.25,@5]){
  check(refrozen::ios::cameragestures::speed(@{@"cameraDragSpeed":value},@"cameraDragSpeed")==value.floatValue,"preserve old and extended speeds");
 }
 check(refrozen::ios::cameragestures::fingers(nil)==2,"new install uses two finger camera");
 for(id value in @[@0,@(-1),@3,@1.5,@"1",@[],@{},NSNull.null]){
  NSMutableDictionary* camera=[@{@"cameraDragFingers":value,@"other":@42} mutableCopy];
  refrozen::ios::cameragestures::normalize(camera);
  check([camera[@"cameraDragFingers"] isEqual:@2]&&[camera[@"other"] isEqual:@42],"invalid camera setting defaults safely without erasing other preferences");
 }
 NSMutableDictionary* camera=[@{@"cameraDragFingers":@1} mutableCopy];refrozen::ios::cameragestures::normalize(camera);
 check(refrozen::ios::cameragestures::fingers(camera)==1,"explicit one finger choice survives normalization");
 check(!holdForAutocast(nil),"new install defaults to swipe autocast");
 for(id bad in @[@1,@YES,@[],@{},NSNull.null,@"unknown",@"HOLD"]){
  NSMutableDictionary* p=[@{@"skillAutoGesture":bad,@"other":@42} mutableCopy];normalize(p);
  check([p[@"skillAutoGesture"] isEqual:@"swipe"]&&!holdForAutocast(p),"invalid preference becomes safe default");
  check([p[@"other"] isEqual:@42],"normalization preserves unrelated settings");
 }
 NSMutableDictionary* p=[NSMutableDictionary dictionary];
 setChoice(p,false,1);check(holdForAutocast(p)&&selectedIndex(p,false)==1&&selectedIndex(p,true)==0,"autocast hold selects complementary swipe inspect");
 normalize(p);check(holdForAutocast(p),"normalization preserves chosen hold");
 setChoice(p,true,1);check(!holdForAutocast(p)&&selectedIndex(p,false)==0&&selectedIndex(p,true)==1,"inspect hold selects complementary swipe autocast");
 setChoice(p,true,0);check(holdForAutocast(p),"inspect swipe selects hold autocast");
 setChoice(p,false,-1);setChoice(p,true,99);check(holdForAutocast(p),"invalid segment indices leave mapping unchanged");
 NSString* suite=[@"refrozen.skill-gesture-test." stringByAppendingString:NSUUID.UUID.UUIDString];
 NSUserDefaults* store=[[NSUserDefaults alloc]initWithSuiteName:suite];
 [store setObject:p forKey:@"ReFrozen.TouchControls.v1"];
 NSUserDefaults* reopened=[[NSUserDefaults alloc]initWithSuiteName:suite];
 check(holdForAutocast([reopened dictionaryForKey:@"ReFrozen.TouchControls.v1"]),"chosen mapping reloads from persistent dictionary");
 [store removePersistentDomainForName:suite];
 puts("PASS exclusive skill gesture preferences and persistence");
}}
