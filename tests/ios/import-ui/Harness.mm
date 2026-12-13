#import <UIKit/UIKit.h>
#import <CommonCrypto/CommonDigest.h>
#include "GameImportUI.mm"
static void CapturePage(RFGameImportController* ui,NSURL* documents,NSString* name){
 [ui.view layoutIfNeeded];UIGraphicsImageRenderer* renderer=[[UIGraphicsImageRenderer alloc] initWithBounds:ui.view.bounds];
 UIImage* image=[renderer imageWithActions:^(UIGraphicsImageRendererContext* context){(void)context;[ui.view drawViewHierarchyInRect:ui.view.bounds afterScreenUpdates:YES];}];
 [UIImagePNGRepresentation(image) writeToURL:[documents URLByAppendingPathComponent:name] atomically:YES];
}
static BOOL WithinPage(UIView* view,UIView* root){
 CGRect f=[view convertRect:view.bounds toView:root];return f.size.width>0&&f.size.height>=44&&f.origin.x>=0&&f.origin.y>=0&&(f.origin.x+f.size.width)<=root.bounds.size.width+.1&&(f.origin.y+f.size.height)<=root.bounds.size.height+.1;
}
static NSString* PageCopy(UIView* root){
 NSMutableString* text=[NSMutableString new];
 if([root isKindOfClass:UILabel.class])[text appendString:((UILabel*)root).text?:@""];
 for(UIView* child in root.subviews)[text appendString:PageCopy(child)];
 return text;
}
static BOOL CheckPages(RFGameImportController* ui,NSURL* documents){
 NSArray* names=@[@"home",@"resources",@"help",@"about",@"licenses"];
 if(!ui.view.window.keyWindow||ui.currentPage!=0||ui.choose.window||![ui.homePrimary.configuration.title isEqualToString:L(@"导入资源",@"Import resources")]){[[NSString stringWithFormat:@"line=%d page=%ld",__LINE__,(long)ui.currentPage] writeToURL:[documents URLByAppendingPathComponent:@"page-contract-failure.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];return NO;}
 [ui.homePrimary sendActionsForControlEvents:UIControlEventTouchUpInside];
 if(ui.currentPage!=1||!ui.choose.window||ui.accepted){[[NSString stringWithFormat:@"line=%d page=%ld",__LINE__,(long)ui.currentPage] writeToURL:[documents URLByAppendingPathComponent:@"page-contract-failure.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];return NO;}
 NSString* homeCopy=PageCopy(ui.homePage);
 if(![homeCopy containsString:@"Nuke War"]||[homeCopy containsString:@"冰封王座"]||[homeCopy containsString:@"THE FROZEN THRONE"])return NO;
 [ui showPage:1];UIButton* help=nil;
 for(UIView* child in ((UIStackView*)((UIScrollView*)ui.resourcesPage.subviews.firstObject).subviews.firstObject).arrangedSubviews){
   for(UIView* candidate in child.subviews)if([candidate.accessibilityIdentifier isEqualToString:@"launcher.resources.help"])help=(UIButton*)candidate;
 }
 if(!help)return NO;[help sendActionsForControlEvents:UIControlEventTouchUpInside];
 if(ui.currentPage!=2||ui.importHelp.hidden||!ui.gestureHelp.hidden||ui.helpTabs.selectedSegmentIndex!=1)return NO;
 [ui showPage:5];if(![ui.view viewWithTag:940]||!ui.diagnostics.window)return NO;
 for(NSInteger page=0;page<5;page++){
  UIButton* nav=(UIButton*)[ui.view viewWithTag:920+page];if(!nav){[[NSString stringWithFormat:@"line=%d page=%ld",__LINE__,(long)ui.currentPage] writeToURL:[documents URLByAppendingPathComponent:@"page-contract-failure.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];return NO;}
  [nav sendActionsForControlEvents:UIControlEventTouchUpInside];[ui.view layoutIfNeeded];
  if(ui.currentPage!=page||!nav.selected){[[NSString stringWithFormat:@"line=%d page=%ld",__LINE__,(long)ui.currentPage] writeToURL:[documents URLByAppendingPathComponent:@"page-contract-failure.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];return NO;}
  for(UIButton* b in ui.navigation)if(!WithinPage(b,ui.view)){[[NSString stringWithFormat:@"line=%d page=%ld",__LINE__,(long)ui.currentPage] writeToURL:[documents URLByAppendingPathComponent:@"page-contract-failure.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];return NO;}
  if(page==0&&(!WithinPage(ui.homePrimary,ui.view)||ui.choose.window)){[[NSString stringWithFormat:@"line=%d page=%ld",__LINE__,(long)ui.currentPage] writeToURL:[documents URLByAppendingPathComponent:@"page-contract-failure.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];return NO;}
  if(page==1&&(!ui.choose.window||[ui.view viewWithTag:940])){[[NSString stringWithFormat:@"line=%d page=%ld",__LINE__,(long)ui.currentPage] writeToURL:[documents URLByAppendingPathComponent:@"page-contract-failure.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];return NO;}
  if(page==2){
   UISegmentedControl* tabs=nil;
   for(UIView* child in ui.pageHost.subviews.firstObject.subviews)
    if([child.accessibilityIdentifier isEqualToString:@"launcher.help.tabs"]&&[child isKindOfClass:UISegmentedControl.class])tabs=(UISegmentedControl*)child;
   if(!tabs||tabs.numberOfSegments!=2||!ui.gestureHelp||!ui.importHelp){[@"help-tabs-missing" writeToURL:[documents URLByAppendingPathComponent:@"page-contract-failure.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];return NO;}
   [ui.gestureHelp showLesson:6];
   tabs.selectedSegmentIndex=1;[tabs sendActionsForControlEvents:UIControlEventValueChanged];[ui.view layoutIfNeeded];
   if(!ui.gestureHelp.hidden||ui.importHelp.hidden){[@"help-import-tab" writeToURL:[documents URLByAppendingPathComponent:@"page-contract-failure.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];return NO;}
   UIScrollView* scroll=(UIScrollView*)ui.importHelp.subviews.firstObject;
   UIStackView* stack=(UIStackView*)scroll.subviews.firstObject;
   // The complete original import guide remains independently scrollable.
   if(![scroll isKindOfClass:UIScrollView.class]||![stack isKindOfClass:UIStackView.class]||stack.arrangedSubviews.count!=12||scroll.contentSize.height+1<stack.frame.origin.y+stack.frame.size.height+32||scroll.contentSize.width>scroll.bounds.size.width+1){[[NSString stringWithFormat:@"line=%d page=%ld",__LINE__,(long)ui.currentPage] writeToURL:[documents URLByAppendingPathComponent:@"page-contract-failure.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];return NO;}
   tabs.selectedSegmentIndex=0;[tabs sendActionsForControlEvents:UIControlEventValueChanged];[ui.view layoutIfNeeded];
   if(ui.gestureHelp.hidden||!ui.importHelp.hidden||ui.gestureHelp.currentPage!=6){[@"help-topic-return" writeToURL:[documents URLByAppendingPathComponent:@"page-contract-failure.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];return NO;}
   RFGestureHelpView* retained=ui.gestureHelp;
   [ui showPage:0];[ui showPage:2];[ui.view layoutIfNeeded];
   if(ui.gestureHelp!=retained||ui.gestureHelp.currentPage!=6){[@"help-launcher-return" writeToURL:[documents URLByAppendingPathComponent:@"page-contract-failure.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];return NO;}
   [ui.gestureHelp showLesson:0];
  }
  if(page==3){NSString* copy=PageCopy(ui.pageHost);
   if(![copy containsString:@"Nuke War"]||![copy containsString:@"Nuke Hour"]||![copy containsString:@"https://nukehour.com"]||[copy containsString:@"AI"]||[copy containsString:@"reFrozen"]||[copy containsString:@"x86recomp"]||[copy containsString:@"retronative"]){[@"about-brand-contract" writeToURL:[documents URLByAppendingPathComponent:@"page-contract-failure.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];return NO;}
   UIButton* website=(UIButton*)[ui.view viewWithTag:930];if(!website||![website.allTargets containsObject:ui]||![website actionsForTarget:ui forControlEvent:UIControlEventTouchUpInside].count){[[NSString stringWithFormat:@"line=%d page=%ld",__LINE__,(long)ui.currentPage] writeToURL:[documents URLByAppendingPathComponent:@"page-contract-failure.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];return NO;}}
  if(page==4){
   CapturePage(ui,documents,@"launcher-page-licenses.png");
   NSArray* catalog=[ui legalCatalog];if(catalog.count<12){[[NSString stringWithFormat:@"line=%d page=%ld",__LINE__,(long)ui.currentPage] writeToURL:[documents URLByAppendingPathComponent:@"page-contract-failure.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];return NO;}
   for(NSDictionary* entry in catalog){
    // Drive each actual license button, rather than calling the reader directly.
    UIView* root=ui.pageHost.subviews.firstObject;UIScrollView* scroll=(UIScrollView*)root.subviews.firstObject;UIStackView* stack=(UIStackView*)scroll.subviews.firstObject;UIButton* link=nil;
    for(UIView* v in stack.arrangedSubviews)if([v.accessibilityIdentifier isEqualToString:[@"launcher.license." stringByAppendingString:entry[@"id"]]])link=(UIButton*)v;
    if(link){[scroll scrollRectToVisible:[link convertRect:link.bounds toView:scroll] animated:NO];[ui.view layoutIfNeeded];}
    CGFloat savedOffset=scroll.contentOffset.y;
    if(!link||!WithinPage(link,ui.pageHost)){[[NSString stringWithFormat:@"line=%d page=%ld",__LINE__,(long)ui.currentPage] writeToURL:[documents URLByAppendingPathComponent:@"page-contract-failure.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];return NO;}[link sendActionsForControlEvents:UIControlEventTouchUpInside];[ui.view layoutIfNeeded];
    UITextView* text=nil;for(UIView* v in ui.pageHost.subviews.firstObject.subviews)if([v isKindOfClass:UITextView.class])text=(UITextView*)v;
    if(!text||text.text.length<300||[text.text containsString:@"Original text missing"]||[text.text containsString:@"原文缺失"]){[[NSString stringWithFormat:@"line=%d page=%ld",__LINE__,(long)ui.currentPage] writeToURL:[documents URLByAppendingPathComponent:@"page-contract-failure.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];return NO;}
    for(NSString* file in entry[@"files"]){NSURL* url=[NSBundle.mainBundle URLForResource:file withExtension:nil subdirectory:@"LauncherLegal"];NSString* expected=[NSString stringWithContentsOfURL:url encoding:NSUTF8StringEncoding error:nil];if(!expected.length||![text.text containsString:expected]){[[NSString stringWithFormat:@"line=%d page=%ld",__LINE__,(long)ui.currentPage] writeToURL:[documents URLByAppendingPathComponent:@"page-contract-failure.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];return NO;}}
    if([entry[@"id"] isEqualToString:@"refrozen"])CapturePage(ui,documents,@"launcher-license-reader.png");
    UIButton* back=(UIButton*)[ui.view viewWithTag:931];if(!WithinPage(back,ui.view)){[[NSString stringWithFormat:@"line=%d page=%ld",__LINE__,(long)ui.currentPage] writeToURL:[documents URLByAppendingPathComponent:@"page-contract-failure.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];return NO;}[back sendActionsForControlEvents:UIControlEventTouchUpInside];[ui.view layoutIfNeeded];
    UIScrollView* restored=(UIScrollView*)ui.pageHost.subviews.firstObject.subviews.firstObject;
    if(fabs(restored.contentOffset.y-savedOffset)>1){[[NSString stringWithFormat:@"license-back-offset expected=%g actual=%g",savedOffset,restored.contentOffset.y] writeToURL:[documents URLByAppendingPathComponent:@"page-contract-failure.txt"] atomically:YES encoding:NSUTF8StringEncoding error:nil];return NO;}
   }
  }
  if(page!=4)CapturePage(ui,documents,[@"launcher-page-" stringByAppendingFormat:@"%@.png",names[page]]);
 }
 [((UIButton*)[ui.view viewWithTag:920]) sendActionsForControlEvents:UIControlEventTouchUpInside];
 return YES;
}
@interface ImportTestDelegate : UIResponder <UIApplicationDelegate>
@end
@implementation ImportTestDelegate
- (BOOL)application:(UIApplication*)application didFinishLaunchingWithOptions:(NSDictionary*)options {
 (void)application;(void)options;
 dispatch_async(dispatch_get_main_queue(),^{
  NSString* runID=NSProcessInfo.processInfo.arguments.count>1?NSProcessInfo.processInfo.arguments.lastObject:@"manual";
  NSString* resultName=[NSString stringWithFormat:@"ui-test-result-%@.json",runID];
  NSURL* documents=[NSFileManager.defaultManager URLsForDirectory:NSDocumentDirectory inDomains:NSUserDomainMask].firstObject;
  NSURL* support=[documents URLByAppendingPathComponent:[@"TestSupport-" stringByAppendingString:runID]];
  NSURL* source=[documents URLByAppendingPathComponent:NSUUID.UUID.UUIDString];
  [NSFileManager.defaultManager createDirectoryAtURL:source withIntermediateDirectories:YES attributes:nil error:nil];
  std::map<std::string,std::string> hashes;
  for(const char* raw:refrozen::ios::kRequiredGameInputs){
   NSString* name=@(raw);NSURL* file=[source URLByAppendingPathComponent:name];
   [NSFileManager.defaultManager createDirectoryAtURL:file.URLByDeletingLastPathComponent withIntermediateDirectories:YES attributes:nil error:nil];
   NSData* bytes=[[@"synthetic input " stringByAppendingString:name] dataUsingEncoding:NSUTF8StringEncoding];[bytes writeToURL:file atomically:YES];
   unsigned char digest[32];CC_SHA256(bytes.bytes,(CC_LONG)bytes.length,digest);std::string h;const char* hex="0123456789abcdef";for(auto b:digest){h+=hex[b>>4];h+=hex[b&15];}hashes[raw]=h;
  }
  NSURL* map=[source URLByAppendingPathComponent:@"Maps/Test.w3x"];
  [NSFileManager.defaultManager createDirectoryAtURL:map.URLByDeletingLastPathComponent withIntermediateDirectories:YES attributes:nil error:nil];
  [@"synthetic map" writeToURL:map atomically:YES encoding:NSUTF8StringEncoding error:nil];
  NSURL* save=[documents URLByAppendingPathComponent:@"Game/test-save.w3z"];
  [NSFileManager.defaultManager createDirectoryAtURL:save.URLByDeletingLastPathComponent withIntermediateDirectories:YES attributes:nil error:nil];
  [@"previous save" writeToURL:save atomically:YES encoding:NSUTF8StringEncoding error:nil];
  __block NSUInteger ticks=0;
  __block NSUInteger recoveryStep=0;
  __block NSArray<NSURL*>* recoveryFolders=nil;
  __block BOOL retryStarted=NO;
  __block BOOL mapStarted=NO,mapImported=NO,campaignStarted=NO,campaignImported=NO;
  __block CFAbsoluteTime busySince=0;
  [NSTimer scheduledTimerWithTimeInterval:.5 repeats:YES block:^(NSTimer* timer){
   UIWindow* window=nil;for(UIWindow* w in UIApplication.sharedApplication.windows)if([w.rootViewController isKindOfClass:RFGameImportController.class])window=w;
   RFGameImportController* ui=(RFGameImportController*)window.rootViewController;if(!ui)return;
   ++ticks;
   if(ticks==1){
    UIButton* home=(UIButton*)[ui.view viewWithTag:910];
    UIButton* resources=(UIButton*)[ui.view viewWithTag:921];
    if(!home||!resources||!CheckPages(ui,documents)){
     [timer invalidate];NSDictionary* failure=@{@"run_id":runID,@"failure":@"launcher-home-navigation",@"detail":[NSString stringWithContentsOfURL:[documents URLByAppendingPathComponent:@"page-contract-failure.txt"] encoding:NSUTF8StringEncoding error:nil]?:@"initial controls",@"resumed":@NO};
     [[NSJSONSerialization dataWithJSONObject:failure options:0 error:nil] writeToURL:[documents URLByAppendingPathComponent:resultName] atomically:YES];ui.accepted=YES;return;
    }
    [home sendActionsForControlEvents:UIControlEventTouchUpInside];
    if(!ui.choose.window){[timer invalidate];ui.accepted=YES;return;}
    [((UIButton*)[ui.view viewWithTag:920]) sendActionsForControlEvents:UIControlEventTouchUpInside];
    [ui.view layoutIfNeeded];UIGraphicsImageRenderer* renderer=[[UIGraphicsImageRenderer alloc] initWithBounds:ui.view.bounds];UIImage* image=[renderer imageWithActions:^(UIGraphicsImageRendererContext* context){(void)context;[ui.view drawViewHierarchyInRect:ui.view.bounds afterScreenUpdates:YES];}];[UIImagePNGRepresentation(image) writeToURL:[documents URLByAppendingPathComponent:@"launcher-initial.png"] atomically:YES];}
   if(ticks==2){
    [ui importFolder:[NSBundle.mainBundle URLForResource:@"fixture" withExtension:@"zip"]];
    // Import is asynchronous: Home must route to progress, never start while busy.
    [((UIButton*)[ui.view viewWithTag:920]) sendActionsForControlEvents:UIControlEventTouchUpInside];
    if(![ui.homePrimary.configuration.title isEqualToString:L(@"查看导入进度",@"View import progress")]){[timer invalidate];ui.accepted=YES;return;}
    [ui.homePrimary sendActionsForControlEvents:UIControlEventTouchUpInside];
    if(ui.currentPage!=1||ui.accepted){[timer invalidate];ui.accepted=YES;return;}
   }
   if(!ui.busy)busySince=0;
   else if(!busySince)busySince=CFAbsoluteTimeGetCurrent();
   if(ui.busy&&CFAbsoluteTimeGetCurrent()-busySince>=5){
    [timer invalidate];NSDictionary* failure=@{@"run_id":runID,@"failure":@"main-runloop-completion",@"resumed":@NO};
    [[NSJSONSerialization dataWithJSONObject:failure options:0 error:nil] writeToURL:[documents URLByAppendingPathComponent:resultName] atomically:YES];
    ui.accepted=YES;return;
   }
   if(retryStarted&&!ui.busy&&!ui.start.enabled){
    [timer invalidate];NSDictionary* failure=@{@"run_id":runID,@"failure":@"failed-retry-preserves-start",@"resumed":@NO};
    [[NSJSONSerialization dataWithJSONObject:failure options:0 error:nil] writeToURL:[documents URLByAppendingPathComponent:resultName] atomically:YES];ui.accepted=YES;return;
   }
   if(ticks<4||ui.busy||!ui.start.enabled)return;
   if(recoveryStep==0){
    [((UIButton*)[ui.view viewWithTag:920]) sendActionsForControlEvents:UIControlEventTouchUpInside];
    if(![ui.homePrimary.configuration.title isEqualToString:L(@"开始游戏",@"Start game")]){[timer invalidate];ui.accepted=YES;return;}
    CapturePage(ui,documents,@"launcher-home-ready.png");
    [((UIButton*)[ui.view viewWithTag:921]) sendActionsForControlEvents:UIControlEventTouchUpInside];
    [ui.view layoutIfNeeded];UIGraphicsImageRenderer* renderer=[[UIGraphicsImageRenderer alloc] initWithBounds:ui.view.bounds];UIImage* image=[renderer imageWithActions:^(UIGraphicsImageRendererContext* context){(void)context;[ui.view drawViewHierarchyInRect:ui.view.bounds afterScreenUpdates:YES];}];[UIImagePNGRepresentation(image) writeToURL:[documents URLByAppendingPathComponent:@"launcher-ready.png"] atomically:YES];
    // Exercise opening data settings with already verified data, without
    // launching a guest or relying on button state from a prior import.
    RFGameImportController* reopened=[[RFGameImportController alloc] initWithDocuments:documents support:support hashes:hashes reason:@"Verified fixture" verified:YES];
    [reopened loadViewIfNeeded];
    if(!reopened.start.enabled||reopened.currentPage!=0||![reopened.homePrimary.configuration.title isEqualToString:L(@"开始游戏",@"Start game")]){
     [timer invalidate];NSDictionary* failure=@{@"run_id":runID,@"failure":@"initial-verified-entry",@"resumed":@NO};
     [[NSJSONSerialization dataWithJSONObject:failure options:0 error:nil] writeToURL:[documents URLByAppendingPathComponent:resultName] atomically:YES];ui.accepted=YES;return;
    }
    for(int i=0;i<24;i++)[NSFileManager.defaultManager createDirectoryAtURL:[ui.staging URLByAppendingPathComponent:[NSString stringWithFormat:@"import-test-%02d",i]] withIntermediateDirectories:NO attributes:nil error:nil];
    recoveryFolders=RFImportRecoveryFolders(ui.staging,nil);[ui recoverFolder];recoveryStep=1;return;
   }
   if(recoveryStep<4){
    UIView* panel=ui.recoveryPanel;UILabel* heading=(UILabel*)[panel viewWithTag:700];
    NSString* page=[NSString stringWithFormat:@"%lu / 3",(unsigned long)recoveryStep];
    BOOL next=[panel viewWithTag:701]!=nil;BOOL previous=[panel viewWithTag:702]!=nil;
    if(!panel||![heading.text containsString:page]||next!=(recoveryStep<3)||previous!=(recoveryStep>1)){
     [timer invalidate];NSDictionary* failure=@{@"run_id":runID,@"failure":@"recovery-ui-navigation",@"resumed":@NO,@"step":@(recoveryStep),@"title":heading.text?:@"none",@"folders":@(recoveryFolders.count)};
     [[NSJSONSerialization dataWithJSONObject:failure options:0 error:nil] writeToURL:[documents URLByAppendingPathComponent:resultName] atomically:YES];ui.accepted=YES;return;
    }
    if(recoveryStep==1){
     [ui.view layoutIfNeeded];UIView* card=heading.superview.superview;CGRect frame=[card convertRect:card.bounds toView:ui.view];UIButton* nextButton=(UIButton*)[panel viewWithTag:701];CGRect footer=[nextButton convertRect:nextButton.bounds toView:ui.view];
     NSDictionary* layout=@{@"panel_x":@(frame.origin.x),@"panel_y":@(frame.origin.y),@"panel_width":@(frame.size.width),@"panel_height":@(frame.size.height),@"screen_width":@(ui.view.bounds.size.width),@"screen_height":@(ui.view.bounds.size.height),@"footer_y":@(footer.origin.y),@"footer_height":@(footer.size.height)};
     [[NSJSONSerialization dataWithJSONObject:layout options:0 error:nil] writeToURL:[documents URLByAppendingPathComponent:[@"ui-test-recovery-" stringByAppendingString:runID]] atomically:YES];
     if(![NSFileManager.defaultManager fileExistsAtPath:[documents.path stringByAppendingPathComponent:[@"ui-test-recovery-continue-" stringByAppendingString:runID]]])return;
    }
    UIButton* action=(UIButton*)[panel viewWithTag:recoveryStep<3?701:703];
    [action sendActionsForControlEvents:UIControlEventTouchUpInside];
    recoveryStep++;return;
   }
   if(!mapStarted){
    if(!ui.mapsImport.enabled||![ui.mapsImport.allTargets containsObject:ui]||![ui.mapsImport actionsForTarget:ui forControlEvent:UIControlEventTouchUpInside].count){[timer invalidate];ui.accepted=YES;return;}
    mapStarted=YES;ui.choosingMaps=YES;
    [ui documentPicker:nil didPickDocumentsAtURLs:@[[NSBundle.mainBundle URLForResource:@"maps-fixture" withExtension:@"zip"]]];return;
   }
   if(!mapImported){
    NSURL* imported=[documents URLByAppendingPathComponent:@"Game/Maps/Download/Standalone.w3x"];
    NSData* normalized=[NSData dataWithContentsOfURL:imported];
    mapImported=normalized.length==544 &&
      std::memcmp(static_cast<const char*>(normalized.bytes)+512,"MPQ\x1a",4)==0;
    if(!mapImported||ui.choosingMaps||!ui.mapsImport.enabled){[timer invalidate];NSDictionary* failure=@{@"run_id":runID,@"failure":@"standalone-map-ui-import",@"resumed":@NO,@"detail":ui.progressText.text?:@""};[[NSJSONSerialization dataWithJSONObject:failure options:0 error:nil] writeToURL:[documents URLByAppendingPathComponent:resultName] atomically:YES];ui.accepted=YES;return;}
   }
   if(!retryStarted){
    NSURL* invalid=[documents URLByAppendingPathComponent:[@"Invalid-" stringByAppendingString:runID]];
    [NSFileManager.defaultManager createDirectoryAtURL:invalid withIntermediateDirectories:YES attributes:nil error:nil];
    retryStarted=YES;[ui importFolder:invalid];return;
   }
   NSURL* campaignFixture=[NSBundle.mainBundle URLForResource:@"campaign-real" withExtension:@"w3n"];
   if(campaignFixture&&!campaignStarted){
    campaignStarted=YES;ui.choosingCampaigns=YES;ui.choosingMaps=NO;
    [ui documentPicker:nil didPickDocumentsAtURLs:@[campaignFixture]];return;
   }
   if(campaignFixture&&!campaignImported){
    NSData* source=[NSData dataWithContentsOfURL:campaignFixture];
    NSData* imported=[NSData dataWithContentsOfURL:[documents URLByAppendingPathComponent:@"Game/Campaigns/campaign-real.w3n"]];
    campaignImported=[source isEqualToData:imported];
    if(!campaignImported||ui.choosingCampaigns||!ui.campaignsImport.enabled){
     [timer invalidate];NSDictionary* failure=@{@"run_id":runID,@"failure":@"real-campaign-ui-import",@"resumed":@NO,@"detail":ui.progressText.text?:@""};
     [[NSJSONSerialization dataWithJSONObject:failure options:0 error:nil] writeToURL:[documents URLByAppendingPathComponent:resultName] atomically:YES];ui.accepted=YES;return;
    }
   }
   [timer invalidate];[ui.view layoutIfNeeded];
   NSMutableArray* rects=[NSMutableArray array];UIStackView* stack=(UIStackView*)[ui.view viewWithTag:800];
   BOOL layout=stack!=nil;
   NSMutableArray<UIView*>* controls=[NSMutableArray array];for(UIView* child in stack.arrangedSubviews){if([child isKindOfClass:UIStackView.class])[controls addObjectsFromArray:((UIStackView*)child).arrangedSubviews];else [controls addObject:child];}
   for(UIView* v in controls){if(v.hidden)continue;CGRect f=[v convertRect:v.bounds toView:ui.view];[rects addObject:@{@"class":NSStringFromClass(v.class),@"x":@(f.origin.x),@"y":@(f.origin.y),@"width":@(f.size.width),@"height":@(f.size.height)}];if(f.size.width>ui.view.bounds.size.width||f.size.width<44||f.origin.x<0)layout=NO;}
   BOOL activeValid=bool(refrozen::ios::ValidateGameData([documents.path stringByAppendingPathComponent:@"Game"].fileSystemRepresentation,hashes));
   BOOL mapOK=[NSFileManager.defaultManager fileExistsAtPath:[documents.path stringByAppendingPathComponent:@"Game/Maps/Test.w3x"]];
   NSArray* retained=[NSFileManager.defaultManager contentsOfDirectoryAtURL:ui.staging includingPropertiesForKeys:nil options:0 error:nil];BOOL backup=NO;
   for(NSURL* f in retained)if([NSFileManager.defaultManager fileExistsAtPath:[f.path stringByAppendingPathComponent:@"test-save.w3z"]])backup=YES;
   NSDictionary* result=@{@"real_campaign_imported":@(campaignImported),@"standalone_map_imported":@(mapImported),@"pages_checked":@YES,@"offline_licenses_checked":@YES,@"synthetic_only":@YES,@"failed_retry_preserved_start":@(retryStarted&&ui.start.enabled),@"active_data_valid":@(activeValid),@"recovery_pages":@(recoveryStep==4),@"resumed":@NO,@"run_id":runID,@"start_enabled":@(ui.start.enabled),@"cancel_hidden":@(ui.cancel.hidden),@"map_copied":@(mapOK),@"old_save_retained":@(backup),@"layout_widths_valid":@(layout),@"screen_width":@(ui.view.bounds.size.width),@"screen_height":@(ui.view.bounds.size.height),@"rects":rects};
   [[NSJSONSerialization dataWithJSONObject:result options:NSJSONWritingPrettyPrinted error:nil] writeToURL:[documents URLByAppendingPathComponent:resultName] atomically:YES];
   [NSTimer scheduledTimerWithTimeInterval:.2 repeats:YES block:^(NSTimer* startTimer){
     NSURL* marker=[documents URLByAppendingPathComponent:[@"ui-test-continue-" stringByAppendingString:runID]];
     if([NSFileManager.defaultManager fileExistsAtPath:marker.path]){[startTimer invalidate];[ui showPage:0];[ui.homePrimary sendActionsForControlEvents:UIControlEventTouchUpInside];}
   }];
  }];
  BOOL resumed=RFPresentGameImport(documents,support,hashes,@"Synthetic test — no game execution");
  NSURL* resultURL=[documents URLByAppendingPathComponent:resultName];
  NSMutableDictionary* final=[[NSJSONSerialization JSONObjectWithData:[NSData dataWithContentsOfURL:resultURL] options:NSJSONReadingMutableContainers error:nil] mutableCopy];
  final[@"resumed"]=@(resumed);[[NSJSONSerialization dataWithJSONObject:final options:NSJSONWritingPrettyPrinted error:nil] writeToURL:resultURL atomically:YES];
 });
 return YES;
}
@end
int main(int argc,char**argv){@autoreleasepool{return UIApplicationMain(argc,argv,nil,NSStringFromClass(ImportTestDelegate.class));}}
