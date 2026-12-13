// Full-screen settings use measured UIKit content, never a scaled template.
- (void)settingsSection:(NSString*)title full:(BOOL)full columns:(NSInteger)columns {
  UIView* backdrop=[[UIView alloc]init];backdrop.userInteractionEnabled=NO;backdrop.backgroundColor=UIColor.clearColor;backdrop.layer.cornerRadius=0;
  [self.panelScroll insertSubview:backdrop atIndex:0];
  [self.settingsSections addObject:@{@"backdrop":backdrop,@"rows":[NSMutableArray array],@"full":@(full),@"columns":@(columns),@"heading":@(title.length>0)}];
  if(title.length){UILabel* heading=[self label:title y:0 height:28];heading.font=[UIFont boldSystemFontOfSize:21];heading.textColor=RFSettingsText();heading.accessibilityTraits|=UIAccessibilityTraitHeader;}
}
- (void)addSettingView:(UIView*)view {
  if([view isKindOfClass:UISegmentedControl.class]){
    UISegmentedControl* control=(UISegmentedControl*)view;control.backgroundColor=RFSettingsColor([self race],2);control.selectedSegmentTintColor=RFSettingsColor([self race],3);
    for(NSNumber* state in @[@(UIControlStateNormal),@(UIControlStateSelected)])[control setTitleTextAttributes:@{NSForegroundColorAttributeName:RFSettingsText(),NSFontAttributeName:[UIFont systemFontOfSize:16 weight:UIFontWeightSemibold]} forState:state.unsignedIntegerValue];
  }
  if([view isKindOfClass:UISlider.class])((UISlider*)view).minimumTrackTintColor=RFSettingsColor([self race],4);
  [self.panelScroll addSubview:view];
  [self.settingsSections.lastObject[@"rows"] addObject:view];
}
- (CGFloat)settingHeight:(UIView*)view width:(CGFloat)width {
  UILabel* text=nil;CGFloat inset=0;
  if([view isKindOfClass:UIButton.class]){text=((UIButton*)view).titleLabel;inset=[view isKindOfClass:RFSettingsToggle.class]?92:24;}
  else if([view isKindOfClass:UILabel.class])text=(UILabel*)view;
  if([view isKindOfClass:UIButton.class]&&((UIButton*)view).currentImage)inset+=42;
  CGFloat height=text?ceil([text sizeThatFits:CGSizeMake(MAX(1,width-inset),CGFLOAT_MAX)].height):0;
  return [view isKindOfClass:UILabel.class]?MAX(24,height):MAX(52,height+20);
}
- (void)layoutSettings {
  self.panel.frame=self.bounds;
  UIEdgeInsets insets=self.safeAreaInsets;
  if(CGSizeEqualToSize(self.settingsLayoutSize,self.bounds.size)&&UIEdgeInsetsEqualToEdgeInsets(self.settingsLayoutInsets,insets))return;
  self.settingsLayoutSize=self.bounds.size;self.settingsLayoutInsets=insets;
  CGRect safe=UIEdgeInsetsInsetRect(self.panel.bounds,insets);
  CGFloat scale=CGRectGetWidth(safe)/1586.,headerHeight=MAX(56,80*scale),railWidth=MAX(148,308*scale);
  CGFloat button=MAX(44,60*scale),right=CGRectGetMaxX(safe)-MAX(8,20*scale);
  self.settingsClose.frame=CGRectMake(right-button,safe.origin.y+MAX(8,8*scale),button,button);
  UIView* help=[self.panel viewWithTag:9817];help.frame=CGRectOffset(self.settingsClose.frame,-button-24*scale,0);
  self.settingsTitle.frame=CGRectMake(safe.origin.x+44*scale,safe.origin.y,130*scale,headerHeight);
  self.settingsTitle.font=[UIFont systemFontOfSize:MAX(25,48*scale) weight:UIFontWeightMedium];
  UIView* brand=[self.panel viewWithTag:9851];brand.frame=CGRectMake(safe.origin.x+208*scale,safe.origin.y+8*scale,250*scale,headerHeight-16*scale);
  UIView* background=[self.panel viewWithTag:9850];background.frame=self.panel.bounds;
  CGFloat seam=safe.origin.y+headerHeight;
  for(UIView* piece in background.subviews){if(piece.tag==9860)piece.frame=CGRectMake(0,0,self.panel.bounds.size.width,seam);else if(piece.tag==9861)piece.frame=CGRectMake(0,seam,self.panel.bounds.size.width,MAX(1,self.panel.bounds.size.height-seam));}
  for(UIView* tint in background.subviews)if(tint.tag==9862)tint.frame=background.bounds;
  UIView* crest=brand.subviews.firstObject;crest.frame=CGRectMake(0,0,headerHeight*.65,brand.bounds.size.height);
  UILabel* name=(UILabel*)brand.subviews.lastObject;name.frame=CGRectMake(headerHeight*.65,0,MAX(1,brand.bounds.size.width-headerHeight*.65),brand.bounds.size.height);name.font=[UIFont systemFontOfSize:MAX(14,27*scale) weight:UIFontWeightMedium];name.adjustsFontSizeToFitWidth=YES;
  CGFloat top=safe.origin.y+MAX(headerHeight+14*scale,MAX(8,8*scale)+button+8),height=MAX(1,CGRectGetMaxY(safe)-top-20*scale);
  self.settingsNavigation.frame=CGRectMake(safe.origin.x,top,railWidth-5*scale,height);
  CGFloat navY=20*scale;
  for(UIView* tab in self.settingsNavigation.subviews)if([tab isKindOfClass:UIButton.class]){
    UIButton* b=(UIButton*)tab;b.titleLabel.font=[UIFont systemFontOfSize:MAX(17,32*scale) weight:UIFontWeightSemibold];b.contentEdgeInsets=UIEdgeInsetsMake(8,44*scale,8,12);
    CGFloat h=MAX([self settingHeight:tab width:railWidth],86*scale);tab.frame=CGRectMake(0,navY,railWidth-5*scale,h);navY+=h;
  }
  self.settingsNavigation.contentSize=CGSizeMake(railWidth,navY);
  self.panelScroll.frame=CGRectMake(safe.origin.x+railWidth,top,MAX(1,safe.size.width-railWidth-4*scale),height);
  CGFloat width=self.panelScroll.bounds.size.width,ends[2]={8,8};
  if(self.settingsPage==4&&!self.settingsKeyEditor){self.panelScroll.contentSize=CGSizeMake(width,[self layoutControlsHelp]);return;}
  if(self.settingsPage==7&&!self.settingsKeyEditor&&width>=650){[self layoutGraphicsReference];return;}
  BOOL twoColumns=width>=720;
  NSInteger appearanceColumn=0;
  for(NSDictionary* section in self.settingsSections){
    BOOL full=[section[@"full"] boolValue]||!twoColumns;
    // Appearance is an ordered two-column grid, not a shortest-column feed.
    // Each pair shares its top edge, keeping language beside race appearance.
    if(!full&&appearanceColumn%2==0)ends[0]=ends[1]=MAX(ends[0],ends[1]);
    if(full)appearanceColumn=0;
    int column=full?0:appearanceColumn++%2;
    CGFloat outerWidth=full?width-16:(width-32)/2;
    CGFloat outerX=8+(column?(outerWidth+16):0),outerY=full?MAX(ends[0],ends[1]):ends[column];
    CGFloat padding=width>=720?20:14,w=outerWidth-2*padding,x=outerX+padding,y=outerY+padding;
    NSArray<UIView*>* rows=section[@"rows"];
    NSInteger requested=[section[@"columns"] integerValue];
    NSInteger count=requested>1?MAX(1,MIN(requested,NSInteger((w+10)/(self.settingsPage==0?140:180)))):1;
    CGFloat cellWidth=(w-(count-1)*10)/count;
    NSUInteger start=0;
    if([section[@"heading"] boolValue]&&rows.count){
      CGFloat h=[self settingHeight:rows[0] width:w];rows[0].frame=CGRectMake(x,y,w,h);y+=h+10;start=1;
    }
    // Automatic race choice spans the grid; the four manual choices form 2×2.
    if(self.settingsPage==0&&start<rows.count&&[rows[start].accessibilityIdentifier isEqual:@"rf.touch.race.auto"]){
      CGFloat h=[self settingHeight:rows[start] width:w];rows[start].frame=CGRectMake(x,y,w,h);y+=h+10;++start;
    }
    for(NSUInteger i=start;i<rows.count;){
      CGFloat rowHeight=0;NSUInteger end=MIN(rows.count,i+count);
      for(NSUInteger j=i;j<end;++j)rowHeight=MAX(rowHeight,[self settingHeight:rows[j] width:cellWidth]);
      for(NSUInteger j=i;j<end;++j)rows[j].frame=CGRectMake(x+(j-i)*(cellWidth+10),y,cellWidth,rowHeight);
      y+=rowHeight+10;i=end;
    }
    UIView* backdrop=section[@"backdrop"];backdrop.frame=CGRectMake(outerX,outerY,outerWidth,y-outerY+padding-10);
    ends[column]=CGRectGetMaxY(backdrop.frame)+16;if(full)ends[1]=ends[0];
  }
  self.panelScroll.contentSize=CGSizeMake(width,MAX(ends[0],ends[1])+8);
}
- (void)settingsHelp {self.settingsPage=4;[self buildSettings];}
- (void)settingsTab:(UIButton*)sender {
  if(sender.tag<0||sender.tag>7)return;
  self.settingsPage=sender.tag;[self buildSettings];
}
- (void)chooseRace:(UIButton*)sender {self.preferences[@"raceMode"]=sender.tag<0?@"auto":@"manual";if(sender.tag>=0)self.preferences[@"race"]=@(sender.tag);[self save];[self buildSettings];}
- (RFSettingsToggle*)settingToggle:(NSString*)title ident:(NSString*)ident on:(BOOL)on tag:(NSInteger)tag action:(SEL)action {
  RFSettingsToggle* toggle=[[RFSettingsToggle alloc]init];[self styleSettingButton:toggle];
  [toggle setTitle:[self text:title] forState:UIControlStateNormal];toggle.titleLabel.textAlignment=NSTextAlignmentLeft;
  toggle.titleLabel.font=[UIFont systemFontOfSize:17 weight:UIFontWeightSemibold];
  toggle.indicator.on=on;toggle.indicator.onTintColor=RFSettingsColor([self race],3);toggle.accessibilityIdentifier=ident;
  toggle.accessibilityLabel=[self text:title];toggle.accessibilityValue=on?@"1":@"0";toggle.tag=tag;
  [toggle addTarget:self action:action forControlEvents:UIControlEventTouchUpInside];[self addSettingView:toggle];return toggle;
}
- (void)settingRuntimeOption:(NSInteger)index {
  NSArray* keys=@[@"showPerformance",@"hideControls",@"invertMouseY",@"showWithHardware",@"popupAutoHide",@"hideHUD",@"heroMovement",@"popupEnabled",@"popupWithHUD",@"sidebarHUD"];
  NSArray* titles=@[@"性能数据 · FPS / CPU / RAM",@"隐藏所有虚拟按键",@"鼠标反转 Y 轴",@"外接键鼠时显示触控按键",@"菜单自动收起",@"隐藏下方HUD",@"英雄摇杆移动",@"单位头顶菜单",@"显示 HUD 时也显示头顶菜单",@"右侧 HUD 栏"];
  [self settingToggle:titles[index] ident:[@"rf.touch.option." stringByAppendingString:keys[index]] on:[self.preferences[keys[index]] boolValue] tag:index action:@selector(runtimeOption:)];
}
- (void)skillGestureChanged:(UISegmentedControl*)sender {
  if(sender.selectedSegmentIndex<0||sender.selectedSegmentIndex>1)return;
  [self releaseInputs];
  skillgestures::setChoice(self.preferences,sender.tag==1,sender.selectedSegmentIndex);
  [self save];[self buildSettings];
}
- (void)cameraDragChanged:(UISegmentedControl*)sender {
  if(sender.selectedSegmentIndex<0||sender.selectedSegmentIndex>1)return;
  [self releaseInputs];self.forceBoxSelection=NO;
  self.preferences[@"cameraDragFingers"]=@(sender.selectedSegmentIndex+1);
  [self save];[self buildSettings];
}
- (void)skillGestureSettings {
  [self settingsSection:[self cheatText:@"镜头手势" english:@"Camera gestures"] full:NO columns:1];
  [self label:[self cheatText:@"拖动镜头" english:@"Camera drag"] y:0 height:28];
  UISegmentedControl* drag=[[UISegmentedControl alloc]initWithItems:@[[self cheatText:@"单指拖动" english:@"One finger"],[self cheatText:@"双指拖动" english:@"Two fingers"]]];
  drag.selectedSegmentIndex=cameragestures::fingers(self.preferences)-1;drag.selectedSegmentTintColor=[self accent];
  drag.accessibilityIdentifier=@"rf.touch.cameraDrag";drag.accessibilityLabel=[self cheatText:@"拖动镜头" english:@"Camera drag"];
  [drag setTitleTextAttributes:@{NSForegroundColorAttributeName:UIColor.whiteColor,NSFontAttributeName:[UIFont systemFontOfSize:15 weight:UIFontWeightSemibold]} forState:UIControlStateNormal];
  [drag setTitleTextAttributes:@{NSForegroundColorAttributeName:Stone()} forState:UIControlStateSelected];
  [drag addTarget:self action:@selector(cameraDragChanged:) forControlEvents:UIControlEventValueChanged];[self addSettingView:drag];
  for(NSInteger mouse=0;mouse<2;++mouse){
    NSString* key=mouse?@"mousePointerSpeed":@"cameraDragSpeed";
    NSString* title=mouse?[self cheatText:@"外接鼠标指针速度" english:@"External mouse speed"]:[self cheatText:@"拖动镜头速度" english:@"Camera drag speed"];
    UILabel* readout=[self label:title y:0 height:28];
    UISlider* speed=[[UISlider alloc]init];
    speed.minimumValue=cameragestures::minimumSpeed;
    speed.maximumValue=cameragestures::maximumSpeed;
    speed.value=cameragestures::speed(self.preferences,key);
    speed.accessibilityLabel=title;
    speed.accessibilityIdentifier=[@"rf.touch." stringByAppendingString:key];
    readout.accessibilityIdentifier=[speed.accessibilityIdentifier stringByAppendingString:@".value"];
    void (^display)(UISlider*)=^(UISlider* slider){
      slider.accessibilityValue=[NSString stringWithFormat:@"%.2f×",slider.value];
      readout.text=[NSString stringWithFormat:@"%@   %@",title,slider.accessibilityValue];
    };
    display(speed);
    __weak RFControls* owner=self;
    [speed addAction:[UIAction actionWithHandler:^(UIAction* action){
      UISlider* slider=(UISlider*)action.sender;
      slider.value=cameragestures::roundedSpeed(slider.value);
      display(slider);
      RFControls* controls=owner;
      if(!controls||[controls.preferences[key] floatValue]==slider.value)return;
      controls.preferences[key]=@(slider.value);
      [controls save];
    }] forControlEvents:UIControlEventValueChanged];
    [self addSettingView:speed];
  }
  [self settingsSection:[self cheatText:@"技能手势" english:@"Skill gestures"] full:NO columns:1];
  for(NSInteger detail=0;detail<2;++detail){
    NSString* title=detail?[self cheatText:@"技能详情" english:@"Skill details"]:[self cheatText:@"自动施法／自动修理" english:@"Auto-cast / auto-repair"];
    [self label:title y:0 height:28];
    UISegmentedControl* choice=[[UISegmentedControl alloc]initWithItems:@[[self cheatText:@"下拉" english:@"Swipe down"],[self cheatText:@"长按" english:@"Hold"]]];
    choice.selectedSegmentIndex=skillgestures::selectedIndex(self.preferences,detail==1);choice.tag=detail;
    choice.accessibilityIdentifier=detail?@"rf.touch.skillGesture.inspect":@"rf.touch.skillGesture.autocast";choice.accessibilityLabel=title;
    choice.selectedSegmentTintColor=[self accent];
    [choice setTitleTextAttributes:@{NSForegroundColorAttributeName:UIColor.whiteColor,NSFontAttributeName:[UIFont systemFontOfSize:15 weight:UIFontWeightSemibold]} forState:UIControlStateNormal];
    [choice setTitleTextAttributes:@{NSForegroundColorAttributeName:Stone()} forState:UIControlStateSelected];
    [choice addTarget:self action:@selector(skillGestureChanged:) forControlEvents:UIControlEventValueChanged];[self addSettingView:choice];
  }
}
- (void)buildSettings {
  if(!self.settingsOffsets)self.settingsOffsets=[NSMutableDictionary dictionary];
  if(self.panel&&!self.settingsKeyEditor)self.settingsOffsets[@(self.settingsBuiltPage)]=@(self.panelScroll.contentOffset.y);
  CGPoint navOffset=self.settingsNavigation.contentOffset;
  self.settingsKeyEditor=NO;self.settingsBuiltPage=self.settingsPage;
  self.settingsSections=[NSMutableArray array];self.settingsLayoutSize=CGSizeZero;
  [self.panel removeFromSuperview];self.panel=[[UIView alloc]init];
  self.panel.accessibilityIdentifier=@"rf.touch.settings.panel";self.panel.backgroundColor=RFSettingsColor([self race],0);
  UIImage* settingsImage=[UIImage imageWithContentsOfFile:[NSBundle.mainBundle pathForResource:@"SettingsMetalBackground-v1" ofType:@"png" inDirectory:@"TouchArt"]];
  UIView* backdrop=[[UIView alloc]init];backdrop.tag=9850;backdrop.userInteractionEnabled=NO;for(int i=0;i<2;i++){UIImageView* piece=[[UIImageView alloc]initWithImage:settingsImage];piece.tag=9860+i;piece.layer.contentsRect=i?CGRectMake(0,.08,1,.92):CGRectMake(0,0,1,.08);[backdrop addSubview:piece];}
  if([self race]!=0){UIView* tint=[[UIView alloc]initWithFrame:CGRectZero];tint.tag=9862;tint.autoresizingMask=UIViewAutoresizingFlexibleWidth|UIViewAutoresizingFlexibleHeight;tint.backgroundColor=[RFSettingsColor([self race],0) colorWithAlphaComponent:.50];[backdrop addSubview:tint];}
  [self.panel addSubview:backdrop];
  self.panel.opaque=YES;self.panel.layer.borderWidth=0;self.panel.layer.cornerRadius=0;self.panel.layer.shadowOpacity=0;
  [self addSubview:self.panel];
  self.panelScroll=[[UIScrollView alloc]init];self.panelScroll.alwaysBounceVertical=NO;self.panelScroll.contentInsetAdjustmentBehavior=UIScrollViewContentInsetAdjustmentNever;
  self.panelScroll.accessibilityIdentifier=@"rf.touch.settings.content";[self.panel addSubview:self.panelScroll];
  self.settingsTitle=[[UILabel alloc]init];self.settingsTitle.text=[self cheatText:@"设置" english:@"Settings"];
  self.settingsTitle.font=[UIFont boldSystemFontOfSize:26];self.settingsTitle.textColor=RFSettingsText();[self.panel addSubview:self.settingsTitle];
  UIView* brand=[[UIView alloc]init];brand.tag=9851;brand.userInteractionEnabled=NO;
  UIImageView* crest=[[UIImageView alloc]initWithImage:[UIImage imageWithContentsOfFile:[NSBundle.mainBundle pathForResource:@"SettingsLion-v1" ofType:@"png" inDirectory:@"TouchArt"]]];crest.contentMode=UIViewContentModeScaleAspectFit;crest.frame=CGRectMake(0,0,36,44);[brand addSubview:crest];
  UILabel* name=[[UILabel alloc]initWithFrame:CGRectMake(42,0,155,44)];name.text=@"NUKE WAR";name.textColor=RFSettingsColor(0,4);name.font=[UIFont systemFontOfSize:23 weight:UIFontWeightMedium];[brand addSubview:name];[self.panel addSubview:brand];
  self.settingsClose=[[RFSettingsButton alloc]init];[self styleSettingButton:self.settingsClose];
  [self.settingsClose setImage:[UIImage systemImageNamed:@"xmark"] forState:UIControlStateNormal];self.settingsClose.tintColor=RFSettingsText();self.settingsClose.accessibilityLabel=[self cheatText:@"返回游戏" english:@"Return to game"];
  self.settingsClose.accessibilityIdentifier=@"rf.touch.settings.close";[self.settingsClose addTarget:self action:@selector(toggleSettings) forControlEvents:UIControlEventTouchUpInside];[self.panel addSubview:self.settingsClose];
  RFSettingsButton* help=[[RFSettingsButton alloc]init];[self styleSettingButton:help];help.tag=9817;[help setImage:[UIImage systemImageNamed:@"questionmark"] forState:UIControlStateNormal];help.tintColor=RFSettingsText();help.accessibilityLabel=[self cheatText:@"操作帮助" english:@"Controls Help"];help.accessibilityIdentifier=@"rf.touch.settings.help";[help addTarget:self action:@selector(settingsHelp) forControlEvents:UIControlEventTouchUpInside];[self.panel addSubview:help];
  self.settingsNavigation=[[UIScrollView alloc]init];self.settingsNavigation.contentInsetAdjustmentBehavior=UIScrollViewContentInsetAdjustmentNever;
  self.settingsNavigation.accessibilityIdentifier=@"rf.touch.settings.navigation";[self.panel addSubview:self.settingsNavigation];
  NSArray* pages=@[@7,@1,@5,@6,@2,@0,@3,@4];
  NSArray* names=@[[self cheatText:@"画面与性能" english:@"Graphics & Performance"],[self cheatText:@"虚拟按键" english:@"Virtual Controls"],[self cheatText:@"镜头与手势" english:@"Camera & Gestures"],[self cheatText:@"游戏功能" english:@"Game Features"],[self cheatText:@"快捷键配置" english:@"Key Bindings"],[self cheatText:@"外观与语言" english:@"Appearance & Language"],[self cheatText:@"调试与秘籍" english:@"Debug & Cheats"],[self cheatText:@"操作帮助" english:@"Controls Help"]];
  for(NSUInteger i=0;i<pages.count;++i){RFSettingsButton* tab=[[RFSettingsButton alloc]init];[self styleSettingButton:tab];tab.navigationStyle=YES;tab.contentHorizontalAlignment=UIControlContentHorizontalAlignmentLeft;tab.titleLabel.textAlignment=NSTextAlignmentLeft;
    [tab setTitle:names[i] forState:UIControlStateNormal];tab.tag=[pages[i] integerValue];tab.accessibilityIdentifier=[NSString stringWithFormat:@"rf.touch.settings.tab.%@",pages[i]];
    [tab addTarget:self action:@selector(settingsTab:) forControlEvents:UIControlEventTouchUpInside];if(self.settingsPage==tab.tag)[self selectSettingButton:tab];[self.settingsNavigation addSubview:tab];}
  if(self.settingsPage==0){
    [self settingsSection:[self cheatText:@"种族外观" english:@"Race appearance"] full:NO columns:2];
    UIButton* automatic=[self settingButton:[self cheatText:@"自动" english:@"Automatic"] y:0 action:@selector(chooseRace:)];automatic.tag=-1;automatic.accessibilityIdentifier=@"rf.touch.race.auto";if([self automaticRace])[self selectSettingButton:automatic];
    NSArray* races=@[[self cheatText:@"人类" english:@"Human"],[self cheatText:@"兽人" english:@"Orc"],[self cheatText:@"暗夜精灵" english:@"Night Elf"],[self cheatText:@"亡灵" english:@"Undead"]];
    for(int i=0;i<4;++i){UIButton* race=[self settingButton:races[i] y:0 action:@selector(chooseRace:)];race.tag=i;race.accessibilityIdentifier=[NSString stringWithFormat:@"rf.touch.race.%d",i];if(![self automaticRace]&&i==[self race])[self selectSettingButton:race];}
    [self settingsSection:[self cheatText:@"界面语言" english:@"Interface language"] full:NO columns:2];
    UIButton* chinese=[self settingButton:@"中文" y:0 action:@selector(chooseLanguage:)];chinese.tag=1;chinese.accessibilityIdentifier=@"rf.touch.language.zh";
    UIButton* english=[self settingButton:@"English" y:0 action:@selector(chooseLanguage:)];english.tag=2;english.accessibilityIdentifier=@"rf.touch.language.en";
    [self selectSettingButton:[self.preferences[@"language"] isEqual:@"en"]?english:chinese];
  }else if(self.settingsPage==1){
    [self settingsSection:[self cheatText:@"布局操作" english:@"Layout actions"] full:NO columns:1];
    [self settingButton:[self.preferences[@"left"] boolValue]?@"左手布局 · 开":@"左手布局 · 关" y:0 action:@selector(leftHand:)].accessibilityIdentifier=@"rf.touch.leftHand";
    [self settingButton:@"编辑布局 · 拖动虚拟按键" y:0 action:@selector(startEdit)].accessibilityIdentifier=@"rf.touch.edit";
    [self settingButton:@"应用推荐布局" y:0 action:@selector(recommendedLayout)].accessibilityIdentifier=@"rf.touch.recommended";
    [self settingButton:[self cheatText:@"恢复触控默认设置" english:@"Reset touch settings"] y:0 action:@selector(resetSettings)].accessibilityIdentifier=@"rf.touch.reset";
    [self settingsSection:[self cheatText:@"大小与透明度" english:@"Size & opacity"] full:NO columns:1];
    NSArray* names=@[@"按键大小",@"按键透明度",@"摇杆大小"],*keys=@[@"scale",@"opacity",@"joystickScale"];
    const float minimum[]={.75,.35,.5},maximum[]={1.5,1,2};
    for(int i=0;i<3;++i){[self label:names[i] y:0 height:24];UISlider* slider=[[UISlider alloc]init];slider.minimumValue=minimum[i];slider.maximumValue=maximum[i];slider.value=[self.preferences[keys[i]] floatValue];slider.tag=i+1;slider.minimumTrackTintColor=[self accent];slider.accessibilityIdentifier=[@"rf.touch." stringByAppendingString:keys[i]];slider.accessibilityLabel=[self text:names[i]];[slider addTarget:self action:@selector(slider:) forControlEvents:UIControlEventValueChanged];[self addSettingView:slider];}
    [self settingsSection:[self cheatText:@"显示分组" english:@"Visible groups"] full:NO columns:1];
    [self settingRuntimeOption:1];[self settingRuntimeOption:3];NSArray* groups=@[@"基本控制",@"战斗命令",@"编队数字",@"英雄技能",@"物品栏"];
    for(int i=0;i<5;++i)[self settingToggle:groups[i] ident:[NSString stringWithFormat:@"rf.touch.settings.group.%d",i] on:[self groupVisible:i] tag:i action:@selector(toggleGroup:)];
    [self settingsSection:[self cheatText:@"分组切换按钮" english:@"Group switch buttons"] full:NO columns:1];
    for(int i=0;i<3;++i){const auto& a=tabActions[i];[self settingToggle:@(a.title) ident:[@"rf.touch.option." stringByAppendingString:@(a.ident)] on:![self.preferences[@"hiddenIcons"][@(a.ident)] boolValue] tag:i action:@selector(toggleTabVisibility:)];}
    [self customControlsSettings];
  }else if(self.settingsPage==5){
    [self skillGestureSettings];
    [self settingsSection:[self cheatText:@"镜头跟随" english:@"Camera follow"] full:NO columns:1];
    [self settingToggle:@"镜头跟随选中单位" ident:@"rf.touch.option.cameraFollow" on:cameraFollowEnabled.load() tag:0 action:@selector(toggleCameraFollow)].enabled=self.gameplayVisible;
    UISegmentedControl* modes=[[UISegmentedControl alloc]initWithItems:@[[self text:@"绝对跟随"],[self text:@"缓冲跟随"]]];
    modes.selectedSegmentIndex=[self.preferences[@"cameraFollowMode"] intValue];modes.selectedSegmentTintColor=[self accent];
    [modes setTitleTextAttributes:@{NSForegroundColorAttributeName:UIColor.whiteColor,NSFontAttributeName:[UIFont systemFontOfSize:15 weight:UIFontWeightSemibold]} forState:UIControlStateNormal];[modes setTitleTextAttributes:@{NSForegroundColorAttributeName:Stone()} forState:UIControlStateSelected];
    modes.accessibilityIdentifier=@"rf.touch.cameraFollow.mode";[modes addTarget:self action:@selector(cameraFollowModeChanged:) forControlEvents:UIControlEventValueChanged];[self addSettingView:modes];
    [self label:@"缓冲强度 · 轻柔 → 柔和" y:0 height:28];
    UISlider* buffer=[[UISlider alloc]init];buffer.minimumValue=60;buffer.maximumValue=300;buffer.value=[self.preferences[@"cameraFollowBuffer"] floatValue];buffer.enabled=modes.selectedSegmentIndex==1;buffer.minimumTrackTintColor=[self accent];buffer.accessibilityIdentifier=@"rf.touch.cameraFollow.buffer";buffer.accessibilityLabel=[self text:@"缓冲强度 · 轻柔 → 柔和"];[buffer addTarget:self action:@selector(cameraFollowBufferChanged:) forControlEvents:UIControlEventValueChanged];[self addSettingView:buffer];
    [self settingsSection:[self cheatText:@"摇杆与鼠标" english:@"Joystick & mouse"] full:NO columns:1];
    for(NSNumber* option in @[@6,@2])[self settingRuntimeOption:option.integerValue];
  }else if(self.settingsPage==6){
    [self settingsSection:[self cheatText:@"游戏规则" english:@"Game rules"] full:NO columns:1];
    [self settingToggle:[self cheatText:@"编组增强 · 24 个单位（重启生效）" english:@"Enhanced groups · 24 units (restart required)"] ident:@"rf.touch.option.enhancedGroups" on:[[NSUserDefaults standardUserDefaults] boolForKey:@"NukeWarEnhancedGroups"] tag:0 action:@selector(toggleEnhancedGroups:)];

    [self settingsSection:[self cheatText:@"单位头顶菜单" english:@"Overhead menu"] full:NO columns:1];[self settingRuntimeOption:8];
    [self settingsSection:[self cheatText:@"游戏画面" english:@"Game display"] full:NO columns:1];[self settingRuntimeOption:9];
  }else if(self.settingsPage==7){
    [self buildGraphicsSettings];

  }else if(self.settingsPage==4){
    [self buildControlsHelp];
  }else if(self.settingsPage==3){
    [self buildCheats];
  }else{
    [self settingsSection:@"" full:YES columns:2];
    for(const auto& a:actions)if(a.binding[0]){UIButton* button=[self settingButton:[NSString stringWithFormat:@"%@ · %@",[self text:@(a.title)],CustomKeyID(@(a.ident))?[self customChordTitle:@(a.ident)]:[self binding:a]] y:0 action:@selector(editBinding:)];button.accessibilityValue=@(a.ident);button.accessibilityIdentifier=[@"rf.touch.binding." stringByAppendingString:@(a.ident)];}
  }
  [self layoutSettings];
  CGFloat offset=[self.settingsOffsets[@(self.settingsPage)] doubleValue];
  self.panelScroll.contentOffset=CGPointMake(0,MIN(MAX(0,offset),MAX(0,self.panelScroll.contentSize.height-self.panelScroll.bounds.size.height)));
  self.settingsNavigation.contentOffset=CGPointMake(0,MIN(MAX(0,navOffset.y),MAX(0,self.settingsNavigation.contentSize.height-self.settingsNavigation.bounds.size.height)));
  for(UIView* tab in self.settingsNavigation.subviews)if([tab isKindOfClass:UIButton.class]&&tab.tag==self.settingsPage)[self.settingsNavigation scrollRectToVisible:tab.frame animated:NO];
  [self updatePerformance];[self setNeedsLayout];
}
