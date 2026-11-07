#import <UIKit/UIKit.h>
#include "GameImportUI.mm"
static UIView* find(UIView* v,NSString* key){if([v.accessibilityIdentifier isEqualToString:key])return v;for(UIView* c in v.subviews)if(UIView* r=find(c,key))return r;return nil;}
@interface LanTestDelegate : UIResponder <UIApplicationDelegate>
@property(nonatomic,strong) UIWindow* window;
@end
@implementation LanTestDelegate
- (BOOL)application:(UIApplication*)application didFinishLaunchingWithOptions:(NSDictionary*)options {
 (void)application;(void)options;self.window=[[UIWindow alloc] initWithFrame:UIScreen.mainScreen.bounds];
 NSURL* docs=[NSFileManager.defaultManager URLsForDirectory:NSDocumentDirectory inDomains:NSUserDomainMask].firstObject;
 RFGameImportController* ui=[[RFGameImportController alloc] initWithDocuments:docs support:docs hashes:{} reason:@"UI only" verified:YES];self.window.rootViewController=ui;[self.window makeKeyAndVisible];
 NSString* suite=[@"nuke-lan-ui-" stringByAppendingString:NSUUID.UUID.UUIDString];NSUserDefaults* defaults=[[NSUserDefaults alloc] initWithSuiteName:suite];
 __block int step=0;__block BOOL layout=NO;__block RFLanSettingsController* panel=nil;
 [NSTimer scheduledTimerWithTimeInterval:.6 repeats:YES block:^(NSTimer* timer){
  NSString* failure=nil;
  if(step==0){[ui showPage:1];UIButton* entry=(UIButton*)find(ui.view,@"launcher.lan");if(!entry)failure=@"resources-entry";else{[entry sendActionsForControlEvents:UIControlEventTouchUpInside];panel=(RFLanSettingsController*)ui.presentedViewController;panel.defaults=defaults;}}
  else if(step==1){
   [panel.view layoutIfNeeded];if(![panel isKindOfClass:RFLanSettingsController.class]||!panel.view.window)failure=@"modal-not-presented";
   else {
    CGRect rect=[panel.view convertRect:panel.view.bounds toView:self.window];layout=fabs(CGRectGetMidX(rect)-CGRectGetMidX(self.window.bounds))<2&&rect.size.width>=MIN(600,self.window.bounds.size.width-48)&&rect.origin.x>=0&&CGRectGetMaxX(rect)<=self.window.bounds.size.width+1;
    UIScrollView* scroll=(UIScrollView*)panel.view.subviews.firstObject;
    if(!layout||scroll.contentSize.width>scroll.bounds.size.width+1||panel.peers.bounds.size.height<44)failure=@"modal-layout";
    UIGraphicsImageRenderer* renderer=[[UIGraphicsImageRenderer alloc] initWithBounds:self.window.bounds];UIImage* shot=[renderer imageWithActions:^(UIGraphicsImageRendererContext* c){(void)c;[self.window drawViewHierarchyInRect:self.window.bounds afterScreenUpdates:YES];}];[UIImagePNGRepresentation(shot) writeToURL:[docs URLByAppendingPathComponent:@"lan-panel.png"] atomically:YES];
    panel.peers.text=@"255.255.255.255";[(UIButton*)find(panel.view,@"launcher.lan.save") sendActionsForControlEvents:UIControlEventTouchUpInside];
    if(!panel.error.text.length||RFStoredLanPeers(defaults).length)failure=@"invalid-save";
   }
  }else if(step==2){if(ui.presentedViewController!=panel)failure=@"invalid-dismissed";else{panel.peers.text=@"192.168.1.20, 192.168.1.21";[(UIButton*)find(panel.view,@"launcher.lan.save") sendActionsForControlEvents:UIControlEventTouchUpInside];}}
  else if(step==3){if(ui.presentedViewController||![RFStoredLanPeers(defaults) isEqualToString:@"192.168.1.20,192.168.1.21"])failure=@"save-not-persisted";else{panel=[RFLanSettingsController new];panel.defaults=defaults;[ui presentViewController:panel animated:NO completion:nil];}}
  else if(step==4){if(![panel.peers.text isEqualToString:@"192.168.1.20,192.168.1.21"])failure=@"reopen-value";else{panel.peers.text=@"10.0.0.4";[(UIButton*)find(panel.view,@"launcher.lan.cancel") sendActionsForControlEvents:UIControlEventTouchUpInside];}}
  else if(step==5){if(ui.presentedViewController||![RFStoredLanPeers(defaults) isEqualToString:@"192.168.1.20,192.168.1.21"])failure=@"cancel-modified";}
  if(failure||step==5){[timer invalidate];NSDictionary* result=@{@"pass":@(!failure),@"failure":failure?:@"",@"layout":@(layout),@"screen_width":@(self.window.bounds.size.width),@"screen_height":@(self.window.bounds.size.height)};[[NSJSONSerialization dataWithJSONObject:result options:0 error:nil] writeToURL:[docs URLByAppendingPathComponent:@"lan-result.json"] atomically:YES];[defaults removePersistentDomainForName:suite];}
  step++;
 }];return YES;
}
@end
int main(int argc,char**argv){@autoreleasepool{return UIApplicationMain(argc,argv,nil,NSStringFromClass(LanTestDelegate.class));}}
