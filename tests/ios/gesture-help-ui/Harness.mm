#import <UIKit/UIKit.h>
#include "GestureHelpView.h"
#include <cmath>

// This fixture is compiled without launching UIKit by default. Its assertions
// are ready for a later explicitly bounded simulator run, in a test-only app.
static NSUInteger checks=0;
static void Require(BOOL condition,NSString* reason){
  ++checks;
  if(!condition)@throw [NSException exceptionWithName:@"GestureHelpFailure" reason:reason userInfo:nil];
}
static UIView* Find(UIView* root,NSString* identifier){
  if([root.accessibilityIdentifier isEqualToString:identifier])return root;
  for(UIView* child in root.subviews){UIView* match=Find(child,identifier);if(match)return match;}
  return nil;
}
static UILabel* Text(RFGestureHelpView* view,NSString* suffix){
  UIView* found=Find(view,[@"launcher.gestures." stringByAppendingString:suffix]);
  Require([found isKindOfClass:UILabel.class],[@"Missing label: " stringByAppendingString:suffix]);
  return (UILabel*)found;
}
static UIButton* Button(RFGestureHelpView* view,NSString* suffix){
  UIView* found=Find(view,[@"launcher.gestures." stringByAppendingString:suffix]);
  Require([found isKindOfClass:UIButton.class],[@"Missing button: " stringByAppendingString:suffix]);
  return (UIButton*)found;
}
static BOOL Close(CGFloat a,CGFloat b){return fabs(a-b)<=.5;}
static BOOL SameRect(CGRect a,CGRect b){
  return Close(a.origin.x,b.origin.x)&&Close(a.origin.y,b.origin.y)&&Close(a.size.width,b.size.width)&&Close(a.size.height,b.size.height);
}
static void VerifyNavigation(RFGestureHelpView* view,NSInteger page){
  Require(view.currentPage==page,@"Displayed lesson disagrees with requested page");
  Require([Button(view,@"previous") isEnabled]==(page>0),@"Previous availability is wrong");
  Require([Button(view,@"next") isEnabled]==(page<11),@"Next availability is wrong");
  Require([Text(view,@"position").text isEqualToString:[NSString stringWithFormat:@"%ld / 12",(long)page+1]],@"Visible page count is wrong");
  UIButton* topics=Button(view,@"topics");
  Require(topics.showsMenuAsPrimaryAction&&topics.menu.children.count==12,@"Topic menu must expose all twelve lessons");
  NSInteger selected=0;
  for(NSUInteger i=0;i<topics.menu.children.count;i++){
    UIMenuElement* item=topics.menu.children[i];
    Require([item isKindOfClass:UIAction.class],@"Every topic must be an actionable menu item");
    if(((UIAction*)item).state==UIMenuElementStateOn){++selected;Require((NSInteger)i==page,@"Topic menu selected the wrong lesson");}
  }
  Require(selected==1,@"Topic menu must select exactly the visible lesson");
}
static void VerifyLayout(RFGestureHelpView* view,UIImage* atlas){
  [view setNeedsLayout];[view layoutIfNeeded];
  UIScrollView* scroll=(UIScrollView*)Find(view,@"launcher.gestures.scroll");
  Require([scroll isKindOfClass:UIScrollView.class],@"Lesson needs a vertical reading scroll view");
  Require(scroll.bounds.size.height>44,@"Reading viewport disappeared in short landscape");
  Require(Close(scroll.contentSize.width,scroll.bounds.size.width),@"Lesson must not scroll horizontally");
  UILabel* title=Text(view,@"title");UIView* canvas=title.superview;
  Require([canvas isDescendantOfView:scroll],@"Instructions must scroll together");
  Require(title.text.length>0&&Text(view,@"before").text.length>0&&Text(view,@"notes").text.length>0,@"Visible lesson is incomplete");
  NSMutableArray<UILabel*>* labels=[NSMutableArray array];UIView* art=nil;
  for(UIView* child in canvas.subviews){
    if([child isKindOfClass:UILabel.class])[labels addObject:(UILabel*)child];
    else if(child.layer.contents)art=child;
  }
  Require(labels.count>=6,@"Lesson needs a title, prerequisite, multiple steps and caveat");
  Require(art&&!art.hidden&&art.layer.contents!=nil,@"The installed atlas must actually appear in the reader");
  CGRect cell=art.layer.contentsRect;
  Require(fabs(cell.origin.x-(view.currentPage%3)/3.0)<.0001&&fabs(cell.origin.y-(view.currentPage/3)/4.0)<.0001&&fabs(cell.size.width-1.0/3.0)<.0001&&fabs(cell.size.height-.25)<.0001,@"Reader selected the wrong atlas topic");
  CGFloat aspect=(atlas.size.width/3)/(atlas.size.height/4);
  Require(fabs(art.bounds.size.width/art.bounds.size.height-aspect)<.01,@"Topic illustration must preserve its cell aspect ratio");
  Require(art.bounds.size.width>=MIN(view.bounds.size.width,1100)*.25,@"Topic illustration was reduced to a tiny poster");
  for(UILabel* label in labels){
    Require(label.numberOfLines==0&&label.font.pointSize>=17,@"Instructions must remain readable and multiline");
    CGRect frame=label.frame;
    Require(frame.origin.x>=0&&CGRectGetMaxX(frame)<=scroll.contentSize.width+.5&&frame.origin.y>=0&&CGRectGetMaxY(frame)<=scroll.contentSize.height+.5,@"A reading block overflows the scrollable page");
    CGFloat needed=[label sizeThatFits:CGSizeMake(frame.size.width,CGFLOAT_MAX)].height;
    Require(frame.size.height+.5>=needed,@"A reading block clips its final line");
    Require(CGRectIsEmpty(CGRectIntersection(CGRectInset(frame,.5,.5),CGRectInset(art.frame,.5,.5))),@"Illustration overlaps instructional text");
    for(UILabel* other in labels)if(other!=label){
      Require(CGRectIsEmpty(CGRectIntersection(CGRectInset(frame,.5,.5),CGRectInset(other.frame,.5,.5))),@"Independent reading blocks overlap");
    }
  }
  // A short landscape reader must open with its title beside the art.
  if(view.bounds.size.width>=520&&view.bounds.size.height<view.bounds.size.width*.65){
    Require(title.frame.origin.y<44&&title.frame.origin.x>=CGRectGetMaxX(art.frame)+20,@"Landscape artwork pushes the title below the initial viewport");
  }
  NSArray<UIView*>* nav=@[Button(view,@"previous"),Text(view,@"position"),Button(view,@"topics"),Button(view,@"next")];
  NSMutableArray<NSValue*>* before=[NSMutableArray array];
  for(UIView* control in nav){
    Require(![control isDescendantOfView:scroll],@"Pagination must remain outside the scrolling content");
    CGRect frame=[control convertRect:control.bounds toView:view];[before addObject:[NSValue valueWithCGRect:frame]];
    Require(frame.origin.x>=0&&frame.origin.y>=CGRectGetMaxY(scroll.frame)&&CGRectGetMaxX(frame)<=view.bounds.size.width+.5&&CGRectGetMaxY(frame)<=view.bounds.size.height+.5,@"Pagination leaves the visible reader bounds");
    if([control isKindOfClass:UIButton.class])Require(frame.size.width>=44&&frame.size.height>=44,@"Pagination touch target is too small");
  }
  [scroll setContentOffset:CGPointMake(0,MAX(0,scroll.contentSize.height-scroll.bounds.size.height)) animated:NO];
  [view layoutIfNeeded];
  for(NSUInteger i=0;i<nav.count;i++)Require(SameRect([nav[i] convertRect:nav[i].bounds toView:view],before[i].CGRectValue),@"Pagination moves when the lesson scrolls");
  CGRect finalNote=[Text(view,@"notes") convertRect:Text(view,@"notes").bounds toView:view];
  Require(CGRectGetMaxY(finalNote)<=CGRectGetMaxY(scroll.frame)+.5&&CGRectGetMaxY(finalNote)>CGRectGetMinY(scroll.frame),@"The end of a long lesson cannot be reached");
  [scroll setContentOffset:CGPointZero animated:NO];
}
static NSString* CaptureLesson(RFGestureHelpView* view,NSString* runID,NSString* name){
  [view layoutIfNeeded];
  UIGraphicsImageRendererFormat* format=[UIGraphicsImageRendererFormat defaultFormat];format.scale=2;format.opaque=YES;
  UIGraphicsImageRenderer* renderer=[[UIGraphicsImageRenderer alloc] initWithBounds:view.bounds format:format];
  UIImage* image=[renderer imageWithActions:^(UIGraphicsImageRendererContext* context){[view.layer renderInContext:context.CGContext];}];
  NSString* filename=[NSString stringWithFormat:@"%@-%@.png",runID,name];
  NSURL* documents=[NSFileManager.defaultManager URLsForDirectory:NSDocumentDirectory inDomains:NSUserDomainMask].firstObject;
  Require([UIImagePNGRepresentation(image) writeToURL:[documents URLByAppendingPathComponent:filename] atomically:YES],@"Could not save native lesson screenshot");
  return filename;
}
static NSDictionary* RunChecks(UIView* host,NSString* runID){
  NSUserDefaults* defaults=NSUserDefaults.standardUserDefaults;
  NSString* key=@"ReFrozen.TouchControls.v1";id saved=[defaults objectForKey:key];
  UIImage* atlas=[UIImage imageNamed:@"gesture-guide-atlas.png"];
  Require(atlas!=nil,@"Fixture bundle must include the generated tutorial atlas");
  NSArray<NSValue*>* sizes=@[[NSValue valueWithCGSize:CGSizeMake(667,375)],
    [NSValue valueWithCGSize:CGSizeMake(667,215)],[NSValue valueWithCGSize:CGSizeMake(568,180)],
    [NSValue valueWithCGSize:CGSizeMake(1024,768)],[NSValue valueWithCGSize:CGSizeMake(1194,834)],
    [NSValue valueWithCGSize:CGSizeMake(320,480)]];
  NSUInteger pagesChecked=0;NSMutableArray<NSString*>* screenshots=[NSMutableArray array];
  @try {
    [defaults setObject:@{@"skillAutoGesture":@"swipe"} forKey:key];
    RFGestureHelpView* view=[[RFGestureHelpView alloc] initWithEnglish:YES];view.backgroundColor=[UIColor colorWithRed:.025 green:.055 blue:.09 alpha:1];[host addSubview:view];
    NSMutableArray<NSString*>* englishTitles=[NSMutableArray array];
    for(NSNumber* english in @[@YES,@NO])for(NSNumber* hold in @[@NO,@YES]){
      [defaults setObject:@{@"skillAutoGesture":hold.boolValue?@"hold":@"swipe"} forKey:key];
      [view refreshWithEnglish:english.boolValue];[view showLesson:0];
      [Button(view,@"previous") sendActionsForControlEvents:UIControlEventTouchUpInside];VerifyNavigation(view,0);
      for(NSInteger page=0;page<12;page++){
        VerifyNavigation(view,page);
        if(english.boolValue&&!hold.boolValue)[englishTitles addObject:Text(view,@"title").text];
        if(!english.boolValue)Require(![Text(view,@"title").text isEqualToString:englishTitles[page]],@"Switching language did not update the lesson title");
        for(NSValue* size in sizes){
          view.frame=(CGRect){CGPointZero,size.CGSizeValue};VerifyLayout(view,atlas);++pagesChecked;
          if(!hold.boolValue&&english.boolValue&&page==0&&CGSizeEqualToSize(size.CGSizeValue,CGSizeMake(1024,768)))
            [screenshots addObject:CaptureLesson(view,runID,@"en-page01-ipad")];
          if(!hold.boolValue&&!english.boolValue&&page==5&&CGSizeEqualToSize(size.CGSizeValue,CGSizeMake(667,375)))
            [screenshots addObject:CaptureLesson(view,runID,@"zh-page06-phone")];
        }
        if(page<11)[Button(view,@"next") sendActionsForControlEvents:UIControlEventTouchUpInside];
      }
      [Button(view,@"next") sendActionsForControlEvents:UIControlEventTouchUpInside];VerifyNavigation(view,11);
      // Dispatch the actual menu actions, rather than calling showLesson here.
      for(NSNumber* destination in @[@4,@0,@11,@5]){
        UIButton* topics=Button(view,@"topics");UIAction* action=(UIAction*)topics.menu.children[destination.unsignedIntegerValue];
        [topics sendAction:action];VerifyNavigation(view,destination.integerValue);
      }
      [Button(view,@"previous") sendActionsForControlEvents:UIControlEventTouchUpInside];VerifyNavigation(view,4);
    }
    [view showLesson:5];[view refreshWithEnglish:YES];
    [defaults setObject:@{@"skillAutoGesture":@"swipe"} forKey:key];[view refreshWithEnglish:YES];
    NSString* priorAuto=Text(view,@"skill-gestures.autocast").text;
    NSString* priorInspect=Text(view,@"skill-gestures.inspect").text;
    [defaults setObject:@{@"skillAutoGesture":@"hold"} forKey:key];
    [NSNotificationCenter.defaultCenter postNotificationName:NSUserDefaultsDidChangeNotification object:defaults];
    Require(view.currentPage==5,@"Preference refresh lost reading progress");
    Require(![priorAuto isEqualToString:Text(view,@"skill-gestures.autocast").text]&&![priorInspect isEqualToString:Text(view,@"skill-gestures.inspect").text],@"Saved mapping did not refresh both displayed gesture instructions");
    [view showLesson:8];[view removeFromSuperview];[host addSubview:view];[view refreshWithEnglish:NO];
    VerifyNavigation(view,8);
    [view showLesson:-100];VerifyNavigation(view,0);[view showLesson:100];VerifyNavigation(view,11);
    [view removeFromSuperview];
  } @finally {
    if(saved)[defaults setObject:saved forKey:key];else [defaults removeObjectForKey:key];
  }
  return @{@"passed":@YES,@"screenshots":screenshots,@"assertions":@(checks),@"page_layouts":@(pagesChecked),@"languages":@2,@"mappings":@2,@"topics":@12,@"sizes":@[@"667x375",@"667x215",@"568x180",@"1024x768",@"1194x834",@"320x480"]};
}
@interface GestureHelpTestDelegate : UIResponder <UIApplicationDelegate>
@property(nonatomic,strong) UIWindow* window;
@end
@implementation GestureHelpTestDelegate
- (BOOL)application:(UIApplication*)application didFinishLaunchingWithOptions:(NSDictionary*)options {
  (void)application;(void)options;
  self.window=[[UIWindow alloc] initWithFrame:UIScreen.mainScreen.bounds];
  self.window.rootViewController=[UIViewController new];[self.window makeKeyAndVisible];
  dispatch_async(dispatch_get_main_queue(),^{
    NSString* runID=NSProcessInfo.processInfo.arguments.lastObject?:@"manual";
    NSDictionary* result=nil;
    @try {result=RunChecks(self.window.rootViewController.view,runID);}
    @catch(NSException* exception){result=@{@"passed":@NO,@"assertions":@(checks),@"failure":exception.reason?:exception.name};}
    NSURL* documents=[NSFileManager.defaultManager URLsForDirectory:NSDocumentDirectory inDomains:NSUserDomainMask].firstObject;
    NSMutableDictionary* tagged=[result mutableCopy];tagged[@"run_id"]=runID;
    NSData* data=[NSJSONSerialization dataWithJSONObject:tagged options:NSJSONWritingPrettyPrinted error:nil];
    [data writeToURL:[documents URLByAppendingPathComponent:[NSString stringWithFormat:@"gesture-help-ui-result-%@.json",runID]] atomically:YES];
    NSLog(@"Gesture help UI fixture: %@",result);
  });
  return YES;
}
@end
int main(int argc,char** argv){@autoreleasepool{return UIApplicationMain(argc,argv,nil,NSStringFromClass(GestureHelpTestDelegate.class));}}
