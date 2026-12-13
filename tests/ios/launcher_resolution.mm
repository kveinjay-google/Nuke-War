#import <UIKit/UIKit.h>
#include "GameImportUI.mm"

static void require(BOOL ok, NSString* message) {
  if(!ok){
    NSURL* documents=[NSFileManager.defaultManager URLsForDirectory:NSDocumentDirectory inDomains:NSUserDomainMask].firstObject;
    [[@"FAIL " stringByAppendingString:message] writeToURL:[documents URLByAppendingPathComponent:@"result.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];
    fprintf(stderr,"FAIL %s\n",message.UTF8String);exit(1);
  }
}
static UIView* find(UIView* root,NSString* identifier) {
  if([root.accessibilityIdentifier isEqual:identifier])return root;
  for(UIView* child in root.subviews)if(UIView* match=find(child,identifier))return match;
  return nil;
}
@interface ResolutionTestDelegate : UIResponder <UIApplicationDelegate>
@property(nonatomic,strong) UIWindow* window;
@end
@implementation ResolutionTestDelegate
- (BOOL)application:(UIApplication*)application didFinishLaunchingWithOptions:(NSDictionary*)options {
  (void)application;(void)options;
  using namespace refrozen::ios;
  auto defaults=NSUserDefaults.standardUserDefaults;
  graphics::cancel(defaults);
  NSURL* documents=[NSFileManager.defaultManager URLsForDirectory:NSDocumentDirectory inDomains:NSUserDomainMask].firstObject;
  RFGameImportController* ui=[[RFGameImportController alloc]initWithDocuments:documents support:documents hashes:{} reason:@"test" verified:NO];
  self.window=[[UIWindow alloc]initWithFrame:UIScreen.mainScreen.bounds];self.window.rootViewController=ui;[self.window makeKeyAndVisible];
  [ui showPage:5];
  dispatch_after(dispatch_time(DISPATCH_TIME_NOW,NSEC_PER_SEC),dispatch_get_main_queue(),^{
    [ui.view layoutIfNeeded];
    for(int percent:{0,100,90,80,70,60,50}){
      UIButton* choice=(UIButton*)find(ui.view,[NSString stringWithFormat:@"launcher.resolution.%d",percent]);
      require(choice!=nil,@"resolution choices must be directly displayed");
      require(!choice.menu&&!choice.showsMenuAsPrimaryAction,@"choices must not open a menu");
      require(choice.bounds.size.height>=44,@"touch targets at least 44 points tall");
      require(!choice.hidden&&choice.alpha==1,@"choices must stay visible");
      CGRect frame=[choice convertRect:choice.bounds toView:ui.view];
      require(frame.origin.x>=0&&CGRectGetMaxX(frame)<=ui.view.bounds.size.width+1,@"choice must fit landscape width");
    }
    UIButton* apply=(UIButton*)find(ui.view,@"launcher.resolution.apply");
    UIButton* choice=(UIButton*)find(ui.view,@"launcher.resolution.80");
    require(apply&&!apply.enabled,@"apply initially disabled with no changes");
    [choice sendActionsForControlEvents:UIControlEventTouchUpInside];
    require(choice.selected&&apply.enabled,@"tap selects choice and enables Apply");
    require(graphics::pending(defaults)==0,@"selection must not save before Apply");
    [apply sendActionsForControlEvents:UIControlEventTouchUpInside];
    require(graphics::pending(defaults)==80&&!apply.enabled,@"Apply persists selected percent");
    [ui showPage:0];[ui showPage:5];
    choice=(UIButton*)find(ui.view,@"launcher.resolution.80");
    require(choice.selected,@"reopening settings restores applied choice");
    UIButton* saved=(UIButton*)find(ui.view,@"launcher.resolution.0");
    [saved sendActionsForControlEvents:UIControlEventTouchUpInside];
    require(graphics::pending(defaults)==80,@"choosing saved resolution is staged too");
    apply=(UIButton*)find(ui.view,@"launcher.resolution.apply");
    [apply sendActionsForControlEvents:UIControlEventTouchUpInside];
    require(graphics::pending(defaults)==0,@"Apply saved resolution cancels override");
    // Restore an 80% request; a new controller must recover it from preferences.
    [(UIButton*)find(ui.view,@"launcher.resolution.80") sendActionsForControlEvents:UIControlEventTouchUpInside];
    [apply sendActionsForControlEvents:UIControlEventTouchUpInside];
    RFGameImportController* restored=[[RFGameImportController alloc]initWithDocuments:documents support:documents hashes:{} reason:@"test" verified:NO];
    [restored loadViewIfNeeded];[restored showPage:5];
    require(((UIButton*)find(restored.view,@"launcher.resolution.80")).selected,@"new controller restores persisted selection");
    UIGraphicsImageRenderer* renderer=[[UIGraphicsImageRenderer alloc]initWithBounds:ui.view.bounds];
    UIImage* image=[renderer imageWithActions:^(UIGraphicsImageRendererContext* context){[ui.view drawViewHierarchyInRect:ui.view.bounds afterScreenUpdates:YES];}];
    [UIImagePNGRepresentation(image) writeToURL:[documents URLByAppendingPathComponent:@"resolution.png"] atomically:YES];
    [@"PASS visible choices, staging, Apply, restore, layout" writeToURL:[documents URLByAppendingPathComponent:@"result.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];
    graphics::cancel(defaults);
  });
  return YES;
}
@end
int main(int argc,char** argv){@autoreleasepool{return UIApplicationMain(argc,argv,nil,NSStringFromClass(ResolutionTestDelegate.class));}}
