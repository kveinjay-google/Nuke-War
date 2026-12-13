#import <Foundation/Foundation.h>
#include "GestureHelpContent.h"
#include <cstdio>
#include <cstdlib>
#include <limits>
using namespace refrozen::ios::gesturehelp;
static void check(bool ok,const char* message){if(!ok){fprintf(stderr,"FAIL %s\n",message);exit(1);}}
static NSDictionary* action(NSDictionary* page,NSString* name){
  for(NSDictionary* step in page[@"steps"])if([step[@"action"] isEqual:name])return step;
  return nil;
}
int main(){@autoreleasepool{
  NSArray* expected=@[@"selection",@"commands",@"camera",@"cancel",@"skills",@"skill-gestures",@"inventory",@"build-rally",@"joystick-follow",@"shops-recall",@"groups-queue",@"layout-chat"];
  for(NSNumber* language in @[@NO,@YES])for(NSNumber* mode in @[@NO,@YES]){
    NSArray* guide=pages(language.boolValue,mode.boolValue);
    check(guide.count==12,"the poster's twelve topics are individually reachable");
    check([[guide valueForKey:@"id"] isEqual:expected],"topics retain the poster's teaching order");
    for(NSDictionary* topic in guide){
      check([topic[@"title"] length]>0&&[topic[@"before"] length]>0,"every lesson states its title and prerequisites");
      NSArray* steps=topic[@"steps"];
      check(steps.count>=3,"every lesson teaches a sequence rather than a single summary");
      NSMutableSet* actions=[NSMutableSet set];
      for(NSDictionary* step in steps){
        check([step[@"text"] length]>0&&[step[@"action"] length]>0,"each numbered step has an instruction and stable action");
        [actions addObject:step[@"action"]];
      }
      check(actions.count==steps.count,"steps within a lesson are distinct");
      check([topic[@"notes"] count]>0,"every lesson identifies applicable caveats");
    }
    NSDictionary* gestures=guide[5];
    check([action(gestures,@"autocast")[@"gesture"] isEqual:mode.boolValue?@"hold":@"swipe-down"],"autocast follows the current saved setting");
    check([action(gestures,@"inspect")[@"gesture"] isEqual:mode.boolValue?@"swipe-down":@"hold"],"inspection receives the other gesture");
    check([action(guide[6],@"inspect")[@"gesture"] isEqual:@"hold"],"inventory inspection does not inherit skill gesture mapping");
    check([action(guide[11],@"edit-layout")[@"gesture"] isEqual:@"hold"],"fixed shortcut hold remains layout editing");
  }
  NSArray* normal=pages(YES,NO);NSArray* reversed=pages(YES,YES);NSArray* chinese=pages(NO,NO);
  for(NSUInteger i=0;i<normal.count;i++){
    check(![normal[i][@"title"] isEqual:chinese[i][@"title"]],"all lesson titles are localized");
    if(i!=5)check([normal[i] isEqual:reversed[i]],"mapping changes do not rewrite unrelated gestures");
  }
  check([normal[6][@"before"] containsString:@"tap a ground item"]&&[chinese[6][@"before"] containsString:@"轻点地面物品可拾取"],"item help teaches pickup before use");
  check([action(normal[6],@"use")[@"text"] containsString:@"Tap an inventory item to use"],"item help teaches tap use");
  check([action(chinese[6],@"use")[@"text"] containsString:@"轻点背包物品即可使用"],"Chinese item help teaches tap use");
  check([action(normal[6],@"tap-drop")[@"text"] containsString:@"Drop / Give"]&&[action(chinese[6],@"tap-drop")[@"text"] containsString:@"取消"],"item help teaches explicit transfer and cancel");
  check(![normal[5][@"steps"] isEqual:reversed[5][@"steps"]],"mapping switch refreshes visible instructions");
  check(clampPage(-1)==0&&clampPage(12)==11,"direct topic jumps stay within the guide");
  check(adjacentPage(0,-1)==0&&adjacentPage(11,1)==11,"first and last lessons never wrap");
  check(adjacentPage(4,1)==5&&adjacentPage(4,-1)==3,"sequential navigation advances exactly one lesson");
  check(adjacentPage(5,0)==5,"no direction preserves the current lesson");
  check(adjacentPage(std::numeric_limits<NSInteger>::max(),1)==11&&adjacentPage(std::numeric_limits<NSInteger>::min(),-1)==0,"extreme restored indices cannot overflow navigation");
  puts("PASS twelve bilingual lessons, exclusive gesture mapping, stable unrelated actions and bounded navigation");
}}
