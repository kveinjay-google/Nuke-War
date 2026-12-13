// Included inside RFGameImportController's implementation. Keeps presentation
// separate from the existing import transaction and worker lifetime.
- (void)pin:(UIView*)child inside:(UIView*)parent inset:(CGFloat)inset {
  child.translatesAutoresizingMaskIntoConstraints=NO;[parent addSubview:child];
  [NSLayoutConstraint activateConstraints:@[[child.leadingAnchor constraintEqualToAnchor:parent.leadingAnchor constant:inset],[child.trailingAnchor constraintEqualToAnchor:parent.trailingAnchor constant:-inset],[child.topAnchor constraintEqualToAnchor:parent.topAnchor constant:inset],[child.bottomAnchor constraintEqualToAnchor:parent.bottomAnchor constant:-inset]]];
}
- (UILabel*)copyLabel:(NSString*)text heading:(BOOL)heading {
  UILabel* label=[UILabel new];label.text=text;label.numberOfLines=0;
  label.font=heading?[UIFont boldSystemFontOfSize:23]:[UIFont systemFontOfSize:17];
  label.textColor=heading?[UIColor colorWithRed:.94 green:.87 blue:.66 alpha:1]:[UIColor colorWithRed:.84 green:.89 blue:.94 alpha:1];
  return label;
}
- (UIStackView*)readingStack:(UIView*)page title:(NSString*)title {
  UIScrollView* scroll=[UIScrollView new];scroll.alwaysBounceVertical=YES;[self pin:scroll inside:page inset:0];
  UIStackView* stack=[UIStackView new];stack.axis=UILayoutConstraintAxisVertical;stack.spacing=20;stack.translatesAutoresizingMaskIntoConstraints=NO;[scroll addSubview:stack];
  NSLayoutConstraint* width=[stack.widthAnchor constraintEqualToAnchor:scroll.frameLayoutGuide.widthAnchor constant:-48];width.priority=750;
  [NSLayoutConstraint activateConstraints:@[[stack.topAnchor constraintEqualToAnchor:scroll.contentLayoutGuide.topAnchor constant:24],[stack.bottomAnchor constraintEqualToAnchor:scroll.contentLayoutGuide.bottomAnchor constant:-32],[stack.centerXAnchor constraintEqualToAnchor:scroll.frameLayoutGuide.centerXAnchor],[stack.leadingAnchor constraintGreaterThanOrEqualToAnchor:scroll.contentLayoutGuide.leadingAnchor constant:24],[stack.trailingAnchor constraintLessThanOrEqualToAnchor:scroll.contentLayoutGuide.trailingAnchor constant:-24],width,[stack.widthAnchor constraintLessThanOrEqualToConstant:920]]];
  [stack addArrangedSubview:[self copyLabel:title heading:YES]];return stack;
}
- (void)addSection:(NSString*)title text:(NSString*)text to:(UIStackView*)stack {
  UIStackView* section=[[UIStackView alloc] initWithArrangedSubviews:@[[self copyLabel:title heading:YES],[self copyLabel:text heading:NO]]];section.axis=UILayoutConstraintAxisVertical;section.spacing=8;[stack addArrangedSubview:section];
}
- (void)viewDidLoad {
  [super viewDidLoad];self.view.backgroundColor=[UIColor colorWithRed:.035 green:.065 blue:.10 alpha:1];
  UIImageView* art=[[UIImageView alloc] initWithImage:[UIImage imageNamed:@"frozen-citadel.png"]];art.contentMode=UIViewContentModeScaleAspectFill;art.clipsToBounds=YES;[self pin:art inside:self.view inset:0];
  UIView* shade=[UIView new];shade.backgroundColor=[UIColor colorWithRed:.015 green:.035 blue:.065 alpha:.30];[self pin:shade inside:self.view inset:0];
  self.pageHost=[UIView new];self.pageHost.translatesAutoresizingMaskIntoConstraints=NO;[self.view addSubview:self.pageHost];
  UIStackView* bar=[UIStackView new];bar.axis=UILayoutConstraintAxisHorizontal;bar.spacing=4;bar.distribution=UIStackViewDistributionFillEqually;bar.translatesAutoresizingMaskIntoConstraints=NO;bar.backgroundColor=[UIColor colorWithRed:.025 green:.055 blue:.09 alpha:.94];bar.layer.cornerRadius=12;[self.view addSubview:bar];
  NSArray* titles=@[L(@"首页",@"Home"),L(@"资源管理",@"Resources"),L(@"帮助",@"Help"),L(@"关于我们",@"About"),L(@"许可证",@"Licenses"),L(@"设置",@"Settings")];
  NSArray* symbols=@[@"house",@"externaldrive",@"questionmark.circle",@"info.circle",@"doc.text",@"gearshape"];
  NSMutableArray* nav=[NSMutableArray array];
  const BOOL phone=UIDevice.currentDevice.userInterfaceIdiom==UIUserInterfaceIdiomPhone;
  __weak RFGameImportController* weakOwner=self;
  for(NSInteger i=0;i<titles.count;i++){
    UIButton* button=[self button:titles[i] action:NULL];button.tag=920+i;button.accessibilityIdentifier=[NSString stringWithFormat:@"launcher.nav.%ld",(long)i];
    UIButtonConfiguration* config=button.configuration;config.image=[UIImage systemImageNamed:symbols[i]];config.imagePadding=6;config.imagePlacement=phone?NSDirectionalRectEdgeTop:NSDirectionalRectEdgeLeading;config.contentInsets=NSDirectionalEdgeInsetsMake(8,4,8,4);
    config.titleTextAttributesTransformer=^NSDictionary*(NSDictionary* attrs){NSMutableDictionary* a=[attrs mutableCopy];a[NSFontAttributeName]=[UIFont systemFontOfSize:phone?12:16 weight:UIFontWeightSemibold];return a;};button.configuration=config;
    [button addAction:[UIAction actionWithHandler:^(UIAction* action){UIButton* sender=(UIButton*)action.sender;[weakOwner showPage:sender.tag-920];}] forControlEvents:UIControlEventTouchUpInside];[bar addArrangedSubview:button];[nav addObject:button];
  }self.navigation=nav;
  [NSLayoutConstraint activateConstraints:@[[bar.leadingAnchor constraintEqualToAnchor:self.view.safeAreaLayoutGuide.leadingAnchor constant:16],[bar.trailingAnchor constraintEqualToAnchor:self.view.safeAreaLayoutGuide.trailingAnchor constant:-16],[bar.bottomAnchor constraintEqualToAnchor:self.view.safeAreaLayoutGuide.bottomAnchor constant:-8],[bar.heightAnchor constraintEqualToConstant:phone?64:58],[self.pageHost.leadingAnchor constraintEqualToAnchor:self.view.safeAreaLayoutGuide.leadingAnchor],[self.pageHost.trailingAnchor constraintEqualToAnchor:self.view.safeAreaLayoutGuide.trailingAnchor],[self.pageHost.topAnchor constraintEqualToAnchor:self.view.safeAreaLayoutGuide.topAnchor],[self.pageHost.bottomAnchor constraintEqualToAnchor:bar.topAnchor constant:-12]]];
  self.informationPages=[NSMutableDictionary dictionary];
  self.resourcesPage=[self makeResourcesPage];
  self.homePage=[UIView new];
  UILabel* title=[self copyLabel:@"Nuke War" heading:YES];title.font=[UIFont fontWithName:@"Palatino-Bold" size:phone?46:68]?:[UIFont boldSystemFontOfSize:phone?46:68];title.adjustsFontSizeToFitWidth=YES;title.minimumScaleFactor=.75;
  self.homePrimary=[self button:@"" action:@selector(homeAction)];self.homePrimary.tag=910;self.homePrimary.accessibilityIdentifier=@"launcher.primary";
  UIButtonConfiguration* primary=self.homePrimary.configuration;primary.baseBackgroundColor=[UIColor colorWithRed:.40 green:.30 blue:.14 alpha:.97];primary.contentInsets=NSDirectionalEdgeInsetsMake(18,24,18,24);self.homePrimary.configuration=primary;self.homePrimary.layer.borderWidth=1;self.homePrimary.layer.borderColor=[UIColor colorWithRed:.75 green:.63 blue:.35 alpha:1].CGColor;self.homePrimary.layer.cornerRadius=10;
  UIStackView* hero=[[UIStackView alloc] initWithArrangedSubviews:@[title,self.homePrimary]];hero.axis=UILayoutConstraintAxisVertical;hero.spacing=phone?14:24;hero.translatesAutoresizingMaskIntoConstraints=NO;[self.homePage addSubview:hero];
  NSLayoutConstraint* heroWidth=[hero.widthAnchor constraintEqualToConstant:phone?360:520];heroWidth.priority=750;
  [NSLayoutConstraint activateConstraints:@[[hero.leadingAnchor constraintEqualToAnchor:self.homePage.leadingAnchor constant:phone?28:64],[hero.centerYAnchor constraintEqualToAnchor:self.homePage.centerYAnchor],heroWidth,[hero.trailingAnchor constraintLessThanOrEqualToAnchor:self.homePage.trailingAnchor constant:-28],[hero.topAnchor constraintGreaterThanOrEqualToAnchor:self.homePage.topAnchor constant:8],[hero.bottomAnchor constraintLessThanOrEqualToAnchor:self.homePage.bottomAnchor constant:-8],[self.homePrimary.heightAnchor constraintGreaterThanOrEqualToConstant:54]]];
  [self refreshHome];[self showPage:0];
}
- (void)buildLaunchSettings:(UIView*)page {
  UIStackView* stack=[self readingStack:page title:L(@"设置",@"Settings")];
  [stack addArrangedSubview:[self copyLabel:L(@"游戏分辨率",@"Game resolution") heading:NO]];
  self.resolutionSelection=refrozen::ios::graphics::pending(NSUserDefaults.standardUserDefaults);
  NSMutableArray<UIButton*>* choices=[NSMutableArray array];
  const NSInteger columns=UIDevice.currentDevice.userInterfaceIdiom==UIUserInterfaceIdiomPhone?2:3;
  UIStackView* row=nil;
  NSInteger index=0;
  __weak RFGameImportController* owner=self;
  for(int percent:{0,100,90,80,70,60,50}){
    if(percent==0||index%columns==0){
      row=[UIStackView new];row.axis=UILayoutConstraintAxisHorizontal;
      row.distribution=UIStackViewDistributionFillEqually;row.spacing=12;
      [stack addArrangedSubview:row];
    }
    UIButton* choice=[self button:@"" action:NULL];choice.tag=percent;
    choice.accessibilityIdentifier=[NSString stringWithFormat:@"launcher.resolution.%d",percent];
    [choice.heightAnchor constraintGreaterThanOrEqualToConstant:56].active=YES;
    [choice addAction:[UIAction actionWithHandler:^(__unused UIAction* action){
      RFGameImportController* controller=owner;if(!controller)return;
      controller.resolutionSelection=percent;[controller updateLaunchResolution];
    }] forControlEvents:UIControlEventTouchUpInside];
    [row addArrangedSubview:choice];[choices addObject:choice];
    if(percent==0)row=nil;else ++index;
  }
  self.resolutionChoices=choices;
  self.resolutionApply=[self button:L(@"应用",@"Apply") action:@selector(applyLaunchResolution)];
  self.resolutionApply.accessibilityIdentifier=@"launcher.resolution.apply";
  [stack addArrangedSubview:self.resolutionApply];
  [self updateLaunchResolution];
  UISwitch* groups=[UISwitch new];
  NSString* groupTitle=L(@"编组增强 · 24 个单位",@"Enhanced groups · 24 units");
  groups.accessibilityLabel=groupTitle;groups.accessibilityIdentifier=@"launcher.enhancedGroups";
  groups.on=[NSUserDefaults.standardUserDefaults boolForKey:@"NukeWarEnhancedGroups"];
  [groups addTarget:self action:@selector(launcherGroupsChanged:) forControlEvents:UIControlEventValueChanged];
  UILabel* groupLabel=[UILabel new];groupLabel.text=groupTitle;groupLabel.textColor=UIColor.whiteColor;
  groupLabel.font=[UIFont preferredFontForTextStyle:UIFontTextStyleSubheadline];groupLabel.numberOfLines=2;
  UIStackView* groupRow=[[UIStackView alloc] initWithArrangedSubviews:@[groupLabel,groups]];
  groupRow.alignment=UIStackViewAlignmentCenter;groupRow.spacing=12;
  [stack addArrangedSubview:groupRow];
  [stack addArrangedSubview:[self copyLabel:L(@"连接与诊断",@"Connection & diagnostics") heading:YES]];
  UIButton* lan=[self button:L(@"局域网连接设置",@"LAN connection settings") action:@selector(showLanSettings)];
  lan.tag=940;lan.accessibilityIdentifier=@"launcher.lan";
  self.diagnostics=[self button:L(@"导出诊断日志",@"Export diagnostic logs") action:@selector(exportDiagnostics)];
  self.diagnostics.accessibilityIdentifier=@"launcher.export.diagnostics";
  UIStackView* tools=[[UIStackView alloc] initWithArrangedSubviews:@[lan,self.diagnostics]];tools.axis=UILayoutConstraintAxisHorizontal;tools.spacing=12;tools.distribution=UIStackViewDistributionFillEqually;
  [stack addArrangedSubview:tools];
}
- (void)updateLaunchResolution {
  using namespace refrozen::ios;
  NSUserDefaults* defaults=NSUserDefaults.standardUserDefaults;
  UIScreen* screen=self.view.window.screen?:UIScreen.mainScreen;
  CGSize bounds=self.view.bounds.size;
  auto native=landscapeDisplay(lround(bounds.width*screen.nativeScale),lround(bounds.height*screen.nativeScale));
  for(UIButton* button in self.resolutionChoices){
    int percent=int(button.tag);
    auto size=graphics::scaled(native,percent);
    NSString* title=percent?[NSString stringWithFormat:@"%d%% · %d × %d",percent,size.width,size.height]:L(@"沿用游戏设置",@"Use saved game resolution");
    button.selected=self.resolutionSelection==percent;
    button.accessibilityTraits=UIAccessibilityTraitButton|(button.selected?UIAccessibilityTraitSelected:0);
    UIButtonConfiguration* config=button.configuration;config.title=title;
    config.image=button.selected?[UIImage systemImageNamed:@"checkmark.circle.fill"]:nil;config.imagePadding=8;
    config.baseBackgroundColor=button.selected?[UIColor colorWithRed:.35 green:.28 blue:.14 alpha:1]:[UIColor colorWithRed:.13 green:.22 blue:.32 alpha:1];
    config.contentInsets=NSDirectionalEdgeInsetsMake(14,10,14,10);
    config.titleTextAttributesTransformer=^NSDictionary*(NSDictionary* attrs){NSMutableDictionary* a=[attrs mutableCopy];a[NSFontAttributeName]=[UIFont systemFontOfSize:16 weight:UIFontWeightSemibold];return a;};
    button.configuration=config;
  }
  self.resolutionApply.enabled=self.resolutionSelection!=graphics::pending(defaults);
}
- (void)applyLaunchResolution {
  using namespace refrozen::ios;
  NSUserDefaults* defaults=NSUserDefaults.standardUserDefaults;
  if(self.resolutionSelection)graphics::select(defaults,int(self.resolutionSelection));else graphics::cancel(defaults);
  [self updateLaunchResolution];
}
- (void)launcherGroupsChanged:(UISwitch*)sender {
  [NSUserDefaults.standardUserDefaults setBool:sender.on forKey:@"NukeWarEnhancedGroups"];
}
- (void)refreshHome {
  if(!self.homePrimary)return;
  UIButtonConfiguration* config=self.homePrimary.configuration;
  config.title=self.busy?L(@"查看导入进度",@"View import progress"):(self.start.enabled?L(@"开始游戏",@"Start game"):L(@"导入资源",@"Import resources"));
  config.image=[UIImage systemImageNamed:(!self.busy&&self.start.enabled)?@"play.fill":@"folder.badge.plus"];config.imagePadding=12;self.homePrimary.configuration=config;
}
- (void)homeAction {
  if(!self.busy&&self.start.enabled)[self startGame];else [self showPage:1];
}
- (void)showPage:(NSInteger)page {
  if(page<0||page>=self.navigation.count)return;
  for(UIView* child in self.pageHost.subviews)[child removeFromSuperview];
  self.currentPage=page;[self refreshHome];
  UIView* content=nil;
  if(page==0)content=self.homePage;
  else if(page==1)content=self.resourcesPage;
  else{content=page==5?nil:self.informationPages[@(page)];
    if(!content){content=[UIView new];content.backgroundColor=[UIColor colorWithRed:.025 green:.055 blue:.09 alpha:.94];content.layer.cornerRadius=16;
      if(page==2)[self buildHelp:content];else if(page==3)[self buildAbout:content];else if(page==4)[self buildLicenses:content];else [self buildLaunchSettings:content];
      self.informationPages[@(page)]=content;
    }
  }
  if(page==2)[self.gestureHelp refreshWithEnglish:![NSLocale.preferredLanguages.firstObject hasPrefix:@"zh"]];
  content.accessibilityIdentifier=[NSString stringWithFormat:@"launcher.page.%ld",(long)page];[self pin:content inside:self.pageHost inset:0];
  for(NSInteger i=0;i<self.navigation.count;i++){UIButton* button=self.navigation[i];button.selected=i==page;UIButtonConfiguration* c=button.configuration;c.baseBackgroundColor=i==page?[UIColor colorWithRed:.30 green:.26 blue:.15 alpha:1]:UIColor.clearColor;button.configuration=c;button.accessibilityTraits=UIAccessibilityTraitButton|(i==page?UIAccessibilityTraitSelected:0);}
}
- (void)showImportHelp {
  [self showPage:2];self.helpTabs.selectedSegmentIndex=1;self.gestureHelp.hidden=YES;self.importHelp.hidden=NO;
  [(UIScrollView*)self.importHelp.subviews.firstObject setContentOffset:CGPointZero animated:NO];
}
- (void)buildHelp:(UIView*)page {
  UISegmentedControl* tabs=[[UISegmentedControl alloc] initWithItems:@[L(@"触控教程",@"Touch controls"),L(@"导入指南",@"Import guide")]];
  self.helpTabs=tabs;tabs.accessibilityIdentifier=@"launcher.help.tabs";tabs.selectedSegmentIndex=0;
  tabs.selectedSegmentTintColor=[UIColor colorWithRed:.30 green:.26 blue:.15 alpha:1];
  [tabs setTitleTextAttributes:@{NSForegroundColorAttributeName:[UIColor colorWithRed:.94 green:.87 blue:.66 alpha:1],NSFontAttributeName:[UIFont systemFontOfSize:16 weight:UIFontWeightSemibold]} forState:UIControlStateNormal];
  tabs.translatesAutoresizingMaskIntoConstraints=NO;[page addSubview:tabs];
  UIView* host=[UIView new];host.translatesAutoresizingMaskIntoConstraints=NO;[page addSubview:host];
  [NSLayoutConstraint activateConstraints:@[[tabs.topAnchor constraintEqualToAnchor:page.topAnchor constant:8],[tabs.centerXAnchor constraintEqualToAnchor:page.centerXAnchor],[tabs.leadingAnchor constraintGreaterThanOrEqualToAnchor:page.leadingAnchor constant:16],[tabs.trailingAnchor constraintLessThanOrEqualToAnchor:page.trailingAnchor constant:-16],[tabs.widthAnchor constraintLessThanOrEqualToConstant:520],[tabs.heightAnchor constraintEqualToConstant:36],[host.topAnchor constraintEqualToAnchor:tabs.bottomAnchor constant:8],[host.leadingAnchor constraintEqualToAnchor:page.leadingAnchor],[host.trailingAnchor constraintEqualToAnchor:page.trailingAnchor],[host.bottomAnchor constraintEqualToAnchor:page.bottomAnchor]]];
  self.gestureHelp=[[RFGestureHelpView alloc] initWithEnglish:![NSLocale.preferredLanguages.firstObject hasPrefix:@"zh"]];
  self.importHelp=[UIView new];self.importHelp.accessibilityIdentifier=@"launcher.help.import";
  [self buildImportHelp:self.importHelp];
  [self pin:self.gestureHelp inside:host inset:0];[self pin:self.importHelp inside:host inset:0];self.importHelp.hidden=YES;
  __weak RFGameImportController* weakOwner=self;
  [tabs addAction:[UIAction actionWithHandler:^(UIAction* action){
    RFGameImportController* owner=weakOwner;if(!owner)return;
    BOOL importing=((UISegmentedControl*)action.sender).selectedSegmentIndex==1;
    owner.gestureHelp.hidden=importing;owner.importHelp.hidden=!importing;
    if(!importing)[owner.gestureHelp refreshWithEnglish:![NSLocale.preferredLanguages.firstObject hasPrefix:@"zh"]];
  }] forControlEvents:UIControlEventValueChanged];
}
- (void)buildImportHelp:(UIView*)page {
  UIStackView* s=[self readingStack:page title:L(@"导入指南",@"Import guide")];
  [self addSection:L(@"入口速查",@"Find the right entry") text:L(@"首页：开始游戏或前往导入资源。资源管理：文件夹与 ZIP 用于完整游戏；电脑网页传输用于无线发送游戏、地图或战役；Files / Finder 用于查找已复制到 App 文稿中的完整游戏；地图与战役各自有独立导入入口；恢复保留的目录用于重新启用旧游戏副本。设置：调整启动分辨率、编组增强、局域网连接及导出诊断日志。右上角问号直达本指南。",@"Home: start the game or open resource import. Resources: folder and ZIP entries import the complete game; web transfer receives game resources, maps or campaigns wirelessly; Files / Finder locates complete game copies already in App Documents. Separate map and campaign entries import add-on content. Recover retained folder revalidates an old game copy. Settings contains launch resolution, enhanced groups, LAN connection and diagnostic export. The Resources question mark opens this guide.") to:s];
  [self addSection:L(@"1 · 准备完整副本",@"1 · Prepare your complete copy") text:L(@"使用你合法拥有的《混乱之治》与《冰封王座》TFT 1.26a 完整安装目录。根目录应包含 war3.exe、game.dll、MPQ 和 redist 等文件。核心文件必须与此 App 编译时的版本及哈希匹配；单独一张地图、安装器 EXE、光盘镜像或其他版本不能启动。保留原版的合法 Key 数据；请勿在日志或截图中公开。",@"Use your legally owned, fully installed Reign of Chaos and The Frozen Throne TFT 1.26a folder. Its root contains war3.exe, game.dll, MPQs and redist files. Core files must match this App's compiled version and hashes. A map alone, installer EXE, disc image or another game version cannot start. Retain legitimate original key data; never expose it in logs or screenshots.") to:s];
  [self addSection:L(@"2 · 文件夹 / ZIP 导入",@"2 · Folder / ZIP import") text:L(@"进入“资源管理”，点“选择游戏文件夹”，在系统“文件”选择器中选择完整安装根目录；也可点“导入 ZIP 压缩包”，选择由完整目录打包的 ZIP。支持普通或 deflate ZIP；不支持加密、分卷及 ZIP64。可以保留外层文件夹（最多四层）。ZIP 解压及副本校验需要额外空间，请按资源页提示预留；不要只压缩 MPQ。",@"Open Resources → Choose game folder and select the complete installation root in the system Files picker. Or choose Import ZIP archive and select a ZIP of that complete folder. Stored/deflate ZIP is supported; encrypted, split and ZIP64 archives are not. Up to four outer folders can be unwrapped. Extraction and validation need additional free space; follow Resources messages. Do not zip only the MPQs.") to:s];
  [self addSection:L(@"3 · iCloud / 外接存储 / SMB",@"3 · iCloud / external drive / SMB") text:L(@"先在“文件”App 中确认目录可读。iCloud 文件请先下载到本机；接好外置磁盘。SMB 可在“文件 → … → 连接服务器”中添加，再从资源管理的系统选择器进入对应位置。需要时允许系统访问；导入期间保持来源可用。遇到提供商错误，可先复制到“我的 iPad / iPhone”再导入。",@"Confirm the folder is readable in Files first. Download iCloud files locally and connect external storage. Add SMB through Files → … → Connect to Server, then select that location from Resources. Grant system access when requested and keep the source available during import. For provider errors, copy to On My iPad / iPhone before importing.") to:s];
  [self addSection:L(@"4 · USB / Finder 文件共享",@"4 · USB / Finder File Sharing") text:L(@"连接并信任 Mac，在 Finder 选择设备 → 文件 → Nuke War，拖入完整游戏目录或 ZIP；也可在“文件 → 我的设备 → Nuke War”放入。等待复制完成，再点资源管理中的“Files / Finder 导入”，从检测到的项目中选择；未列出时使用“浏览文件夹 / 浏览 ZIP”。",@"Connect and trust your Mac. In Finder select the device → Files → Nuke War, then drag in your complete game folder or ZIP. You can also place it in Files → On My Device → Nuke War. Wait for copying to finish, then choose Files / Finder import in Resources and select a detected item; use Browse folders / Browse ZIP if it is not listed.") to:s];
  [self addSection:L(@"5 · 电脑浏览器无线传输",@"5 · Wireless transfer from a computer") text:L(@"设备与电脑连接同一可信 Wi-Fi。在资源管理点“电脑网页传输”，允许本地网络访问；在电脑浏览器输入页面显示的完整 http 地址（含随机路径），在网页选择“游戏资源”“地图”或“战役”，再选文件上传。游戏资源只接受完整 ZIP；地图接受 .w3m / .w3x / ZIP；战役接受 .w3n / ZIP，ZIP 类型由你选择的导入类型决定。地图与战役须先完成游戏资源导入。每次传一个文件，成功接收后自动关闭传输服务并在设备执行对应校验导入；网页的“已接收”不是导入成功，请查看设备结果。再次上传需重新开启网页传输。不要关闭设备上的 App。传输为未加密的局域网 HTTP，不要在公共网络使用或转发地址。点“关闭网页传输”或将 App 切后台会关闭服务；网络中断后重新开启再试。",@"Connect the device and computer to the same trusted Wi-Fi. In Resources choose Transfer from computer and allow Local Network access. Enter the full displayed http URL (including its random path) in the computer browser and choose Game resources, Maps or Campaigns. Game resources accept a complete ZIP; maps accept .w3m / .w3x / ZIP; campaigns accept .w3n / ZIP. Select the appropriate type for ZIP packs. Import game resources before maps or campaigns. One file per session: reception closes the service and starts the corresponding on-device validation. Received does not mean imported: check the device result. Reopen web transfer for another upload. Keep this App in the foreground. Transfer uses unencrypted local HTTP; avoid public networks and do not share the URL. Stop web transfer or backgrounding the App stops the server. Restart transfer after a network interruption.") to:s];
  [self addSection:L(@"6 · 校验、开始与故障恢复",@"6 · Validate, start and recover") text:L(@"导入复制到私有目录，核心文件校验通过后才切换启用；Maps 下的 w3m / w3x 地图也会导入。完成后返回首页点“开始游戏”。失败或取消不会替换此前可用数据；可在资源管理查看原因并重试。旧目录可通过“恢复保留的目录”选择并重新校验。请勿手动删除 Game、存档或保留目录。版本不匹配请换为与构建一致的完整副本；空间不足请先释放空间，再重新导入。此版本不会在设备上编译任意游戏版本。",@"Import copies into a private directory; activation occurs only after core validation. Maps under Maps in w3m / w3x format are included. When complete, return Home → Start game. Failure or cancellation does not replace previously usable data; inspect Resources and retry. Recover retained folder lets you select and revalidate an earlier directory. Do not manually delete Game, saves or retained folders. For a mismatch, use the complete copy matching this build. For insufficient space, free storage before retrying. This version cannot compile arbitrary game versions on the device.") to:s];
  [self addSection:L(@"导入自定义战役",@"Import custom campaigns") text:L(@"先导入游戏资源，再打开资源管理 → 导入自定义战役 / 战役 ZIP，选择兼容 1.26a 的 .w3n 文件或 ZIP。仅提取战役文件，已有战役与存档不会覆盖。导入后开始游戏，在单人游戏 → 自定义战役中选择。需要新版引擎或 Lua 的战役不保证兼容；导入校验通过不代表所有章节均可游玩。",@"Import game resources first, then use Resources → Import custom campaign / campaign ZIP. Choose a 1.26a-compatible .w3n or ZIP. Only campaign files are extracted; existing campaigns and saves are retained. Start the game and select Single Player → Custom Campaign. Campaigns requiring newer engines or Lua may not work. Import validation does not certify every chapter as playable.") to:s];
  [self addSection:L(@"单独导入地图",@"Import maps separately") text:L(@"先完成游戏资源导入，再打开资源管理 → 导入地图 / 地图 ZIP。可从文件、iCloud、外置磁盘或 SMB 选择一张 .w3m / .w3x，或包含多张地图的 ZIP（单次最多 512 张、解压后合计 2 GiB）。ZIP 内其他文件不会导入。启动器会在设备上检查地图格式，可无损移除的空 MPQ 包装会自动整理。检测到明确不兼容的格式时会说明原因。通过后直接加入 Maps/Download，同名文件不会覆盖原地图；目前任一地图校验失败会中止本批次，尚不支持跳过坏图继续导入；失败或取消保留已有地图与存档。开始游戏后在单人游戏 → 自定义游戏 → Download 中选择地图。",@"Import game resources first, then open Resources → Import map / map ZIP. Choose one .w3m / .w3x or a ZIP of maps from Files, iCloud, an external drive or SMB (up to 512 maps and 2 GiB expanded per import). Other ZIP files are skipped. The launcher checks formats on your device, removes empty MPQ wrappers when it can preserve all map data, and explains known incompatibilities. It adds maps directly to Maps/Download without replacing existing maps. Currently one invalid map stops the entire batch; skipping failed maps is not yet supported. Failure or cancellation retains maps and saves. Find your maps in Single Player → Custom Game → Download.") to:s];
  [self addSection:L(@"局域网连接（测试中）",@"LAN connection (testing)") text:L(@"双方使用匹配的 1.26a 并连接同一局域网，允许系统本地网络权限与防火墙访问。在设置 → 局域网连接设置填写主机 IPv4 地址（多个用逗号分隔），保存并重新开始游戏，再进入原版局域网界面。房主也可填写加入者地址。留空恢复原版广播；当前签名未启用广播权限，不能保证自动发现。房间发现、加入和同步游戏需分别验证。",@"Use matching 1.26a versions on the same LAN and allow Local Network/firewall access. In Settings → LAN connection settings, enter the host IPv4 address (comma-separated for several peers), save and restart the game, then open its Local Area Network screen. The host may also enter joining peers. Empty restores original broadcast; this profile lacks broadcast permission, so automatic discovery is not guaranteed. Discovery, joining and synchronized play require separate validation.") to:s];
  [self addSection:L(@"闪退与诊断日志",@"Crashes and diagnostic logs") text:L(@"遇到闪退后，重新打开 Nuke War → 设置 → 导出诊断日志，选择存储到“文件”或分享。记录包括最近三次启动的游戏输出、鼠标按下／抬起、内存与错误信息；高频日志会轮换，导出内注明截断。请同时说明设备、iOS版本、地图、种族和建筑。若游戏日志不足，可到系统设置 → 隐私与安全性 → 分析与改进 → 分析数据，分享同一时间的 Nuke War／ReFrozenIOS 或 JetsamEvent 报告。",@"After a crash, reopen Nuke War → Settings → Export diagnostic logs, then save to Files or share. The report contains the last three sessions of game output, mouse button edges, memory and errors. High-volume logs rotate with explicit truncation markers. Include your device, iOS version, map, race and building. For native crash details, also share the matching Nuke War / ReFrozenIOS or JetsamEvent report in iOS Settings → Privacy & Security → Analytics & Improvements → Analytics Data.") to:s];
}
- (void)openWebsite { [UIApplication.sharedApplication openURL:[NSURL URLWithString:@"https://nukehour.com"] options:@{} completionHandler:^(BOOL ok){if(!ok)[self linkFailure];}]; }
- (void)openSource { [UIApplication.sharedApplication openURL:[NSURL URLWithString:@"https://github.com/retronative/refrozen"] options:@{} completionHandler:^(BOOL ok){if(!ok)[self linkFailure];}]; }
- (void)linkFailure {
  UIAlertController* alert=[UIAlertController alertControllerWithTitle:L(@"无法打开网页",@"Cannot open website") message:L(@"请检查浏览器设置及网络。官网：https://nukehour.com",@"Check browser settings and your connection. Website: https://nukehour.com") preferredStyle:UIAlertControllerStyleAlert];[alert addAction:[UIAlertAction actionWithTitle:L(@"好",@"OK") style:UIAlertActionStyleDefault handler:nil]];[self presentViewController:alert animated:YES completion:nil];
}
- (void)buildAbout:(UIView*)page {
  UIStackView* s=[self readingStack:page title:L(@"关于我们",@"About")];
  [self addSection:@"Nuke War" text:L(@"Nuke War 是 Nuke Hour 打造的《魔兽争霸 III：冰封王座》iPad 与 iPhone 本地运行项目。我们希望让经典即时战略在触摸屏上也能轻松游玩，提供游戏资源导入、触控操作与便捷启动体验。",@"Nuke War is Nuke Hour’s project bringing Warcraft III: The Frozen Throne to run locally on iPad and iPhone. We aim to make classic real-time strategy comfortable on touchscreens, with game-resource import, touch controls and easy startup.") to:s];
  [self addSection:@"Nuke Hour" text:L(@"我们专注于让经典游戏在现代移动设备上焕发新生，以贴近原作的体验、自然的触控操作和便捷的使用流程，让玩家随时重返熟悉的游戏世界。",@"We bring classic games to modern mobile devices, combining an experience faithful to the originals with natural touch controls and easy access to familiar game worlds.") to:s];
  [self addSection:L(@"游戏特色",@"Game features") text:L(@"在设备本地运行经典即时战略游戏；支持文件夹、ZIP 与局域网资源导入，自动校验游戏版本；提供适合触摸屏的手势操作、可编辑悬浮按键与种族主题，并支持外接键鼠。中英文启动器将资源管理与游戏启动集中呈现。",@"Run classic real-time strategy locally on your device. Import game resources from folders, ZIP archives or a local network with automatic version checks. Play with touchscreen gestures, editable floating controls and race themes, or use an external keyboard and mouse. The bilingual launcher brings resource management and game startup together.") to:s];
  NSString* version=[NSBundle.mainBundle objectForInfoDictionaryKey:@"CFBundleShortVersionString"]?:@"0.1.0";NSString* build=[NSBundle.mainBundle objectForInfoDictionaryKey:@"CFBundleVersion"]?:@"1";
  [s addArrangedSubview:[self copyLabel:[NSString stringWithFormat:L(@"版本 %@（%@） · TFT 1.26a 匹配构建",@"Version %@ (%@) · TFT 1.26a matching build"),version,build] heading:NO]];
  [self addSection:L(@"非官方项目声明",@"Unofficial project") text:L(@"这是非官方爱好者移植，与 Blizzard Entertainment 无隶属、赞助或认可关系。Warcraft、Warcraft III 及 The Frozen Throne 等商标属于各自权利人。请使用你合法拥有的游戏副本；开源许可证不授予原游戏、地图或 Key 的再分发权。当前为个人测试构建，尚未公开发行。",@"This is an unofficial fan-made port, not affiliated with, sponsored or endorsed by Blizzard Entertainment. Warcraft, Warcraft III, The Frozen Throne and other marks belong to their owners. Use your legally obtained game copy; open-source licenses do not grant redistribution rights to the original game, maps or keys. This is a personal test build, not a public release.") to:s];
  [s addArrangedSubview:[self copyLabel:@"https://nukehour.com" heading:NO]];
  UIButton* website=[self button:L(@"访问 Nuke Hour 官网 ↗",@"Visit Nuke Hour website ↗") action:@selector(openWebsite)];website.tag=930;website.accessibilityIdentifier=@"launcher.website";[s addArrangedSubview:website];

}
- (NSArray*)legalCatalog {
  NSURL* url=[NSBundle.mainBundle URLForResource:@"catalog" withExtension:@"json" subdirectory:@"LauncherLegal"];
  NSData* data=url?[NSData dataWithContentsOfURL:url]:nil;id catalog=data?[NSJSONSerialization JSONObjectWithData:data options:0 error:nil]:nil;return [catalog isKindOfClass:NSArray.class]?catalog:@[];
}
- (void)buildLicenses:(UIView*)page {
  UIStackView* s=[self readingStack:page title:L(@"许可证与开源项目",@"Licenses and open-source projects")];
  [s addArrangedSubview:[self copyLabel:L(@"点选组件查看离线完整原文。中文说明便于阅读，许可证原文为准。",@"Select a component to read its full offline license. Explanations are localized; original license texts govern.") heading:NO]];
  [self addSection:L(@"游戏资源与使用约定",@"Game data and usage") text:L(@"原游戏、Key 与地图由用户自行合法提供，权利归各自权利人所有，不适用下列开源许可。核心资源仅在本机校验和复制；不上传到项目服务器。网页导入仅在用户开启时提供局域网服务。原始文件不修改，取消或失败保留此前可用数据。应用按现状提供，不附带任何担保。",@"Original game data, keys and maps must be supplied legally by the user and remain the property of their respective rights holders; the open-source licenses below do not apply to them. Core data is validated and copied locally, not uploaded to a project server. LAN transfer runs only when enabled by the user. Originals are not modified; cancellation or failure retains previously usable data. The application is provided as is, without warranty.") to:s];
  NSArray* catalog=[self legalCatalog];
  if(!catalog.count)[s addArrangedSubview:[self copyLabel:L(@"许可证资源缺失。请重新安装完整 App。",@"License resources are missing. Reinstall the complete App.") heading:NO]];
  __weak RFGameImportController* weakOwner=self;
  for(NSDictionary* entry in catalog){
    NSString* title=L(entry[@"zh"],entry[@"en"]);UIButton* button=[self button:title action:NULL];button.accessibilityIdentifier=[@"launcher.license." stringByAppendingString:entry[@"id"]];button.titleLabel.numberOfLines=0;
    [button addAction:[UIAction actionWithHandler:^(UIAction* action){(void)action;[weakOwner showLicense:entry];}] forControlEvents:UIControlEventTouchUpInside];[s addArrangedSubview:button];
  }
  [self addSection:L(@"系统组件与开发工具",@"System components and development tools") text:L(@"UIKit、Foundation、GameController、UniformTypeIdentifiers、Metal、系统 zlib、字体与 SF Symbols 由 Apple 系统提供。Ghidra（Apache-2.0）仅用于开发分析，Wine（LGPL-2.1-or-later）仅作开发对照，不随 App 提供。详细源码与依赖构建命令位于上游及本移植工程。列出许可不代表个人游戏代码包已获公开发行授权。",@"UIKit, Foundation, GameController, UniformTypeIdentifiers, Metal, system zlib, fonts and SF Symbols are supplied by Apple. Ghidra (Apache-2.0) is a development analysis tool; Wine (LGPL-2.1-or-later) is a development reference only; neither ships in the App. Source and dependency build commands are in the upstream and port projects. License notices do not authorize public distribution of the personal game-code package.") to:s];
}
- (void)showLicense:(NSDictionary*)entry {
  for(UIView* child in self.pageHost.subviews)[child removeFromSuperview];
  UIView* page=[UIView new];page.backgroundColor=[UIColor colorWithRed:.025 green:.055 blue:.09 alpha:.98];page.accessibilityIdentifier=@"launcher.license.reader";[self pin:page inside:self.pageHost inset:0];
  UIButton* back=[self button:L(@"‹ 返回许可证列表",@"‹ Back to licenses") action:@selector(backToLicenses)];back.tag=931;back.translatesAutoresizingMaskIntoConstraints=NO;[page addSubview:back];
  UITextView* text=[UITextView new];text.editable=NO;text.selectable=YES;text.backgroundColor=UIColor.clearColor;text.textColor=[UIColor colorWithRed:.86 green:.90 blue:.94 alpha:1];text.font=[UIFont monospacedSystemFontOfSize:14 weight:UIFontWeightRegular];text.accessibilityIdentifier=@"launcher.license.text";text.translatesAutoresizingMaskIntoConstraints=NO;[page addSubview:text];
  NSMutableString* body=[NSMutableString stringWithFormat:@"%@\n\n%@\n\n%@\n",L(entry[@"zh"],entry[@"en"]),L(entry[@"role_zh"],entry[@"role_en"]),entry[@"url"]];
  for(NSString* name in entry[@"files"]){NSURL* url=[NSBundle.mainBundle URLForResource:name withExtension:nil subdirectory:@"LauncherLegal"];NSString* original=url?[NSString stringWithContentsOfURL:url encoding:NSUTF8StringEncoding error:nil]:nil;[body appendFormat:@"\n──────── %@ ────────\n\n%@\n",name,original?:L(@"原文缺失，请重新安装完整 App。",@"Original text missing; reinstall the complete App.")];}text.text=body;
  [NSLayoutConstraint activateConstraints:@[[back.leadingAnchor constraintEqualToAnchor:page.leadingAnchor constant:20],[back.topAnchor constraintEqualToAnchor:page.topAnchor constant:12],[back.trailingAnchor constraintLessThanOrEqualToAnchor:page.trailingAnchor constant:-20],[back.heightAnchor constraintGreaterThanOrEqualToConstant:44],[text.leadingAnchor constraintEqualToAnchor:page.leadingAnchor constant:20],[text.trailingAnchor constraintEqualToAnchor:page.trailingAnchor constant:-20],[text.topAnchor constraintEqualToAnchor:back.bottomAnchor constant:12],[text.bottomAnchor constraintEqualToAnchor:page.bottomAnchor constant:-12]]];
}
- (void)backToLicenses {[self showPage:4];}
