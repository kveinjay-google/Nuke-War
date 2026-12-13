#import <UIKit/UIKit.h>
#include "GameImportUI.mm"
#include "Diagnostics.h"
#include <unistd.h>

@interface DiagnosticTestDelegate : UIResponder <UIApplicationDelegate>
@property(nonatomic,strong) UIWindow* window;
@end
@implementation DiagnosticTestDelegate
- (BOOL)application:(UIApplication*)application didFinishLaunchingWithOptions:(NSDictionary*)options {
  (void)application;(void)options;
  NSArray* args=NSProcessInfo.processInfo.arguments;
  NSString* run=args.lastObject;BOOL crash=[args containsObject:@"crash"];
  NSURL* documents=[NSFileManager.defaultManager URLsForDirectory:NSDocumentDirectory inDomains:NSUserDomainMask].firstObject;
  NSURL* support=[documents URLByAppendingPathComponent:run isDirectory:YES];
  RFStartDiagnostics(support);
  if(crash){
    RFDiagnosticPhase("game-running");
    // Exercise a repeated entry in the same process without rotating its logs.
    RFStartDiagnostics(support);
    NSURL* reports=[support URLByAppendingPathComponent:@"refrozen/crashes" isDirectory:YES];
    [NSFileManager.defaultManager createDirectoryAtURL:reports withIntermediateDirectories:YES attributes:nil error:nil];
    [@"native-runtime-fault-stack" writeToURL:[reports URLByAppendingPathComponent:@"crash-123-456.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];
    [@"excluded-unrelated-report" writeToURL:[reports URLByAppendingPathComponent:@"private.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];
    fprintf(stderr,"previous-session-mouse-down\n");
    const char raw[]="existing-fault-handler-write-marker\n";
    write(STDERR_FILENO,raw,sizeof(raw)-1);
    fprintf(stdout,"stdout-before-abrupt-exit\n");
    [@"written" writeToURL:[documents URLByAppendingPathComponent:[run stringByAppendingString:@"-crash"]] atomically:YES encoding:NSUTF8StringEncoding error:nil];
    _exit(73);
  }
  RFDiagnosticPhase("launcher");
  // Sensitive/user data sits next to the logs but must never be collected.
  [@"private-registry-fixture" writeToURL:[support URLByAppendingPathComponent:@"registry.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];
  std::map<std::string,std::string> hashes;
  RFGameImportController* ui=[[RFGameImportController alloc]initWithDocuments:documents support:support hashes:hashes reason:@"Synthetic diagnostics test" verified:NO];
  self.window=[[UIWindow alloc]initWithFrame:UIScreen.mainScreen.bounds];self.window.rootViewController=ui;[self.window makeKeyAndVisible];
  [ui showPage:5];[ui.view layoutIfNeeded];
  UIScrollView* scroll=(UIScrollView*)ui.informationPages[@5].subviews.firstObject;
  [scroll scrollRectToVisible:[ui.diagnostics convertRect:ui.diagnostics.bounds toView:scroll] animated:NO];
  [ui.diagnostics sendActionsForControlEvents:UIControlEventTouchUpInside];
  __block unsigned ticks=0;
  [NSTimer scheduledTimerWithTimeInterval:.2 repeats:YES block:^(NSTimer* timer){
    BOOL sheet=[ui.presentedViewController isKindOfClass:UIActivityViewController.class];
    if(!sheet&&++ticks<100)return;
    [timer invalidate];
    UIActivityViewController* share=sheet?(UIActivityViewController*)ui.presentedViewController:nil;
    NSURL* cache=[NSFileManager.defaultManager URLsForDirectory:NSCachesDirectory inDomains:NSUserDomainMask].firstObject;
    NSURL* exported=[cache URLByAppendingPathComponent:@"Nuke-War-diagnostics.txt"];
    NSString* text=[NSString stringWithContentsOfURL:exported encoding:NSUTF8StringEncoding error:nil];
    BOOL previous=[text containsString:@"previous-session-mouse-down"]&&[text containsString:@"existing-fault-handler-write-marker"]&&[text containsString:@"stdout-before-abrupt-exit"];
    BOOL safe=![text containsString:@"private-registry-fixture"]&&![text containsString:@"excluded-unrelated-report"];
    BOOL reports=[text containsString:@"native-runtime-fault-stack"];
    BOOL phases=[text containsString:@"game-running"]&&[text containsString:@"launcher"];
    BOOL entries=[text containsString:@"diagnostics-entry: invocation=2"]&&
      [text containsString:@"previous-phase=game-running"]&&
      [text containsString:@"diagnostics-image: uuid="]&&
      [text containsString:@"diagnostics-frame: index=0"]&&
      [text containsString:@"\"entry_invocations\" : 2"];
    BOOL anchor=share.popoverPresentationController.sourceView==ui.diagnostics;
    NSString* title=ui.diagnostics.configuration.title;
    BOOL localized=[title isEqualToString:L(@"导出诊断日志",@"Export diagnostic logs")];
    NSDictionary* result=@{@"native_entries":@(entries),@"runtime_reports":@(reports),@"sheet":@(sheet),@"anchor":@(anchor),@"previous_session":@(previous),@"private_excluded":@(safe),@"phases":@(phases),@"localized":@(localized),@"export_bytes":@(text.length),@"run":run};
    [[NSJSONSerialization dataWithJSONObject:result options:NSJSONWritingPrettyPrinted error:nil]writeToURL:[documents URLByAppendingPathComponent:[run stringByAppendingString:@"-result.json"]] atomically:YES];
    UIGraphicsImageRenderer* renderer=[[UIGraphicsImageRenderer alloc]initWithBounds:ui.view.bounds];
    UIImage* image=[renderer imageWithActions:^(UIGraphicsImageRendererContext* context){(void)context;[self.window drawViewHierarchyInRect:ui.view.bounds afterScreenUpdates:YES];}];
    [UIImagePNGRepresentation(image)writeToURL:[documents URLByAppendingPathComponent:[run stringByAppendingString:@"-sheet.png"]] atomically:YES];
  }];
  return YES;
}
@end
int main(int argc,char** argv){@autoreleasepool{return UIApplicationMain(argc,argv,nil,NSStringFromClass(DiagnosticTestDelegate.class));}}
