#import <UIKit/UIKit.h>
#import <UniformTypeIdentifiers/UniformTypeIdentifiers.h>
#include "GameImportUI.h"
#include "GameImportRecovery.h"
#include "GameDataTransaction.h"
#include <atomic>
#include <memory>
#include "GameZipImport.h"
#include "GameMapImport.h"
#include "LauncherUpload.h"
#include "LanSettingsPanel.h"
#include "Diagnostics.h"
#include "GestureHelpView.h"
#include "GraphicsPreferences.h"
#include <ifaddrs.h>
#include <arpa/inet.h>

namespace {
struct ImportWork {
  std::atomic<bool> cancel{false};
  std::atomic<uint64_t> copied{0};
};
NSString* L(NSString* zh,NSString* en){
  return [NSLocale.preferredLanguages.firstObject hasPrefix:@"zh"]?zh:en;
}
NSString* ImportFailure(const refrozen::ios::GameTransactionResult& r){
  using namespace refrozen::ios;
  if(r.error==GameTransactionError::Cancelled)return L(@"导入已取消。现有游戏数据保持不变，可重新选择文件夹。",@"Import cancelled. Existing game data is unchanged. Choose a folder to retry.");
  if(r.error==GameTransactionError::Capacity||r.preparation.error==GamePrepareError::Capacity)
    return L(@"可用空间不足，无法在保留旧数据的同时完成导入。请腾出空间后重试。",@"Not enough space to import while retaining previous data. Free space and retry.");
  if(r.error==GameTransactionError::Prepare&&r.preparation.validation.error==GameDataError::Hash)
    return L(@"游戏版本不匹配。请选择构建此 App 时使用的完整 TFT 1.26a 副本。",@"Version mismatch. Choose the complete TFT 1.26a copy used to build this App.");
  if(r.error==GameTransactionError::Prepare&&r.preparation.error==GamePrepareError::Source&&r.systemError==ENOENT)
    return L(@"游戏文件夹不完整。请选择包含 war3.exe、game.dll 和 MPQ 文件的完整 TFT 1.26a 安装根目录。",@"The game folder is incomplete. Choose the complete TFT 1.26a installation root containing war3.exe, game.dll and the MPQ files.");
  return [NSString stringWithFormat:L(@"导入失败（阶段 %d，系统错误 %d）。请检查源文件及存储空间后重试。原有数据未切换。",@"Import failed (stage %d, system error %d). Check source files and storage, then retry. Existing data was not switched."),static_cast<int>(r.error),r.systemError];
}
}

@interface RFGameImportController : UIViewController <UIDocumentPickerDelegate> {
  std::map<std::string,std::string> _hashes;
  std::shared_ptr<ImportWork> _work;
  std::unique_ptr<refrozen::ios::LauncherUpload> _upload;
}
@property(nonatomic,strong) NSURL* documents;
@property(nonatomic,strong) NSURL* staging;
@property(nonatomic,strong) UILabel* detail;
@property(nonatomic,strong) UILabel* progressText;
@property(nonatomic,strong) UIButton* choose;
@property(nonatomic,strong) UIButton* recover;
@property(nonatomic,strong) UIButton* zip;
@property(nonatomic,strong) UIButton* mapsImport;
@property(nonatomic,strong) UIButton* campaignsImport;
@property(nonatomic) BOOL choosingCampaigns;
@property(nonatomic,strong) UIButton* diagnostics;
@property(nonatomic,strong) NSURL* support;
@property(nonatomic) BOOL choosingMaps;
@property(nonatomic,strong) UIButton* network;
@property(nonatomic,strong) UIButton* inbox;
@property(nonatomic,strong) UIButton* cancel;
@property(nonatomic,strong) UIButton* start;
@property(nonatomic,strong) UIView* recoveryPanel;
@property(nonatomic,strong) UIView* pageHost;
@property(nonatomic,strong) UIView* homePage;
@property(nonatomic,strong) NSMutableDictionary<NSNumber*,UIView*>* informationPages;
@property(nonatomic,strong) UIView* resourcesPage;
@property(nonatomic,strong) RFGestureHelpView* gestureHelp;
@property(nonatomic,strong) UIView* importHelp;
@property(nonatomic,strong) UISegmentedControl* helpTabs;
@property(nonatomic,strong) UIButton* homePrimary;
@property(nonatomic,strong) NSArray<UIButton*>* navigation;
@property(nonatomic,strong) NSArray<UIButton*>* resolutionChoices;
@property(nonatomic,strong) UIButton* resolutionApply;
@property(nonatomic) NSInteger resolutionSelection;
@property(nonatomic) NSInteger currentPage;
- (void)showPage:(NSInteger)page;
- (void)refreshHome;
- (UIView*)makeResourcesPage;
@property(nonatomic,strong) NSTimer* timer;
@property(nonatomic,strong) NSFileCoordinator* activeCoordinator;
@property(nonatomic,strong) NSArray<UIStackView*>* resourceChoiceRows;
@property(nonatomic,strong) NSArray<NSLayoutConstraint*>* resourceCardHeights;
@property(nonatomic) CGSize resourceLayoutSize;
@property(nonatomic) BOOL resourceRoomy;
@property(nonatomic) BOOL busy;
@property(nonatomic) BOOL accepted;
@property(nonatomic) BOOL activeDataVerified;
@property(nonatomic,strong) NSString* initialReason;
- (void)showRecoveryFolders:(NSArray<NSURL*>*)folders page:(NSUInteger)page;
- (instancetype)initWithDocuments:(NSURL*)documents support:(NSURL*)support hashes:(const std::map<std::string,std::string>&)hashes reason:(NSString*)reason verified:(BOOL)verified;
@end
@implementation RFGameImportController
- (BOOL)prefersStatusBarHidden { return YES; }
- (instancetype)initWithDocuments:(NSURL*)documents support:(NSURL*)support hashes:(const std::map<std::string,std::string>&)hashes reason:(NSString*)reason verified:(BOOL)verified {
  if((self=[super initWithNibName:nil bundle:nil])){
    _documents=documents;_support=support;_staging=[support URLByAppendingPathComponent:@"GameImports" isDirectory:YES];
    _hashes=hashes;_initialReason=reason;_activeDataVerified=verified;
  }return self;
}
- (UIButton*)button:(NSString*)title action:(SEL)action {
  UIButton* b=[UIButton buttonWithType:UIButtonTypeSystem];
  UIButtonConfiguration* c=UIButtonConfiguration.filledButtonConfiguration;
  c.title=title;c.baseBackgroundColor=[UIColor colorWithRed:.13 green:.22 blue:.32 alpha:1];
  c.baseForegroundColor=[UIColor colorWithRed:.94 green:.87 blue:.66 alpha:1];
  c.contentInsets=NSDirectionalEdgeInsetsMake(14,18,14,18);b.configuration=c;
  if(action)[b addTarget:self action:action forControlEvents:UIControlEventTouchUpInside];return b;
}
#include "LauncherPages.inc"
- (UIView*)makeResourcesPage {
  UIView* page=[UIView new];page.backgroundColor=[UIColor colorWithRed:.025 green:.055 blue:.09 alpha:.94];page.layer.cornerRadius=16;
  const BOOL compact=YES; // First layout adapts to the actual page, including Duo and resized windows.
  UIScrollView* scroll=[UIScrollView new];scroll.translatesAutoresizingMaskIntoConstraints=NO;[page addSubview:scroll];
  UIStackView* stack=[UIStackView new];stack.axis=UILayoutConstraintAxisVertical;stack.spacing=compact?10:18;stack.tag=800;stack.translatesAutoresizingMaskIntoConstraints=NO;[scroll addSubview:stack];
  UILabel* title=[UILabel new];title.text=L(@"资源管理",@"Resource management");title.font=[UIFont fontWithName:@"Palatino-Bold" size:30]?:[UIFont boldSystemFontOfSize:30];title.textColor=[UIColor colorWithRed:.94 green:.87 blue:.66 alpha:1];UIStackView* header=[[UIStackView alloc] initWithArrangedSubviews:@[title]];header.axis=UILayoutConstraintAxisHorizontal;header.spacing=12;
  UIButton* help=[UIButton buttonWithType:UIButtonTypeSystem];[help setImage:[UIImage systemImageNamed:@"questionmark.circle"] forState:UIControlStateNormal];help.tintColor=title.textColor;help.accessibilityLabel=L(@"资源导入帮助",@"Resource import help");help.accessibilityIdentifier=@"launcher.resources.help";[help addTarget:self action:@selector(showImportHelp) forControlEvents:UIControlEventTouchUpInside];
  [header addArrangedSubview:help];[help.widthAnchor constraintEqualToConstant:44].active=YES;[help.heightAnchor constraintEqualToConstant:44].active=YES;[stack addArrangedSubview:header];
  self.detail=[UILabel new];self.detail.numberOfLines=0;self.detail.font=[UIFont systemFontOfSize:18];self.detail.textColor=UIColor.whiteColor;
  NSString* status=self.activeDataVerified?L(@"游戏已就绪",@"Ready to play"):self.initialReason;
  self.detail.text=status.length?status:L(@"请选择导入方式",@"Choose an import method");
  if(compact){
    title.font=[UIFont fontWithName:@"Palatino-Bold" size:24];
    self.detail.font=[UIFont systemFontOfSize:14];
  }
  [stack addArrangedSubview:self.detail];
  self.progressText=[UILabel new];self.progressText.numberOfLines=0;self.progressText.textColor=UIColor.lightGrayColor;self.progressText.font=[UIFont monospacedDigitSystemFontOfSize:16 weight:UIFontWeightRegular];[stack addArrangedSubview:self.progressText];
  self.choose=[self button:L(@"选择游戏文件夹",@"Choose game folder") action:@selector(chooseFolder)];
  self.zip=[self button:L(@"导入 ZIP 压缩包",@"Import ZIP archive") action:@selector(chooseZip)];
  self.network=[self button:L(@"电脑网页传输",@"Transfer from computer") action:@selector(toggleUpload)];
  self.inbox=[self button:L(@"Files / Finder 导入",@"Files / Finder import") action:@selector(openInbox)];
  self.recover=[self button:L(@"恢复保留的目录",@"Recover retained folder") action:@selector(recoverFolder)];
  self.cancel=[self button:L(@"取消导入",@"Cancel import") action:@selector(cancelImport)];self.cancel.enabled=NO;self.cancel.hidden=YES;
  self.start=[self button:L(@"开始游戏",@"Start game") action:@selector(startGame)];self.start.enabled=self.activeDataVerified;
  self.start.configuration=[self.start.configuration copy];
  UIButtonConfiguration* launch=self.start.configuration;launch.title=L(@"开始游戏",@"ENTER THE GAME");launch.subtitle=L(@"已校验的数据 · 本机离线运行",@"Verified data · local offline play");launch.image=[UIImage systemImageNamed:@"play.fill"];launch.imagePadding=14;launch.baseBackgroundColor=[UIColor colorWithRed:.40 green:.30 blue:.14 alpha:.96];launch.contentInsets=NSDirectionalEdgeInsetsMake(compact?10:18,20,compact?10:18,20);self.start.configuration=launch;
  self.start.configurationUpdateHandler=^(UIButton* button){UIButtonConfiguration* config=button.configuration;UIColor* color=button.enabled?[UIColor colorWithRed:.98 green:.90 blue:.68 alpha:1]:[UIColor colorWithRed:.75 green:.78 blue:.81 alpha:1];config.attributedTitle=[[NSAttributedString alloc] initWithString:button.enabled?L(@"开始游戏",@"ENTER THE GAME"):L(@"请先导入游戏",@"IMPORT GAME TO BEGIN") attributes:@{NSForegroundColorAttributeName:color,NSFontAttributeName:[UIFont boldSystemFontOfSize:19]}];config.attributedSubtitle=[[NSAttributedString alloc] initWithString:button.enabled?L(@"已校验的数据 · 本机离线运行",@"Verified data · local offline play"):L(@"需要与此 App 匹配的 TFT 1.26a",@"TFT 1.26a matching this App is required") attributes:@{NSForegroundColorAttributeName:color,NSFontAttributeName:[UIFont systemFontOfSize:13]}];button.configuration=config;};
  // The primary launch action lives on Home; keep its state for import validation.
  self.start.hidden=YES;[stack addArrangedSubview:self.start];
  NSArray* choices=@[self.choose,self.zip,self.network,self.inbox];NSArray* symbols=@[@"folder",@"doc.zipper",@"wifi",@"externaldrive"];
  NSArray* subtitles=@[L(@"iCloud · 外置磁盘 · SMB",@"iCloud · external drive · SMB"),L(@"完整 TFT 1.26a 副本",@"Complete TFT 1.26a copy"),L(@"同一 Wi-Fi · 浏览器上传",@"Same Wi-Fi · browser upload"),L(@"USB 文件共享 · 本机文件",@"USB file sharing · local files")];
  for(NSUInteger i=0;i<choices.count;i++){UIButton* b=choices[i];UIButtonConfiguration* c=b.configuration;c.image=[UIImage systemImageNamed:symbols[i]];c.imagePlacement=NSDirectionalRectEdgeTop;c.imagePadding=10;c.subtitle=subtitles[i];c.titleAlignment=UIButtonConfigurationTitleAlignmentCenter;c.contentInsets=NSDirectionalEdgeInsetsMake(compact?10:16,8,compact?10:16,8);if(compact){c.titleTextAttributesTransformer=^NSDictionary*(NSDictionary* incoming){NSMutableDictionary* attributes=[incoming mutableCopy];attributes[NSFontAttributeName]=[UIFont systemFontOfSize:14 weight:UIFontWeightSemibold];return attributes;};c.subtitle=nil;}b.configuration=c;}
  NSMutableArray* choiceRows=[NSMutableArray new];
  for(NSUInteger i=0;i<2;i++){UIStackView* row=[UIStackView new];row.axis=UILayoutConstraintAxisHorizontal;row.spacing=12;row.distribution=UIStackViewDistributionFillEqually;[stack addArrangedSubview:row];[choiceRows addObject:row];}
  self.resourceChoiceRows=choiceRows;
  for(UIButton* choice in choices)[choiceRows[0] addArrangedSubview:choice];
  [choiceRows[1] setHidden:YES];
  self.mapsImport=[self button:L(@"导入地图 / 地图 ZIP",@"Import map / map ZIP") action:@selector(chooseMaps)];self.mapsImport.accessibilityIdentifier=@"launcher.import.maps";
  UIButtonConfiguration* mapsConfig=self.mapsImport.configuration;mapsConfig.image=[UIImage systemImageNamed:@"map.fill"];mapsConfig.imagePadding=12;mapsConfig.subtitle=L(@"w3m · w3x · ZIP；保留已有地图与存档",@"w3m · w3x · ZIP; existing maps and saves retained");self.mapsImport.configuration=mapsConfig;self.mapsImport.enabled=YES;
  self.campaignsImport=[self button:L(@"导入自定义战役 / 战役 ZIP",@"Import custom campaign / campaign ZIP") action:@selector(chooseCampaigns)];
  self.campaignsImport.accessibilityIdentifier=@"launcher.import.campaigns";
  self.campaignsImport.enabled=YES;
  NSArray* utilityRows=@[@[self.mapsImport,self.campaignsImport]];
  NSArray* headings=@[L(@"地图与战役",@"Maps & campaigns")];
  for(NSUInteger i=0;i<utilityRows.count;i++){
    UILabel* heading=[self copyLabel:headings[i] heading:YES];heading.font=[UIFont boldSystemFontOfSize:compact?16:20];
    [stack addArrangedSubview:heading];
    UIStackView* row=[[UIStackView alloc] initWithArrangedSubviews:utilityRows[i]];
    row.axis=UILayoutConstraintAxisHorizontal;row.spacing=12;row.distribution=UIStackViewDistributionFillEqually;
    [stack addArrangedSubview:row];
  }
  UIButtonConfiguration* campaignConfig=self.campaignsImport.configuration;
  campaignConfig.image=[UIImage systemImageNamed:@"book.closed.fill"];campaignConfig.imagePadding=12;
  campaignConfig.subtitle=@"w3n · ZIP";self.campaignsImport.configuration=campaignConfig;
  UIStackView* recoveryRow=[[UIStackView alloc] initWithArrangedSubviews:@[self.recover,self.cancel]];
  recoveryRow.axis=UILayoutConstraintAxisHorizontal;recoveryRow.spacing=12;recoveryRow.distribution=UIStackViewDistributionFillEqually;
  [stack addArrangedSubview:recoveryRow];
  for(UIButton* b in @[self.choose,self.zip,self.network,self.inbox,self.recover,self.start]){b.layer.borderWidth=1;b.layer.borderColor=[UIColor colorWithRed:.53 green:.47 blue:.30 alpha:.65].CGColor;b.layer.cornerRadius=10;b.clipsToBounds=YES;}

  NSMutableArray* heights=[NSMutableArray new];
  for(UIButton* card in @[self.choose,self.zip,self.network,self.inbox,self.mapsImport,self.campaignsImport]){
    NSLayoutConstraint* height=[card.heightAnchor constraintGreaterThanOrEqualToConstant:44];height.active=YES;[heights addObject:height];
  }
  self.resourceCardHeights=heights;
  [NSNotificationCenter.defaultCenter addObserver:self selector:@selector(stopUpload) name:UIApplicationDidEnterBackgroundNotification object:nil];
  NSLayoutConstraint* preferredWidth=[stack.widthAnchor constraintEqualToAnchor:scroll.frameLayoutGuide.widthAnchor multiplier:.98];preferredWidth.priority=UILayoutPriorityDefaultHigh;
  [NSLayoutConstraint activateConstraints:@[
    [scroll.leadingAnchor constraintEqualToAnchor:page.safeAreaLayoutGuide.leadingAnchor constant:24],
    [scroll.trailingAnchor constraintEqualToAnchor:page.safeAreaLayoutGuide.trailingAnchor constant:-24],
    [scroll.topAnchor constraintEqualToAnchor:page.safeAreaLayoutGuide.topAnchor constant:20],
    [scroll.bottomAnchor constraintEqualToAnchor:page.safeAreaLayoutGuide.bottomAnchor constant:-20],
    [stack.topAnchor constraintEqualToAnchor:scroll.contentLayoutGuide.topAnchor],
    [stack.bottomAnchor constraintEqualToAnchor:scroll.contentLayoutGuide.bottomAnchor constant:-20],
    [stack.centerXAnchor constraintEqualToAnchor:scroll.frameLayoutGuide.centerXAnchor],
    [stack.widthAnchor constraintLessThanOrEqualToAnchor:scroll.frameLayoutGuide.widthAnchor constant:-24],
    preferredWidth,
    [stack.widthAnchor constraintLessThanOrEqualToConstant:2400]
  ]];
  return page;
}
// Adapt to available page space rather than the phone/tablet marketing name.
- (void)viewDidLayoutSubviews {
  [super viewDidLayoutSubviews];
  if(self.currentPage!=1||!self.resourcesPage.window)return;
  CGSize size=self.resourcesPage.bounds.size;
  if(size.width<=0||size.height<=0||CGSizeEqualToSize(size,self.resourceLayoutSize))return;
  self.resourceLayoutSize=size;
  BOOL roomy=size.height>=500&&size.width/size.height<2.05;
  self.resourceRoomy=roomy;
  UIStackView* stack=(UIStackView*)[self.resourcesPage viewWithTag:800];stack.spacing=roomy?18:10;
  NSArray* choices=@[self.choose,self.zip,self.network,self.inbox];
  for(UIStackView* row in self.resourceChoiceRows){for(UIView* card in row.arrangedSubviews){[row removeArrangedSubview:card];[card removeFromSuperview];}}
  for(NSUInteger i=0;i<choices.count;i++)[self.resourceChoiceRows[roomy?i/2:0] addArrangedSubview:choices[i]];
  self.resourceChoiceRows[1].hidden=!roomy;
  NSArray* subtitles=@[L(@"iCloud · 外置磁盘 · SMB",@"iCloud · external drive · SMB"),L(@"完整 TFT 1.26a 副本",@"Complete TFT 1.26a copy"),L(@"同一 Wi-Fi · 浏览器上传",@"Same Wi-Fi · browser upload"),L(@"USB 文件共享 · 本机文件",@"USB file sharing · local files")];
  for(NSUInteger i=0;i<choices.count;i++){
    UIButton* card=choices[i];UIButtonConfiguration* config=card.configuration;
    config.subtitle=roomy?subtitles[i]:nil;
    config.preferredSymbolConfigurationForImage=[UIImageSymbolConfiguration configurationWithPointSize:roomy?28:20 weight:UIImageSymbolWeightRegular];
    config.contentInsets=NSDirectionalEdgeInsetsMake(roomy?20:10,12,roomy?20:10,12);
    config.titleTextAttributesTransformer=^NSDictionary*(NSDictionary* incoming){NSMutableDictionary* attributes=[incoming mutableCopy];attributes[NSFontAttributeName]=[UIFont systemFontOfSize:roomy?20:14 weight:UIFontWeightSemibold];return attributes;};card.configuration=config;
  }
  // Three equal card rows occupy the generous height; text may grow beyond
  // these minimums and remains scrollable with larger accessibility fonts.
  CGFloat height=roomy?MAX(96,(size.height-250)/3):44;
  for(NSLayoutConstraint* constraint in self.resourceCardHeights)constraint.constant=height;
  self.detail.font=[UIFont systemFontOfSize:roomy?18:14];
}
- (UIInterfaceOrientationMask)supportedInterfaceOrientations{return UIInterfaceOrientationMaskLandscape;}
- (void)exportDiagnostics {
  if(self.busy)return;
  self.diagnostics.enabled=NO;
  self.progressText.text=L(@"正在整理诊断日志…",@"Preparing diagnostic logs…");
  dispatch_async(dispatch_get_global_queue(QOS_CLASS_UTILITY,0),^{@autoreleasepool{
    NSError* error=nil;NSURL* report=RFExportDiagnostics(self.support,&error);
    CFRunLoopPerformBlock(CFRunLoopGetMain(),kCFRunLoopDefaultMode,^{
      self.diagnostics.enabled=YES;
      if(!report){self.progressText.text=[NSString stringWithFormat:L(@"日志导出失败（%ld），请检查可用空间后重试。",@"Log export failed (%ld). Check free space and retry."),(long)error.code];return;}
      self.progressText.text=L(@"诊断日志已生成。请选择保存或分享。",@"Diagnostic report ready. Choose where to save or share.");
      UIActivityViewController* share=[[UIActivityViewController alloc]initWithActivityItems:@[report] applicationActivities:nil];
      share.popoverPresentationController.sourceView=self.diagnostics;
      share.popoverPresentationController.sourceRect=self.diagnostics.bounds;
      [self presentViewController:share animated:YES completion:nil];
    });CFRunLoopWakeUp(CFRunLoopGetMain());
  }});
}
- (void)chooseFolder {
  if(self.busy)return;self.choosingMaps=NO;self.choosingCampaigns=NO;[self stopUpload];
  UIDocumentPickerViewController* picker=[[UIDocumentPickerViewController alloc] initForOpeningContentTypes:@[UTTypeFolder] asCopy:NO];
  picker.delegate=self;picker.allowsMultipleSelection=NO;[self presentViewController:picker animated:YES completion:nil];
}
- (void)documentPicker:(UIDocumentPickerViewController*)controller didPickDocumentsAtURLs:(NSArray<NSURL*>*)urls {
  (void)controller;if(urls.count!=1)return;
  BOOL maps=self.choosingMaps,campaigns=self.choosingCampaigns;self.choosingMaps=NO;self.choosingCampaigns=NO;
  if(maps||campaigns)[self importMaps:urls.firstObject campaigns:campaigns];else [self importFolder:urls.firstObject];
}
- (void)documentPickerWasCancelled:(UIDocumentPickerViewController*)controller {(void)controller;self.choosingMaps=NO;self.choosingCampaigns=NO;}
- (void)recoverFolder {
  if(self.busy)return;
  NSError* error=nil;NSArray<NSURL*>* folders=RFImportRecoveryFolders(self.staging,&error);
  if(!folders){self.progressText.text=[NSString stringWithFormat:L(@"无法读取保留目录（错误 %ld）。请重试。",@"Unable to read retained folders (error %ld). Retry."),(long)error.code];return;}
  if(!folders.count){self.progressText.text=L(@"暂无保留目录。",@"No retained folders available.");return;}
  [self showRecoveryFolders:folders page:0];
}
- (void)showRecoveryFolders:(NSArray<NSURL*>*)folders page:(NSUInteger)page {
  NSArray<NSURL*>* entries=RFImportRecoveryPage(folders,page);if(self.busy||!entries.count)return;
  NSUInteger pages=1+(folders.count-1)/kRFRecoveryPageSize;
  NSString* title=[NSString stringWithFormat:L(@"保留的导入目录（%lu / %lu）",@"Retained import folders (%lu / %lu)"),(unsigned long)page+1,(unsigned long)pages];
  [self.recoveryPanel removeFromSuperview];
  UIView* overlay=[UIView new];overlay.translatesAutoresizingMaskIntoConstraints=NO;overlay.backgroundColor=[UIColor.blackColor colorWithAlphaComponent:.65];self.recoveryPanel=overlay;[self.view addSubview:overlay];
  UIView* panel=[UIView new];panel.translatesAutoresizingMaskIntoConstraints=NO;panel.backgroundColor=[UIColor colorWithRed:.10 green:.13 blue:.17 alpha:1];panel.layer.cornerRadius=16;[overlay addSubview:panel];
  UILabel* heading=[UILabel new];heading.text=title;heading.textColor=UIColor.whiteColor;heading.font=[UIFont boldSystemFontOfSize:20];heading.textAlignment=NSTextAlignmentCenter;heading.numberOfLines=0;heading.tag=700;
  UILabel* explanation=[UILabel new];explanation.text=L(@"按最近修改时间排序。恢复前重新校验，现有数据会保留。",@"Newest modified first. Recovery revalidates files and retains current data.");explanation.textColor=UIColor.lightGrayColor;explanation.font=[UIFont systemFontOfSize:14];explanation.numberOfLines=0;
  UIScrollView* scroll=[UIScrollView new];scroll.translatesAutoresizingMaskIntoConstraints=NO;
  UIStackView* rows=[UIStackView new];rows.axis=UILayoutConstraintAxisVertical;rows.spacing=8;rows.translatesAutoresizingMaskIntoConstraints=NO;[scroll addSubview:rows];
  for(NSURL* folder in entries){
    UIButton* button=[self button:RFImportRecoveryTitle(folder,NSLocale.currentLocale) action:NULL];button.titleLabel.font=[UIFont systemFontOfSize:14];button.titleLabel.numberOfLines=2;
    [button addAction:[UIAction actionWithHandler:^(UIAction* action){(void)action;[self.recoveryPanel removeFromSuperview];self.recoveryPanel=nil;[self importFolder:folder];}] forControlEvents:UIControlEventTouchUpInside];[rows addArrangedSubview:button];
  }
  UIStackView* footer=[UIStackView new];footer.axis=UILayoutConstraintAxisHorizontal;footer.spacing=8;footer.distribution=UIStackViewDistributionFillEqually;
  if(page>0){UIButton* previous=[self button:L(@"上一页",@"Previous") action:NULL];previous.tag=702;[previous addAction:[UIAction actionWithHandler:^(UIAction* action){(void)action;[self showRecoveryFolders:folders page:page-1];}] forControlEvents:UIControlEventTouchUpInside];[footer addArrangedSubview:previous];}
  if(page+1<pages){UIButton* next=[self button:L(@"下一页",@"Next") action:NULL];next.tag=701;[next addAction:[UIAction actionWithHandler:^(UIAction* action){(void)action;[self showRecoveryFolders:folders page:page+1];}] forControlEvents:UIControlEventTouchUpInside];[footer addArrangedSubview:next];}
  UIButton* close=[self button:L(@"取消",@"Cancel") action:NULL];close.tag=703;[close addAction:[UIAction actionWithHandler:^(UIAction* action){(void)action;[self.recoveryPanel removeFromSuperview];self.recoveryPanel=nil;}] forControlEvents:UIControlEventTouchUpInside];[footer addArrangedSubview:close];
  UIStackView* content=[[UIStackView alloc] initWithArrangedSubviews:@[heading,explanation,scroll,footer]];content.axis=UILayoutConstraintAxisVertical;content.spacing=12;content.translatesAutoresizingMaskIntoConstraints=NO;[panel addSubview:content];
  NSLayoutConstraint* width=[panel.widthAnchor constraintEqualToAnchor:overlay.safeAreaLayoutGuide.widthAnchor multiplier:.92];width.priority=750;
  NSLayoutConstraint* height=[panel.heightAnchor constraintEqualToConstant:680];height.priority=750;
  [NSLayoutConstraint activateConstraints:@[
    [overlay.leadingAnchor constraintEqualToAnchor:self.view.leadingAnchor],[overlay.trailingAnchor constraintEqualToAnchor:self.view.trailingAnchor],[overlay.topAnchor constraintEqualToAnchor:self.view.topAnchor],[overlay.bottomAnchor constraintEqualToAnchor:self.view.bottomAnchor],
    [panel.centerXAnchor constraintEqualToAnchor:overlay.safeAreaLayoutGuide.centerXAnchor],[panel.centerYAnchor constraintEqualToAnchor:overlay.safeAreaLayoutGuide.centerYAnchor],width,height,[panel.widthAnchor constraintLessThanOrEqualToConstant:820],[panel.heightAnchor constraintLessThanOrEqualToAnchor:overlay.safeAreaLayoutGuide.heightAnchor constant:-32],
    [content.leadingAnchor constraintEqualToAnchor:panel.leadingAnchor constant:16],[content.trailingAnchor constraintEqualToAnchor:panel.trailingAnchor constant:-16],[content.topAnchor constraintEqualToAnchor:panel.topAnchor constant:16],[content.bottomAnchor constraintEqualToAnchor:panel.bottomAnchor constant:-16],
    [rows.leadingAnchor constraintEqualToAnchor:scroll.contentLayoutGuide.leadingAnchor],[rows.trailingAnchor constraintEqualToAnchor:scroll.contentLayoutGuide.trailingAnchor],[rows.topAnchor constraintEqualToAnchor:scroll.contentLayoutGuide.topAnchor],[rows.bottomAnchor constraintEqualToAnchor:scroll.contentLayoutGuide.bottomAnchor],[rows.widthAnchor constraintEqualToAnchor:scroll.frameLayoutGuide.widthAnchor]
  ]];
}
- (void)cancelImport {
  if(_work)_work->cancel.store(true);
  [self.activeCoordinator cancel];
  self.cancel.enabled=NO;self.progressText.text=L(@"正在取消或完成已开始的最终校验…",@"Cancelling, or finishing final validation already in progress…");
}
- (void)showLanSettings {if(!self.busy)[self presentViewController:[RFLanSettingsController new] animated:YES completion:nil];}
- (void)startGame {if(!self.busy&&self.start.enabled){if(!RFApplyLanPeers(NSUserDefaults.standardUserDefaults)){self.progressText.text=L(@"无法应用局域网设置，请重试。",@"Unable to apply LAN settings. Please retry.");return;}[self stopUpload];self.accepted=YES;}}
- (void)chooseZip {
  if(self.busy)return;self.choosingMaps=NO;self.choosingCampaigns=NO;[self stopUpload];
  UIDocumentPickerViewController* picker=[[UIDocumentPickerViewController alloc] initForOpeningContentTypes:@[UTTypeZIP] asCopy:NO];picker.delegate=self;[self presentViewController:picker animated:YES completion:nil];
}
- (void)chooseMaps {
  if(self.busy)return;if(!self.start.enabled){self.progressText.text=L(@"请先导入游戏资源，再导入地图或战役。",@"Import game resources before adding maps or campaigns.");return;}[self stopUpload];self.choosingMaps=YES;self.choosingCampaigns=NO;
  // Warcraft map UTIs are not registered by all providers. Data also permits
  // external-drive/SMB maps; the importer enforces extensions and MPQ envelopes.
  UIDocumentPickerViewController* picker=[[UIDocumentPickerViewController alloc]initForOpeningContentTypes:@[UTTypeData,UTTypeZIP] asCopy:NO];picker.delegate=self;picker.allowsMultipleSelection=NO;[self presentViewController:picker animated:YES completion:nil];
}
- (void)chooseCampaigns {
  if(self.busy)return;if(!self.start.enabled){self.progressText.text=L(@"请先导入游戏资源，再导入地图或战役。",@"Import game resources before adding maps or campaigns.");return;}[self stopUpload];self.choosingMaps=NO;self.choosingCampaigns=YES;
  UIDocumentPickerViewController* picker=[[UIDocumentPickerViewController alloc]initForOpeningContentTypes:@[UTTypeData,UTTypeZIP] asCopy:NO];picker.delegate=self;picker.allowsMultipleSelection=NO;[self presentViewController:picker animated:YES completion:nil];
}
- (void)importMaps:(NSURL*)source campaigns:(BOOL)campaigns {
  if(self.busy)return;if(!self.start.enabled){self.progressText.text=L(@"请先导入游戏资源，再导入地图或战役。",@"Import game resources before adding maps or campaigns.");return;}[self stopUpload];
  NSError* setupError=nil;if(![NSFileManager.defaultManager createDirectoryAtURL:self.staging withIntermediateDirectories:YES attributes:@{NSFilePosixPermissions:@0700} error:&setupError]){self.progressText.text=L(@"无法创建地图导入目录，请检查可用空间。",@"Cannot create map staging folder. Check free space.");return;}
  self.busy=YES;self.start.enabled=NO;for(UIButton* b in @[self.choose,self.zip,self.mapsImport,self.campaignsImport,self.network,self.inbox,self.recover])b.enabled=NO;self.cancel.hidden=NO;self.cancel.enabled=YES;[self refreshHome];
  self.detail.text=campaigns?L(@"正在检查并导入自定义战役。ZIP 仅提取 w3n。",@"Checking and importing custom campaigns. ZIP extracts only w3n files."):L(@"正在导入地图。将自动检查地图格式。ZIP 仅提取 w3m / w3x；成功后在自定义游戏的 Download 文件夹中选择。",@"Checking map formats. ZIP extracts only w3m / w3x files. After import, select them under Download in Custom Game.");
  _work=std::make_shared<ImportWork>();auto work=_work;
  NSString* batch=[@"Import-" stringByAppendingString:NSUUID.UUID.UUIDString];
  NSFileCoordinator* coordinator=[[NSFileCoordinator alloc]initWithFilePresenter:nil];self.activeCoordinator=coordinator;
  self.timer=[NSTimer scheduledTimerWithTimeInterval:.25 repeats:YES block:^(__unused NSTimer* timer){self.progressText.text=[NSString stringWithFormat:L(@"已处理 %.1f MiB",@"Processed %.1f MiB"),work->copied.load()/1048576.];}];
  __block UIBackgroundTaskIdentifier background=UIBackgroundTaskInvalid;
  background=[UIApplication.sharedApplication beginBackgroundTaskWithName:@"Nuke War map import" expirationHandler:^{work->cancel.store(true);[coordinator cancel];if(background!=UIBackgroundTaskInvalid){[UIApplication.sharedApplication endBackgroundTask:background];background=UIBackgroundTaskInvalid;}}];
  dispatch_async(dispatch_get_global_queue(QOS_CLASS_UTILITY,0),^{@autoreleasepool{
    BOOL scoped=[source startAccessingSecurityScopedResource];__block refrozen::ios::StandaloneMapsResult result;__block BOOL ran=NO;NSError* accessError=nil;
    [coordinator coordinateReadingItemAtURL:source options:NSFileCoordinatorReadingWithoutChanges error:&accessError byAccessor:^(NSURL* readable){ran=YES;
      NSURL* game=[self.documents URLByAppendingPathComponent:@"Game" isDirectory:YES];
      result=refrozen::ios::ImportStandaloneMaps(readable.fileSystemRepresentation,self.staging.fileSystemRepresentation,game.fileSystemRepresentation,batch.UTF8String,UINT64_C(2)*1024*1024*1024,[work](uint64_t bytes){work->copied.store(bytes);return !work->cancel.load();},campaigns);
    }];if(scoped)[source stopAccessingSecurityScopedResource];
    // SDL_main presents the launcher inside a nested main run loop. Match the
    // game-resource importer: dispatch-main work cannot drain until it returns.
    CFRunLoopPerformBlock(CFRunLoopGetMain(),kCFRunLoopDefaultMode,^{
      if(background!=UIBackgroundTaskInvalid){[UIApplication.sharedApplication endBackgroundTask:background];background=UIBackgroundTaskInvalid;}
      [self.timer invalidate];self.timer=nil;self.activeCoordinator=nil;self.busy=NO;self.start.enabled=YES;
      for(UIButton* b in @[self.choose,self.zip,self.mapsImport,self.campaignsImport,self.network,self.inbox,self.recover])b.enabled=YES;self.cancel.hidden=YES;self.cancel.enabled=NO;
      if(ran&&result){
        NSMutableArray* files=[NSMutableArray array];for(const auto& map:result.files)[files addObject:@{@"path":@(map.path.c_str()),@"sha256":@(map.sha256.c_str())}];
        NSData* receipt=[NSJSONSerialization dataWithJSONObject:@{@"batch":batch,@"maps":files,@"duplicates":@(result.duplicates),@"normalized":@(result.normalized),@"bytes":@(result.bytes),@"date":NSDate.date.description} options:NSJSONWritingPrettyPrinted error:nil];[receipt writeToURL:[self.staging URLByAppendingPathComponent:[batch stringByAppendingString:@".json"]] options:NSDataWritingAtomic error:nil];
        self.detail.text=campaigns?L(@"战役导入成功。现有战役与存档已保留；实际兼容性以游戏加载结果为准。",@"Campaigns imported. Existing campaigns and saves were retained. Actual compatibility is verified when loading in game."):L(@"地图导入成功，原有游戏、地图与存档均已保留。实际兼容性以游戏加载结果为准。",@"Maps imported. Existing game data, maps and saves were retained. The game verifies actual compatibility when loading each map.");
        NSString* counts=[NSString stringWithFormat:campaigns?L(@"新增 %lu 个战役，跳过 %lu 个重复文件。",@"Added %lu campaigns and skipped %lu duplicates."):L(@"新增 %lu 张，跳过 %lu 张重复地图。",@"Added %lu maps and skipped %lu duplicates."),(unsigned long)result.files.size(),(unsigned long)result.duplicates];
        if(result.normalized){
          counts=[counts stringByAppendingFormat:L(@" 已整理 %lu 张地图的 MPQ 包装。",@" Normalized MPQ packaging for %lu maps."),(unsigned long)result.normalized];
        }
        self.progressText.text=[counts stringByAppendingString:campaigns?L(@" 开始游戏 → 单人游戏 → 自定义战役。",@" Start game → Single Player → Custom Campaign."):L(@" 开始游戏 → 单人游戏 → 自定义游戏 → Download。",@" Start game → Single Player → Custom Game → Download.")];
      }else{
        self.detail.text=campaigns?L(@"战役导入未完成，已有战役和存档保持不变。",@"Campaign import did not complete. Existing campaigns and saves are unchanged."):L(@"地图导入未完成，原有地图与存档未更改。",@"Map import did not complete. Existing maps and saves are unchanged.");
        NSString* reason=ran?@(result.error.c_str()):L(@"无法访问所选文件，请重新选择。",@"Cannot access the selected file. Choose it again.");
        if(campaigns&&ran&&!result.error.empty())reason=L(@"战役文件无效、版本不支持或导入失败。请使用兼容 1.26a 的 .w3n，并检查可用空间。",@"Invalid, unsupported or unreadable campaign. Use a 1.26a-compatible .w3n and check free space.");
        using refrozen::ios::MapIssue;
        switch(result.issue){
          case MapIssue::Envelope: reason=L(@"地图容器损坏、不完整或使用了无法自动转换的包装。",@"The map archive is damaged, incomplete or uses packaging that cannot be converted."); break;
          case MapIssue::NewMapInfo: reason=L(@"地图信息采用新版格式，1.26a 无法读取。",@"Warcraft III 1.26a cannot read this newer map information format."); break;
          case MapIssue::NewTerrain: reason=L(@"地图地形采用新版格式，1.26a 无法读取。",@"Warcraft III 1.26a cannot read this newer terrain format."); break;
          case MapIssue::LuaOnly: reason=L(@"此地图使用 Lua 脚本，1.26a 仅支持 JASS 地图脚本。",@"This map uses Lua. Warcraft III 1.26a supports JASS map scripts."); break;
          case MapIssue::Staging: reason=L(@"无法写入处理后的地图，请检查剩余空间。",@"Cannot write the processed map. Check available storage."); break;
          case MapIssue::Cancelled: reason=L(@"地图导入已取消。",@"Map import cancelled."); break;
          case MapIssue::None: break;
        }
        if(!result.issueFile.empty() && result.issue!=MapIssue::Cancelled){
          NSString* file=@(result.issueFile.c_str());
          if(file)reason=[NSString stringWithFormat:@"%@\n%@",file,reason];
        }
        self.progressText.text=reason;
      }
      fprintf(stderr,"ios-map-import: success=%d maps=%zu normalized=%zu bytes=%llu error=%s\n",ran&&bool(result),result.files.size(),result.normalized,(unsigned long long)result.bytes,result.error.c_str());[self refreshHome];
    });CFRunLoopWakeUp(CFRunLoopGetMain());
  }});
}
- (void)stopUpload {
  if(_upload){_upload->stop();_upload.reset();self.progressText.text=L(@"网页传输已关闭。需要时可重新开启。",@"Web transfer stopped. Start it again when needed.");}
  UIButtonConfiguration* config=self.network.configuration;config.title=L(@"电脑网页传输",@"Transfer from computer");self.network.configuration=config;
}
- (void)toggleUpload {
  if(self.busy)return;if(_upload){[self stopUpload];self.progressText.text=L(@"传输服务已关闭。",@"Transfer server stopped.");return;}
  NSError* error=nil;[NSFileManager.defaultManager createDirectoryAtURL:self.staging withIntermediateDirectories:YES attributes:@{NSFilePosixPermissions:@0700} error:&error];
  struct statvfs disk{};if(statvfs(self.staging.fileSystemRepresentation,&disk)||uint64_t(disk.f_bavail)*disk.f_frsize<UINT64_C(1024)*1024*1024){self.progressText.text=L(@"请至少腾出 1 GiB 空间。",@"Free at least 1 GiB of storage.");return;}
  NSString* ip=nil;struct ifaddrs* addresses=nullptr;if(getifaddrs(&addresses)==0){for(auto* a=addresses;a;a=a->ifa_next)if(a->ifa_addr&&a->ifa_addr->sa_family==AF_INET&&strcmp(a->ifa_name,"en0")==0){char buffer[INET_ADDRSTRLEN];inet_ntop(AF_INET,&((sockaddr_in*)a->ifa_addr)->sin_addr,buffer,sizeof buffer);ip=@(buffer);}freeifaddrs(addresses);}
  if(!ip){self.progressText.text=L(@"请连接 Wi-Fi 后重试。",@"Connect to Wi-Fi and retry.");return;}
  NSString* token=NSUUID.UUID.UUIDString;NSURL* file=[self.staging URLByAppendingPathComponent:[token stringByAppendingPathExtension:@"zip"]];
  uint64_t budget=std::min<uint64_t>(UINT64_C(32)*1024*1024*1024,uint64_t(disk.f_bavail)*disk.f_frsize-512*1024*1024);
  _upload=std::make_unique<refrozen::ios::LauncherUpload>();__weak RFGameImportController* weakSelf=self;
  bool started=_upload->start(token.UTF8String,file.fileSystemRepresentation,budget,[weakSelf](bool ok,std::string path){
    NSString* value=@(path.c_str());CFRunLoopPerformBlock(CFRunLoopGetMain(),kCFRunLoopDefaultMode,^{RFGameImportController* owner=weakSelf;if(!owner)return;[owner stopUpload];if(ok){NSURL* received=[NSURL fileURLWithPath:value];if([value containsString:@".campaigns."])[owner importMaps:received campaigns:YES];else if([value containsString:@".maps."])[owner importMaps:received campaigns:NO];else [owner importFolder:received];}else owner.progressText.text=L(@"传输中断，请重新开启传输重试。",@"Transfer interrupted. Restart transfer to retry.");});CFRunLoopWakeUp(CFRunLoopGetMain());
  });
  if(!started){[self stopUpload];self.progressText.text=L(@"无法启动传输服务。",@"Cannot start transfer server.");return;}
  self.progressText.text=[NSString stringWithFormat:L(@"在同一 Wi-Fi 的电脑浏览器打开：\nhttp://%@:%u/%@\n选择游戏资源、地图或战役，传输后在本机校验导入。仅在可信网络使用；切后台自动关闭。",@"Open in a computer browser on the same Wi-Fi:\nhttp://%@:%u/%@\nChoose game resources, maps or campaigns; check import results on this device. Use a trusted network; backgrounding stops the server."),ip,_upload->port,token];
  UIButtonConfiguration* config=self.network.configuration;config.title=L(@"关闭网页传输",@"Stop web transfer");self.network.configuration=config;
}
- (void)openInbox {
  if(self.busy)return;[self stopUpload];
  NSArray<NSURL*>* files=[NSFileManager.defaultManager contentsOfDirectoryAtURL:self.documents includingPropertiesForKeys:nil options:NSDirectoryEnumerationSkipsHiddenFiles error:nil];
  NSMutableArray<NSURL*>* entries=[files mutableCopy]?:[NSMutableArray array];
  NSURL* inbox=[self.documents URLByAppendingPathComponent:@"Inbox"];NSArray* delivered=[NSFileManager.defaultManager contentsOfDirectoryAtURL:inbox includingPropertiesForKeys:nil options:NSDirectoryEnumerationSkipsHiddenFiles error:nil];if(delivered)[entries addObjectsFromArray:delivered];
  NSMutableArray<NSURL*>* candidates=[NSMutableArray array];for(NSURL* file in entries){NSNumber* directory=nil;[file getResourceValue:&directory forKey:NSURLIsDirectoryKey error:nil];if([file.pathExtension.lowercaseString isEqualToString:@"zip"]||([directory boolValue]&&![file.lastPathComponent isEqualToString:@"Game"]&&![file.lastPathComponent isEqualToString:@"Saves"]&&![file.lastPathComponent isEqualToString:@"Inbox"]))[candidates addObject:file];}
  UIAlertController* alert=[UIAlertController alertControllerWithTitle:L(@"Files / Finder 导入",@"Files / Finder import") message:L(@"通过 Finder 的文件共享，或“文件 → 我的设备 → reFrozen”，放入完整游戏文件夹或 ZIP。也可在系统选择器访问 iCloud、外置磁盘或 SMB。下方选择检测到的文件。",@"Copy your complete game folder or ZIP through Finder File Sharing, or Files → On My Device → reFrozen. The system picker also supports iCloud, external drives and SMB. Select a detected item below.") preferredStyle:UIAlertControllerStyleAlert];
  for(NSURL* item in [candidates subarrayWithRange:NSMakeRange(0,MIN(candidates.count,8))])[alert addAction:[UIAlertAction actionWithTitle:item.lastPathComponent style:UIAlertActionStyleDefault handler:^(UIAlertAction* action){(void)action;[self importFolder:item];}]];
  [alert addAction:[UIAlertAction actionWithTitle:L(@"浏览文件夹",@"Browse folders") style:UIAlertActionStyleDefault handler:^(UIAlertAction* action){(void)action;[self chooseFolder];}]];[alert addAction:[UIAlertAction actionWithTitle:L(@"浏览 ZIP",@"Browse ZIP") style:UIAlertActionStyleDefault handler:^(UIAlertAction* action){(void)action;[self chooseZip];}]];[alert addAction:[UIAlertAction actionWithTitle:L(@"关闭",@"Close") style:UIAlertActionStyleCancel handler:nil]];[self presentViewController:alert animated:YES completion:nil];
}
- (void)importFolder:(NSURL*)source {
  if(self.busy)return;[self stopUpload];
  NSError* mkdirError=nil;
  if(![NSFileManager.defaultManager createDirectoryAtURL:self.staging withIntermediateDirectories:YES attributes:@{NSFilePosixPermissions:@0700} error:&mkdirError]){
    self.detail.text=L(@"无法创建私有导入目录，请检查存储空间。",@"Cannot create the private import folder. Check available storage.");return;
  }
  // A failed replacement must not strand already verified active data. Entry
  // performs its full validation again after Start; this is only UI availability.
  const BOOL previouslyUsable=self.start.enabled;
  self.busy=YES;self.mapsImport.enabled=NO;self.campaignsImport.enabled=NO;[self refreshHome];self.zip.enabled=NO;self.network.enabled=NO;self.inbox.enabled=NO;self.choose.enabled=NO;self.recover.enabled=NO;self.start.enabled=NO;self.cancel.enabled=YES;self.cancel.hidden=NO;
  self.detail.text=L(@"正在准备并校验副本。请保留原文件；导入结束后将保留旧数据。",@"Preparing and validating a private copy. Keep the original files. Previous data will be retained.");
  _work=std::make_shared<ImportWork>();auto work=_work;
  NSString* candidate=[@"import-" stringByAppendingString:NSUUID.UUID.UUIDString];
  self.timer=[NSTimer scheduledTimerWithTimeInterval:.25 repeats:YES block:^(NSTimer* timer){
    (void)timer;self.progressText.text=[NSString stringWithFormat:L(@"已处理 %.1f MiB · 校验时字节数可能暂不变化",@"Processed %.1f MiB · byte count may pause during validation"),work->copied.load()/1048576.0];
  }];
  NSFileCoordinator* coordinator=[[NSFileCoordinator alloc] initWithFilePresenter:nil];self.activeCoordinator=coordinator;
  __block UIBackgroundTaskIdentifier background=UIBackgroundTaskInvalid;
  background=[UIApplication.sharedApplication beginBackgroundTaskWithName:@"reFrozen game import" expirationHandler:^{
    work->cancel.store(true);[coordinator cancel];
    if(background!=UIBackgroundTaskInvalid){[UIApplication.sharedApplication endBackgroundTask:background];background=UIBackgroundTaskInvalid;}
  }];
  dispatch_async(dispatch_get_global_queue(QOS_CLASS_UTILITY,0),^{@autoreleasepool{
    BOOL scoped=[source startAccessingSecurityScopedResource];
    NSError* error=nil;
    __block refrozen::ios::GameTransactionResult result;__block BOOL ran=NO;__block NSString* archiveFailure=nil;
    [coordinator coordinateReadingItemAtURL:source options:NSFileCoordinatorReadingWithoutChanges error:&error byAccessor:^(NSURL* readable){
      ran=YES;
      NSURL* root=readable;
      if([readable.pathExtension.lowercaseString isEqualToString:@"zip"]){
        NSURL* extracted=[self.staging URLByAppendingPathComponent:[@"unzip-" stringByAppendingString:NSUUID.UUID.UUIDString]];
        auto archive=refrozen::ios::ExtractGameZip(readable.fileSystemRepresentation,extracted.fileSystemRepresentation,UINT64_C(32)*1024*1024*1024,[work](uint64_t bytes){work->copied.store(bytes);return !work->cancel.load();},true);
        if(!archive){archiveFailure=[NSString stringWithFormat:L(@"ZIP 无法导入：%@。请选择普通 ZIP32 格式的完整副本。",@"ZIP rejected: %@. Choose a complete copy in standard ZIP32 format."),@(archive.error.c_str())];fprintf(stderr,"ios-launcher: ZIP rejected: %s\n",archive.error.c_str());result.error=work->cancel.load()?refrozen::ios::GameTransactionError::Cancelled:refrozen::ios::GameTransactionError::Prepare;result.systemError=EINVAL;return;}
        root=extracted;
        for(int depth=0;depth<4;++depth){NSArray<NSURL*>* entries=[NSFileManager.defaultManager contentsOfDirectoryAtURL:root includingPropertiesForKeys:nil options:NSDirectoryEnumerationSkipsHiddenFiles error:nil];NSMutableArray<NSURL*>* meaningful=[NSMutableArray array];for(NSURL* entry in entries)if(![entry.lastPathComponent isEqualToString:@"__MACOSX"])[meaningful addObject:entry];if(meaningful.count!=1)break;NSNumber* dir=nil;[meaningful.firstObject getResourceValue:&dir forKey:NSURLIsDirectoryKey error:nil];if(!dir.boolValue)break;root=meaningful.firstObject;}
      }
      result=refrozen::ios::ImportGameData(root.fileSystemRepresentation,self.staging.fileSystemRepresentation,candidate.UTF8String,self.documents.fileSystemRepresentation,self->_hashes,
        UINT64_C(32)*1024*1024*1024,UINT64_C(512)*1024*1024,[work](uint64_t bytes){work->copied.store(bytes);return !work->cancel.load();});
    }];
    if(scoped)[source stopAccessingSecurityScopedResource];
    CFRunLoopPerformBlock(CFRunLoopGetMain(),kCFRunLoopDefaultMode,^{
      if(background!=UIBackgroundTaskInvalid)[UIApplication.sharedApplication endBackgroundTask:background];
      [self.timer invalidate];self.timer=nil;self.activeCoordinator=nil;self.busy=NO;self.zip.enabled=YES;self.network.enabled=YES;self.inbox.enabled=YES;self.choose.enabled=YES;self.recover.enabled=YES;self.cancel.enabled=NO;self.cancel.hidden=YES;
      if(ran&&result){
        NSMutableArray* maps=[NSMutableArray array];
        for(const auto& map:result.maps.files){
          NSString* path=[[NSString alloc] initWithBytes:map.path.data() length:map.path.size() encoding:NSUTF8StringEncoding];
          [maps addObject:@{@"path":path?:@"<invalid UTF-8 path>",@"sha256":@(map.sha256.c_str())}];
        }
        NSDictionary* receipt=@{@"candidate":candidate,@"previous_retained":@(result.activation.previousRetained),@"maps":maps,@"copied_bytes":@(result.preparation.copied+result.maps.copied),@"date":NSDate.date.description};
        NSData* receiptData=[NSJSONSerialization dataWithJSONObject:receipt options:NSJSONWritingPrettyPrinted error:nil];
        BOOL receiptSaved=[receiptData writeToURL:[self.staging URLByAppendingPathComponent:[candidate stringByAppendingString:@".json"]] options:NSDataWritingAtomic error:nil];
        fprintf(stderr,"ios-import: receipt-saved=%d\n",receiptSaved);
        self.start.enabled=YES;self.detail.text=L(@"游戏数据已验证并启用。旧目录已保留；可以开始游戏。",@"Game data was verified and activated. Previous data was retained. You can start the game.");
        self.progressText.text=[NSString stringWithFormat:L(@"已导入 %lu 张地图。%@",@"Imported %lu maps. %@"),(unsigned long)result.maps.files.size(),result.activation.previousRetained?L(@"旧数据可从恢复入口选择。",@"Previous data is available in recovery."):L(@"首次导入完成。",@"First import complete.")];
      }else{
        self.start.enabled=previouslyUsable;
        self.detail.text=archiveFailure?: (ran?ImportFailure(result):L(@"无法访问所选文件夹，请重新授权或选择本机完整副本。",@"Cannot access the selected folder. Choose it again or select a complete local copy."));
        if(previouslyUsable)self.detail.text=[self.detail.text stringByAppendingString:L(@"\n仍可开始使用此前验证的数据。",@"\nYou can still start with previously verified data.")];
        self.progressText.text=L(@"未完成的私有副本已保留；重试使用新目录。",@"Incomplete private copy retained; retry uses a new folder.");
      }
      self.mapsImport.enabled=YES;self.campaignsImport.enabled=YES;[self refreshHome];
      fprintf(stderr,"ios-import: coordinated=%d success=%d stage=%d errno=%d maps=%zu previous=%d\n",ran,ran&&bool(result),static_cast<int>(result.error),result.systemError,result.maps.files.size(),result.activation.previousRetained);
      (void)error;
    });
    CFRunLoopWakeUp(CFRunLoopGetMain());
  }});
}
@end
bool RFPresentGameImport(NSURL* documents,NSURL* support,
    const std::map<std::string,std::string>& hashes,NSString* reason,bool activeDataVerified){
  fprintf(stderr,"ios-launcher: entering main=%d verified=%d\n",NSThread.isMainThread,activeDataVerified);
  if(!NSThread.isMainThread)return false;
  RFGameImportController* controller=[[RFGameImportController alloc] initWithDocuments:documents support:support hashes:hashes reason:reason verified:activeDataVerified];
  UIWindowScene* scene=nil;
  for(UIScene* candidate in UIApplication.sharedApplication.connectedScenes){
    if(![candidate isKindOfClass:UIWindowScene.class])continue;
    if(candidate.activationState==UISceneActivationStateForegroundActive){scene=(UIWindowScene*)candidate;break;}
    // SDL_main runs during activation: the application scene can still be
    // foreground-inactive. Bind it now instead of creating an orphan window.
    if(candidate.activationState==UISceneActivationStateForegroundInactive)scene=(UIWindowScene*)candidate;
  }
  fprintf(stderr,"ios-launcher: scenes=%s selected=%s\n",UIApplication.sharedApplication.connectedScenes.description.UTF8String,scene.description.UTF8String);
  UIWindow* window=scene?[[UIWindow alloc] initWithWindowScene:scene]:[[UIWindow alloc] initWithFrame:UIScreen.mainScreen.bounds];window.windowLevel=UIWindowLevelNormal+1;window.rootViewController=controller;[window makeKeyAndVisible];
  fprintf(stderr,"ios-launcher: window=%s hidden=%d key=%d scene=%s bounds=%s\n",window.description.UTF8String,window.hidden,window.keyWindow,window.windowScene.description.UTF8String,NSStringFromCGRect(window.bounds).UTF8String);
  // SDL bootstrap already runs on UIKit's main thread. Keep it there: pump the
  // native run loop during pre-start recovery, then return to synchronous guest.
  while(!controller.accepted){@autoreleasepool{[NSRunLoop.currentRunLoop runMode:NSDefaultRunLoopMode beforeDate:[NSDate dateWithTimeIntervalSinceNow:.05]];}}
  window.hidden=YES;window.rootViewController=nil;return true;
}
