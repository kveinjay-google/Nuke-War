// Real UIKit views and handlers, with the guest execution boundary stubbed.
- (void)runSettingsPages {
 self.window.frame=CGRectMake(0,0,MAX(UIScreen.mainScreen.bounds.size.width,UIScreen.mainScreen.bounds.size.height),MIN(UIScreen.mainScreen.bounds.size.width,UIScreen.mainScreen.bounds.size.height));
 NSMutableDictionary* result=[NSMutableDictionary dictionary];NSMutableArray* failures=[NSMutableArray array];
 auto test=[&](NSString* name,void(^body)(void)){@try{body();result[name]=@YES;}@catch(NSException* e){[failures addObject:e.reason?:e.name];}};
 [NSUserDefaults.standardUserDefaults removeObjectForKey:kPreferences];
 graphics::cancel(NSUserDefaults.standardUserDefaults);
 TestControls* c=[[TestControls alloc]initWithWindow:nullptr frame:self.window.bounds];[self.window addSubview:c];
 c.gameView=self.window.rootViewController.view;c.gameplayVisible=YES;c.preferences[@"language"]=[NSLocale.preferredLanguages.firstObject hasPrefix:@"zh"]?@"zh":@"en";
 NSDictionary<NSNumber*,NSArray<NSString*>*>* pages=@{
  @0:@[@"rf.touch.race.auto",@"rf.touch.language.en"],
  @1:@[@"rf.touch.scale",@"rf.touch.opacity",@"rf.touch.joystickScale",@"rf.touch.leftHand",@"rf.touch.edit",@"rf.touch.recommended",@"rf.touch.reset",@"rf.touch.option.showWithHardware",@"rf.touch.settings.group.3",@"rf.touch.option.hideControls",@"rf.touch.option.utility.group.3",@"rf.touch.option.utility.group.4"],
  @5:@[@"rf.touch.cameraDrag",@"rf.touch.option.cameraFollow",@"rf.touch.cameraFollow.mode",@"rf.touch.cameraFollow.buffer",@"rf.touch.option.heroMovement",@"rf.touch.option.invertMouseY"],
  @6:@[@"rf.touch.option.enhancedGroups"],
  @7:@[@"rf.graphics.metricFPS",@"rf.graphics.preset.80",@"rf.graphics.exact.70",@"rf.touch.option.popupEnabled",@"rf.touch.option.popupAutoHide",@"rf.touch.option.hideHUD"],
  @2:@[@"rf.touch.binding.attack",@"rf.touch.binding.custom1"],
  @3:@[@"rf.cheat.amount",@"rf.cheat.hour",@"rf.cheat.status"],
  @4:@[@"rf.touch.help.reader",@"rf.touch.help.next",@"rf.touch.help.previous",@"rf.touch.text"]};
 test(@"clean_race_themes",^{
  NSMutableSet* colors=[NSMutableSet set];
  for(int race=0;race<4;++race){
   c.preferences[@"raceMode"]=@"manual";c.preferences[@"race"]=@(race);c.settingsPage=7;[c buildSettings];[c layoutIfNeeded];
   Check(![c.panel isKindOfClass:RFChromePanel.class],@"settings never stretch the painted gameplay frame over text");
   [colors addObject:c.panel.backgroundColor];
   Check(CGColorGetAlpha(c.panel.backgroundColor.CGColor)==1,@"each theme has an opaque clean surface");
   UIView* first=c.settingsNavigation.subviews.firstObject;
   Check([first.accessibilityIdentifier isEqual:@"rf.touch.settings.tab.7"],@"graphics is first in navigation");
   Check(Find(c.panel,@"rf.touch.option.enhancedGroups")==nil,@"graphics does not mix in game rules");
   Screen(self.window,[NSString stringWithFormat:@"settings-metal-race-%d",race]);
  }
  Check(colors.count==4,@"all four races have distinct settings palettes");
  c.preferences[@"raceMode"]=@"auto";
 });
 test(@"help_navigation",^{
  c.settingsPage=7;[c buildSettings];
  [(UIControl*)Find(c.panel,@"rf.touch.settings.help") sendActionsForControlEvents:UIControlEventTouchUpInside];
  [c layoutIfNeeded];Check(c.settingsPage==4,@"fixed help button opens documentation");
  RFPagedControlsHelp* reader=(RFPagedControlsHelp*)Find(c.panel,@"rf.touch.help.reader");
  Check(reader.atlas!=nil,@"existing gesture artwork is bundled");
  Check(!c.panelScroll.scrollEnabled,@"help never requires vertical scrolling");
  NSMutableDictionary* reconstructed=[NSMutableDictionary dictionary];
  for(NSInteger i=0;i<reader.pages.count;i++){
   [reader go:i];Check(Contains(reader.bounds,reader.body.frame)&&Contains(reader.bounds,reader.next.frame),@"help text and next button stay on screen");
   CGFloat needed=ceil([reader.body sizeThatFits:CGSizeMake(reader.body.bounds.size.width,CGFLOAT_MAX)].height);
   Check(needed<=reader.body.bounds.size.height+1,@"page text fits without truncation");
   NSNumber* key=reader.pages[i][@"section"];reconstructed[key]=[(reconstructed[key]?:@"") stringByAppendingString:reader.body.text];
  }
  for(NSUInteger i=0;i<reader.sections.count;i++)Check([reconstructed[@(i)] isEqual:reader.sections[i][2]],@"pagination preserves every instruction");
  [reader go:0];Check(!reader.previous.enabled,@"first page disables previous");

 });
 test(@"fps_and_independent_metrics",^{
  c.settingsPage=7;[c buildSettings];
  [(UIControl*)Find(c.panel,@"rf.graphics.fps.60") sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check([NSUserDefaults.standardUserDefaults integerForKey:@"NukeWar.TargetFPS"]==60,@"FPS choice persists");
  c.preferences[@"showPerformance"]=@NO;[c.preferences removeObjectForKey:@"metricFPS"];[c.preferences removeObjectForKey:@"metricCPU"];[c.preferences removeObjectForKey:@"metricRAM"];[c buildSettings];
  [(UIControl*)Find(c.panel,@"rf.graphics.metricFPS") sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check([c.preferences[@"showPerformance"] boolValue]&&[c.preferences[@"metricFPS"] boolValue]&&![c.preferences[@"metricCPU"] boolValue],@"FPS enables without CPU");
  [(UIControl*)Find(c.panel,@"rf.graphics.metricFPS") sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(![c.preferences[@"showPerformance"] boolValue],@"last metric off disables monitoring");
  [(UIControl*)Find(c.panel,@"rf.graphics.preset.80") sendActionsForControlEvents:UIControlEventTouchUpInside];
  [(UIControl*)Find(c.panel,@"rf.graphics.metricFPS") sendActionsForControlEvents:UIControlEventTouchUpInside];
  [(UIControl*)Find(c.panel,@"rf.graphics.metricRAM") sendActionsForControlEvents:UIControlEventTouchUpInside];
  [c layoutIfNeeded];Screen(self.window,@"settings-reference-restored");
  graphics::cancel(NSUserDefaults.standardUserDefaults);
  [NSUserDefaults.standardUserDefaults removeObjectForKey:@"NukeWar.TargetFPS"];
 });
 test(@"fullscreen",^{
  [c buildSettings];[c layoutIfNeeded];
  Check(CGRectEqualToRect(c.panel.frame,c.bounds),@"settings cover complete game surface");
  Check(c.panel.alpha==1&&c.panel.backgroundColor!=nil,@"settings surface is opaque");
 });
 test(@"functional_pages",^{
  for(NSNumber* page in @[@7,@1,@5,@6,@2,@0,@3,@4]){
   UIButton* tab=(UIButton*)Find(c.panel,[NSString stringWithFormat:@"rf.touch.settings.tab.%@",page]);
   Check(tab!=nil,@"all eight functional categories reachable");
   [c.settingsNavigation scrollRectToVisible:tab.frame animated:NO];
   CGPoint tabPoint=[tab convertPoint:CGPointMake(CGRectGetMidX(tab.bounds),CGRectGetMidY(tab.bounds)) toView:self.window];
   Check([self.window hitTest:tabPoint withEvent:nil]==tab,@"category receives touches above the game");
   [tab sendActionsForControlEvents:UIControlEventTouchUpInside];[c layoutIfNeeded];
   UIView* close=Find(c.panel,@"rf.touch.settings.close");CGPoint exitPoint=[close convertPoint:CGPointMake(CGRectGetMidX(close.bounds),CGRectGetMidY(close.bounds)) toView:self.window];
   Check([self.window hitTest:exitPoint withEvent:nil]==close,@"fixed return button receives touches");
   Check(c.settingsPage==page.integerValue,@"category routes to requested page");
   for(NSNumber* owner in pages)for(NSString* ident in pages[owner])
    Check((Find(c.panel,ident)!=nil)==[page isEqual:owner],@"setting belongs to exactly its functional page");
   Screen(self.window,[NSString stringWithFormat:@"settings-page-%@",page]);
  }
 });
 test(@"cheat_controls",^{
  gameCheats.observe(0x1000,0x2000,7,CheatAvailability::Ready);
  c.settingsPage=3;[c buildSettings];[c layoutIfNeeded];
  Check(c.cheatButtons.count==22,@"cheat catalogue has no missing or duplicate buttons");
  UIButton* invincible=c.cheatButtons[0];UIButton* production=c.cheatButtons[1];
  Check([invincible.accessibilityIdentifier isEqual:@"rf.cheat.whosyourdaddy"]&&[production.accessibilityIdentifier isEqual:@"rf.cheat.warpten"],@"invincibility and production are the first actions");
  for(UIButton* button in c.cheatButtons)Check([button isKindOfClass:RFCheatActionButton.class],@"all cheat controls use press feedback");
  Screen(self.window,@"settings-cheats-ready");
  UIColor* normal=invincible.backgroundColor;cheatSoundRequests.clear();
  [invincible sendActionsForControlEvents:UIControlEventTouchDown];
  Check(gameCheats.snapshot().result!=CheatResult::Pending,@"touch down and cancel do not execute a cheat");
  invincible.highlighted=YES;
  Check(cheatSoundRequests.size()==1&&cheatSoundRequests[0]==1104,@"cheat press requests one short system input click");
  Check(invincible.transform.a<1&&![normal isEqual:invincible.backgroundColor],@"cheat press visibly depresses button");
  Screen(self.window,@"settings-cheat-pressed");
  invincible.highlighted=YES;invincible.highlighted=NO;
  Check(cheatSoundRequests.size()==1&&CGAffineTransformIsIdentity(invincible.transform)&&[normal isEqual:invincible.backgroundColor],@"cheat cancel restores appearance without replaying sound");
  Check(gameCheats.snapshot().result!=CheatResult::Pending,@"touch down and cancel do not execute a cheat");
  invincible.highlighted=YES;invincible.enabled=NO;
  [invincible sendActionsForControlEvents:UIControlEventTouchDown];
  Check(!invincible.highlighted&&CGAffineTransformIsIdentity(invincible.transform)&&cheatSoundRequests.size()==1,@"disabled cheat clears press and stays silent");
  invincible.enabled=YES;[invincible sendActionsForControlEvents:UIControlEventTouchUpInside];
  auto request=gameCheats.take();Check(request&&request->command=="whosyourdaddy",@"invincibility button submits original command on release");
  gameCheats.finish(*request,CheatResult::Accepted);[c updateCheatStatus];
  Check(!invincible.selected,@"parser recognition does not fabricate enabled state");
  gameCheats.reset();[c updateCheatStatus];
  for(UIButton* button in c.cheatButtons)Check(!button.enabled,@"leaving map disables every cheat button");
 });
 test(@"responsive_layout",^{
  c.useFixtureInsets=YES;c.fixtureInsets=UIEdgeInsetsMake(0,36,21,36);
  for(NSValue* size in @[[NSValue valueWithCGSize:CGSizeMake(667,375)],[NSValue valueWithCGSize:CGSizeMake(844,390)],[NSValue valueWithCGSize:CGSizeMake(1194,834)]]){
   c.frame=(CGRect){CGPointZero,size.CGSizeValue};
   for(NSNumber* page in @[@7,@1,@5,@6,@2,@0,@3,@4]){
    c.settingsPage=page.integerValue;[c buildSettings];[c layoutIfNeeded];
    UIView* close=Find(c.panel,@"rf.touch.settings.close");UIView* nav=Find(c.panel,@"rf.touch.settings.navigation");
    CGRect safe=UIEdgeInsetsInsetRect(c.bounds,c.fixtureInsets);
    Check(Contains(CGRectInset(safe,8,8),close.frame)&&close.bounds.size.height>=44,@"fixed close clears safe edges with touch-sized target");
    Check(nav&&Contains(safe,nav.frame)&&!CGRectIntersectsRect(nav.frame,c.panelScroll.frame),@"category rail and content have independent clear space");
    Check(CGRectGetMinY(c.panelScroll.frame)>=CGRectGetMaxY(close.frame)+8,@"content clears fixed header");
    Check(![close isDescendantOfView:c.panelScroll],@"return button remains fixed while content scrolls");
    if(page.integerValue==0&&c.panelScroll.bounds.size.width<720)
      Check(fabs(CGRectGetMinX(Find(c.panel,@"rf.touch.language.zh").frame)-CGRectGetMinX(Find(c.panel,@"rf.touch.race.auto").frame))<1,@"narrow screens stack sections at readable width");
    NSMutableArray<UIView*>* rows=[NSMutableArray array];
    for(UIView* view in c.panelScroll.subviews){
     if(view.hidden||view.alpha==0||![view isKindOfClass:UIControl.class]&&![view isKindOfClass:UILabel.class])continue;
     [rows addObject:view];
     Check(view.frame.origin.x>=0&&CGRectGetMaxX(view.frame)<=c.panelScroll.bounds.size.width+1,@"settings content never overflows width");
     if([view isKindOfClass:UIControl.class])Check(view.bounds.size.height>=44,@"settings retain full touch target height");
     UILabel* label=[view isKindOfClass:UIButton.class]?((UIButton*)view).titleLabel:[view isKindOfClass:UILabel.class]?(UILabel*)view:nil;
     if(label){[view layoutIfNeeded];Check(label.font.pointSize>=15&&!label.adjustsFontSizeToFitWidth,@"settings never shrink text to fit");
      CGSize text=[label sizeThatFits:CGSizeMake(label.bounds.size.width,CGFLOAT_MAX)];Check(text.height<=label.bounds.size.height+1,@"settings label wraps without clipping");}
    }
    for(NSUInteger i=0;i<rows.count;++i)for(NSUInteger j=i+1;j<rows.count;++j)
     Check(!CGRectIntersectsRect(CGRectInset(rows[i].frame,1,1),CGRectInset(rows[j].frame,1,1)),@"settings rows never overlap");
    UIView* last=nil;for(UIView* v in rows)if(!last||CGRectGetMaxY(v.frame)>CGRectGetMaxY(last.frame))last=v;
    CGRect exitFrame=close.frame;[c.panelScroll scrollRectToVisible:last.frame animated:NO];[c layoutIfNeeded];
    Check(CGRectGetMaxY(last.frame)<=CGRectGetMaxY(c.panelScroll.bounds)+1,@"last setting reachable by scrolling");
    Check(CGRectEqualToRect(exitFrame,close.frame)&&![close isDescendantOfView:c.panelScroll],@"return button remains fixed while content scrolls");
   }
  }
  c.frame=self.window.bounds;c.useFixtureInsets=NO;
 });
 test(@"navigation_and_rotation",^{
  c.frame=CGRectMake(0,0,667,375);c.useFixtureInsets=YES;c.fixtureInsets=UIEdgeInsetsMake(0,36,21,36);
  c.settingsPage=0;[c buildSettings];[c layoutIfNeeded];
  UIView* bottom=Find(c.panel,@"rf.touch.language.en");[c.panelScroll scrollRectToVisible:bottom.frame animated:NO];
  CGFloat offset=c.panelScroll.contentOffset.y;Check(offset>0,@"narrow layout scrolls without shrinking content");
  UIButton* race=(UIButton*)Find(c.panel,@"rf.touch.race.2");[race sendActionsForControlEvents:UIControlEventTouchUpInside];[c layoutIfNeeded];
  Check(fabs(c.panelScroll.contentOffset.y-offset)<1,@"changing an option preserves page scroll");
  UIButton* help=(UIButton*)Find(c.panel,@"rf.touch.settings.tab.4");[c.settingsNavigation scrollRectToVisible:help.frame animated:NO];
  Check(Contains(c.settingsNavigation.bounds,help.frame),@"last category reachable independently");[help sendActionsForControlEvents:UIControlEventTouchUpInside];
  UIButton* appearance=(UIButton*)Find(c.panel,@"rf.touch.settings.tab.0");[c.settingsNavigation scrollRectToVisible:appearance.frame animated:NO];[appearance sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(fabs(c.panelScroll.contentOffset.y-offset)<1,@"returning to a page restores its scroll");
  Check(c.bounds.size.width==667&&c.settingsLayoutSize.width==667,@"rotation starts from the narrow surface");
  c.frame=CGRectMake(0,0,1194,834);[c layoutSettings];
  Check(CGRectEqualToRect(c.panel.frame,c.bounds),@"rotation resizes the open settings surface");
  Check(CGRectGetMinX(Find(c.panel,@"rf.touch.language.zh").frame)-CGRectGetMinX(Find(c.panel,@"rf.touch.race.auto").frame)>200,@"wide layout uses readable side-by-side sections");
  c.frame=self.window.bounds;c.useFixtureInsets=NO;
 });
 test(@"key_editor",^{
  c.frame=CGRectMake(0,0,667,375);c.settingsPage=2;[c buildSettings];
  UIControl* custom=(UIControl*)Find(c.panel,@"rf.touch.binding.custom1");[custom sendActionsForControlEvents:UIControlEventTouchUpInside];[c layoutIfNeeded];
  Check(Find(c.panel,@"rf.touch.key.modifier.Ctrl")!=nil,@"key editor keeps modifier controls");
  NSMutableArray<UIView*>* rows=[NSMutableArray array];
  for(UIView* view in c.panelScroll.subviews)if([view isKindOfClass:UIControl.class]||[view isKindOfClass:UILabel.class]){
   Check(view.bounds.size.height>=44||[view isKindOfClass:UILabel.class],@"key editor retains touch-sized controls");
   Check(view.frame.origin.x>=0&&CGRectGetMaxX(view.frame)<=c.panelScroll.bounds.size.width,@"key editor fits narrow content width");
   for(UIView* other in rows)Check(!CGRectIntersectsRect(view.frame,other.frame),@"key editor rows never overlap");[rows addObject:view];
  }
  UIView* last=Find(c.panel,@"rf.touch.key.NUM+");[c.panelScroll scrollRectToVisible:last.frame animated:NO];
  Check(Contains(c.panelScroll.bounds,last.frame),@"extended key reachable by scrolling");
  UIControl* ctrl=(UIControl*)Find(c.panel,@"rf.touch.key.modifier.Ctrl");[ctrl sendActionsForControlEvents:UIControlEventTouchUpInside];
  UIControl* key=(UIControl*)Find(c.panel,@"rf.touch.key.F12");[key sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check([c.preferences[@"bindings"][@"custom1"] isEqual:@"F12"]&&[c.preferences[@"keyModifiers"][@"custom1"] intValue]==1,@"responsive editor saves key and modifier");
  Check(!c.settingsKeyEditor&&Find(c.panel,@"rf.touch.binding.custom1"),@"binding returns to its settings page");
  c.frame=self.window.bounds;[c buildSettings];[c editBinding:(UIButton*)Find(c.panel,@"rf.touch.binding.custom1")];[c layoutIfNeeded];Screen(self.window,@"settings-key-editor");
  [(UIControl*)Find(c.panel,@"rf.touch.settings.tab.6") sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(!c.settingsKeyEditor&&Find(c.panel,@"rf.touch.option.enhancedGroups"),@"category navigation exits key editor");
 });
 test(@"custom_control_manager",^{
  NSDictionary* saved=[[NSDictionary alloc]initWithDictionary:c.preferences copyItems:YES];
  c.settingsPage=1;[c buildSettings];
  UIControl* add=(UIControl*)Find(c.panel,@"rf.touch.custom.add");
  Check(add!=nil,@"virtual controls offer Add custom button");
  [add sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(c.settingsKeyEditor&&Find(c.panel,@"rf.touch.key.icon.attack"),@"custom editor offers keyboard and painted icon choices");
  Check(Find(c.panel,@"rf.touch.key.visible")!=nil,@"custom editor can hide its button");
  [(UIControl*)Find(c.panel,@"rf.touch.key.modifier.Ctrl") sendActionsForControlEvents:UIControlEventTouchUpInside];
  [(UIControl*)Find(c.panel,@"rf.touch.key.icon.attack") sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(Find(c.panel,@"rf.touch.key.icon.attack").accessibilityTraits&UIAccessibilityTraitSelected,@"custom icon selection stays visible in editor");
  [c layoutIfNeeded];Screen(self.window,@"settings-custom-editor");
  [(UIControl*)Find(c.panel,@"rf.touch.key.NUM7") sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(!c.settingsKeyEditor&&c.settingsPage==1,@"custom key returns to virtual controls page");
  [c layoutIfNeeded];Screen(self.window,@"settings-custom-buttons");
  Check([c.preferences[@"bindings"][@"custom1"] isEqual:@"NUM7"]&&[c.preferences[@"customIcons"][@"custom1"] isEqual:@"attack"],@"custom key and artwork save independently");
  Check(![c.preferences[@"hiddenIcons"][@"custom1"] boolValue],@"adding custom button exposes its existing registered action");
  TestControls* restored=[[TestControls alloc]initWithWindow:nullptr frame:c.bounds];
  Check([restored.preferences[@"customIcons"][@"custom1"] isEqual:@"attack"]&&[restored.preferences[@"bindings"][@"custom1"] isEqual:@"NUM7"],@"custom icon and binding survive reopening");
  RFActionButton* custom=c.buttons[@"custom1"];custom.frame=CGRectMake(300,300,64,64);[c emblem:custom symbol:@"keyboard"];
  UIImage* expected=RFRoundBadgeArtwork([c race],2,custom.bounds.size,[c accent],[c surface]);
  Check([UIImagePNGRepresentation([custom backgroundImageForState:UIControlStateNormal]) isEqual:UIImagePNGRepresentation(expected)],@"custom button renders chosen artwork in current race");
#ifdef RF_POPUP_PRODUCTION_BRIDGE
  [c.panel removeFromSuperview];c.panel=nil;c.collapsed=NO;c.editingLayout=NO;
  c.preferences[@"keyModifiers"][@"custom1"]=@1;layout_test::liveWindow=true;layout_test::keyEdges.clear();[c actionTap:custom];
  Check(layout_test::keyEdges.size()==4&&layout_test::keyEdges[0].key.scancode==SDL_SCANCODE_LCTRL&&layout_test::keyEdges[0].key.down&&layout_test::keyEdges[1].key.scancode==SDL_SCANCODE_KP_7&&layout_test::keyEdges[1].key.down&&layout_test::keyEdges[2].key.scancode==SDL_SCANCODE_KP_7&&!layout_test::keyEdges[2].key.down&&layout_test::keyEdges[3].key.scancode==SDL_SCANCODE_LCTRL&&!layout_test::keyEdges[3].key.down,@"custom manager emits configured chord through real input handler");layout_test::liveWindow=false;
#endif
  [c buildSettings];[(UIControl*)Find(c.panel,@"rf.touch.custom.edit.custom1") sendActionsForControlEvents:UIControlEventTouchUpInside];
  [(UIControl*)Find(c.panel,@"rf.touch.key.visible") sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check([c.preferences[@"hiddenIcons"][@"custom1"] boolValue]&&[c.preferences[@"bindings"][@"custom1"] isEqual:@"NUM7"],@"removing custom button preserves its configured shortcut");
  [c buildSettings];[add=(UIControl*)Find(c.panel,@"rf.touch.custom.add") sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check([c.preferences[@"bindings"][@"custom1"] isEqual:@"NUM7"],@"adding hidden custom button preserves existing mapping");
  for(int i=1;i<=8;++i)[c setControl:[NSString stringWithFormat:@"custom%d",i] visible:YES];
  [c buildSettings];Check(!((UIControl*)Find(c.panel,@"rf.touch.custom.add")).enabled,@"custom additions are bounded to eight registered slots");
  c.preferences[@"customIcons"]=[@{@"custom1":@"no-such-icon",@"attack":@"attack",@"custom2":@7,@"custom3":@"hero"} mutableCopy];[c validatePreferences];
  Check(c.preferences[@"customIcons"][@"custom1"]==nil&&c.preferences[@"customIcons"][@"attack"]==nil&&c.preferences[@"customIcons"][@"custom2"]==nil&&[c.preferences[@"customIcons"][@"custom3"] isEqual:@"hero"],@"persisted custom icon styles accept only valid slots and artwork");
  c.preferences=[saved mutableCopy];[c validatePreferences];[c save];c.settingsKeyEditor=NO;[c buildSettings];
 });
 test(@"graphics_presets",^{
  c.settingsPage=7;[c buildSettings];[c layoutIfNeeded];
  const auto before=recomp::gfx::LastPresentation();
  [(UIControl*)Find(c.panel,@"rf.graphics.preset.80") sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(graphics::pending(NSUserDefaults.standardUserDefaults)==80,@"graphics preset saves automatically");
  Check(Find(c.panel,@"rf.graphics.pending")!=nil,@"pending quality states next-launch requirement");
  Check(recomp::gfx::LastPresentation().src_w==before.src_w,@"preset never resizes a live match");
  TestControls* reopened=[[TestControls alloc]initWithWindow:nullptr frame:c.bounds];reopened.settingsPage=7;[reopened buildSettings];
  Check(Find(reopened.panel,@"rf.graphics.pending")!=nil,@"new settings instance restores pending quality");
  Check(Find(c.panel,@"rf.graphics.exact.70")!=nil,@"exact sizes immediately available");
  [(UIControl*)Find(c.panel,@"rf.graphics.exact.70") sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(graphics::pending(NSUserDefaults.standardUserDefaults)==80,@"resolution waits for Apply");
  [(UIControl*)Find(c.panel,@"rf.graphics.apply") sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(graphics::pending(NSUserDefaults.standardUserDefaults)==70,@"Apply saves exact resolution");
  [c resetSettings];Check(graphics::pending(NSUserDefaults.standardUserDefaults)==70,@"layout reset does not erase graphics intent");
  [(UIControl*)Find(c.panel,@"rf.graphics.cancel") sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(!graphics::pending(NSUserDefaults.standardUserDefaults)&&!Find(c.panel,@"rf.graphics.pending"),@"cancel retains active quality");
  c.graphicsAdvanced=NO;
 });
#ifdef RF_POPUP_PRODUCTION_BRIDGE
 test(@"camera_gesture_routing",^{
  layout_test::memory[0x6FAB4F80]=0x1000;layout_test::memory[0x11b4]=layout_test::memory[0x1214]=0x9000;
  layout_test::memory[0x6FAB65F4]=0x2000;layout_test::memory[0x2028]=0;layout_test::memory[0x2058]=0x3000;layout_test::memory[0x3034]=0x5000;layout_test::memory[0x5010]=0;
  c.commandMode=NO;c.forceBoxSelection=NO;c.gameplayVisible=YES;layout_test::liveWindow=true;
  [c.preferences removeObjectForKey:@"cameraDragFingers"];
  RFGameGesture* gesture=[[RFGameGesture alloc]initWithOwner:c];c.gameGesture=gesture;[self.window addGestureRecognizer:gesture];
  auto edges=[](int button,bool down){return std::count_if(gestureTrace.begin(),gestureTrace.end(),[&](const Output& e){return e.kind==Kind::Button&&e.code==button&&e.down==down;});};
  TestFinger* a=[TestFinger new];TestFinger* b=[TestFinger new];
  auto drag=[&](bool paired){[gesture reset];gestureTrace.clear();a.point=CGPointMake(300,200);b.point=CGPointMake(500,200);NSSet* fingers=paired?[NSSet setWithObjects:a,b,nil]:[NSSet setWithObject:a];[gesture touchesBegan:fingers withEvent:nil];a.point=CGPointMake(380,240);b.point=CGPointMake(580,240);[gesture touchesMoved:fingers withEvent:nil];[gesture touchesEnded:fingers withEvent:nil];};
  Check(![c singlePanAt:CGPointMake(300,200)],@"default empty selection reserves one finger for box selection");
  drag(false);Check(edges(SDL_BUTTON_LEFT,true)==1&&edges(SDL_BUTTON_LEFT,false)==1&&edges(SDL_BUTTON_MIDDLE,true)==0,@"default UIKit drag sends box selection not camera movement");
  drag(true);Check(edges(SDL_BUTTON_MIDDLE,true)==1&&edges(SDL_BUTTON_MIDDLE,false)==1&&edges(SDL_BUTTON_LEFT,true)==0,@"default two finger drag pans without selection");
  layout_test::memory[0x5010]=1;drag(false);Check(edges(SDL_BUTTON_LEFT,true)==1&&edges(SDL_BUTTON_MIDDLE,true)==0,@"selected default drag still box selects");
  drag(true);Check(edges(SDL_BUTTON_MIDDLE,true)==1&&edges(SDL_BUTTON_LEFT,true)==0,@"default two finger drag pans with selection");
  c.preferences[@"cameraDragFingers"]=@1;Check([c singlePanAt:CGPointMake(300,200)],@"explicit single finger camera works with selected units");
  drag(false);Check(edges(SDL_BUTTON_MIDDLE,true)==1&&edges(SDL_BUTTON_LEFT,true)==0,@"single finger preference routes actual UIKit pan");
  c.forceBoxSelection=YES;Check(![c singlePanAt:CGPointMake(300,200)],@"explicit Select overrides single finger pan");c.forceBoxSelection=NO;
  layout_test::memory[0x11b4]=0x9004;Check(![c singlePanAt:CGPointMake(300,200)],@"targeting never becomes single finger camera");layout_test::memory[0x11b4]=0x9000;
  c.commandMode=YES;Check(![c singlePanAt:CGPointMake(300,200)],@"command mode never becomes single finger camera");c.commandMode=NO;
  [gesture reset];[self.window removeGestureRecognizer:gesture];c.gameGesture=nil;layout_test::liveWindow=false;[c.preferences removeObjectForKey:@"cameraDragFingers"];
 });
#endif
 test(@"camera_drag_preference",^{
  c.settingsPage=5;[c buildSettings];
  UISegmentedControl* drag=(UISegmentedControl*)Find(c.panel,@"rf.touch.cameraDrag");
  UISlider* pan=(UISlider*)Find(c.panel,@"rf.touch.cameraDragSpeed");
  UISlider* mouse=(UISlider*)Find(c.panel,@"rf.touch.mousePointerSpeed");
  Check(pan.minimumValue==.5&&pan.maximumValue==5&&mouse.minimumValue==.5&&mouse.maximumValue==5,@"independent speed sliders");
  pan.value=3.27;[pan sendActionsForControlEvents:UIControlEventValueChanged];
  Check([((UILabel*)Find(c.panel,@"rf.touch.cameraDragSpeed.value")).text hasSuffix:@"3.25×"],@"live rounded camera speed");
  pan.value=5;[pan sendActionsForControlEvents:UIControlEventValueChanged];
  mouse.value=4.25;[mouse sendActionsForControlEvents:UIControlEventValueChanged];
  Check([((UILabel*)Find(c.panel,@"rf.touch.mousePointerSpeed.value")).text hasSuffix:@"4.25×"]&&[pan.accessibilityValue isEqual:@"5.00×"],@"separate live speed readouts");
  Check(drag!=nil&&drag.numberOfSegments==2,@"camera drag exposes one and two finger choices");
  Check(drag.selectedSegmentIndex==1,@"camera drag defaults to two fingers");
  drag.selectedSegmentIndex=0;[drag sendActionsForControlEvents:UIControlEventValueChanged];
  TestControls* restored=[[TestControls alloc]initWithWindow:nullptr frame:c.bounds];restored.settingsPage=5;[restored buildSettings];
  Check([restored.preferences[@"cameraDragSpeed"] isEqual:@5]&&[restored.preferences[@"mousePointerSpeed"] isEqual:@4.25],@"speed choices reload independently");
  auto previousView=c.gameView;BOOL live=layout_test::liveWindow;
  c.gameView=self.window.rootViewController.view;layout_test::liveWindow=true;
  RFPoint start{200,120},end{240,150};
  auto a=[c windowPoint:start],b=[c windowPoint:end];
  [c movePointer:start];[c mouse:SDL_BUTTON_MIDDLE down:YES tap:NO];[c movePointer:end];
  auto motion=layout_test::inputEvents.back().motion;
  Check(b.x>a.x&&b.y>a.y&&fabs(motion.xrel-5*(b.x-a.x))<.001&&fabs(motion.yrel-5*(b.y-a.y))<.001&&fabs(motion.x-a.x-motion.xrel)<.001,@"camera gain scales relative and absolute motion");
  [c mouse:SDL_BUTTON_MIDDLE down:NO tap:NO];[c movePointer:end];
  Check(fabs(layout_test::inputEvents.back().motion.x-b.x)<.001,@"ordinary touch stays absolute");
  c.gameView=previousView;layout_test::liveWindow=live;
  c.preferences[@"cameraDragSpeed"]=@1;c.preferences[@"mousePointerSpeed"]=@1;[c save];
  Check(((UISegmentedControl*)Find(restored.panel,@"rf.touch.cameraDrag")).selectedSegmentIndex==0,@"camera drag choice saves immediately and reloads");
  drag=(UISegmentedControl*)Find(c.panel,@"rf.touch.cameraDrag");drag.selectedSegmentIndex=1;[drag sendActionsForControlEvents:UIControlEventValueChanged];
  [c validatePreferences];[c buildSettings];
  Check(((UISegmentedControl*)Find(c.panel,@"rf.touch.cameraDrag")).selectedSegmentIndex==1,@"two finger choice survives validation");
 });
 test(@"appearance_balance",^{
  c.frame=CGRectMake(0,0,1194,834);c.settingsPage=0;[c buildSettings];[c layoutIfNeeded];
  UIView* race=Find(c.panel,@"rf.touch.race.auto"),*language=Find(c.panel,@"rf.touch.language.en");
  Check(Find(c.panel,@"rf.touch.scale")==nil&&Find(c.panel,@"rf.touch.edit")==nil,@"appearance contains no virtual control layout settings");
  Check(CGRectGetMinX(language.frame)>CGRectGetMinX(race.frame),@"language and race occupy opposite columns");
  UIView* first=Find(c.panel,@"rf.touch.race.0"),*next=Find(c.panel,@"rf.touch.race.1");
  Check(fabs(CGRectGetMinY(first.frame)-CGRectGetMinY(next.frame))<1,@"race buttons use a compact grid");
  Check(CGRectGetMaxY(Find(c.panel,@"rf.touch.race.3").frame)-CGRectGetMinY(race.frame)<220,@"race selector avoids a tall button list");
  c.frame=self.window.bounds;
 });
 test(@"skill_gesture_pair",^{
  c.settingsPage=5;[c buildSettings];
  UISegmentedControl* autoChoice=(UISegmentedControl*)Find(c.panel,@"rf.touch.skillGesture.autocast");
  UISegmentedControl* detailChoice=(UISegmentedControl*)Find(c.panel,@"rf.touch.skillGesture.inspect");
  Check(autoChoice.selectedSegmentIndex==0&&detailChoice.selectedSegmentIndex==1,@"skill settings default to swipe auto and hold inspect");
  autoChoice.selectedSegmentIndex=1;[autoChoice sendActionsForControlEvents:UIControlEventValueChanged];
  detailChoice=(UISegmentedControl*)Find(c.panel,@"rf.touch.skillGesture.inspect");
  Check(detailChoice.selectedSegmentIndex==0,@"autocast choice updates complementary inspection control");
  TestControls* restored=[[TestControls alloc]initWithWindow:nullptr frame:c.bounds];
  Check(skillgestures::holdForAutocast(restored.preferences),@"skill gesture setting saves without closing settings");
  c.settingsPage=4;[c buildSettings];
  RFPagedControlsHelp* reader=(RFPagedControlsHelp*)Find(c.panel,@"rf.touch.help.reader");
  UILabel* help=[UILabel new];help.text=reader.sections[5][2];
  Check([help.text containsString:@"长按切换自动"]||[help.text containsString:@"Hold to toggle"],@"in-game help reflects swapped gesture mapping");
  c.settingsPage=5;[c buildSettings];detailChoice=(UISegmentedControl*)Find(c.panel,@"rf.touch.skillGesture.inspect");
  detailChoice.selectedSegmentIndex=1;[detailChoice sendActionsForControlEvents:UIControlEventValueChanged];
  autoChoice=(UISegmentedControl*)Find(c.panel,@"rf.touch.skillGesture.autocast");
  Check(autoChoice.selectedSegmentIndex==0&&!skillgestures::holdForAutocast(c.preferences),@"inspection choice restores complementary autocast control");
 });
 test(@"performance_layer",^{
  c.preferences[@"showPerformance"]=@YES;[c updatePerformance];
  Check(c.performanceLabel.hidden,@"performance readout cannot cover full-screen settings");
  c.preferences[@"showPerformance"]=@NO;
 });
 test(@"saved_options",^{
  c.settingsPage=7;[c buildSettings];[c layoutIfNeeded];
  RFSettingsToggle* popup=(RFSettingsToggle*)Find(c.panel,@"rf.touch.option.popupEnabled");[popup sendActionsForControlEvents:UIControlEventTouchUpInside];
  c.settingsPage=1;[c buildSettings];RFSettingsToggle* skills=(RFSettingsToggle*)Find(c.panel,@"rf.touch.option.utility.group.3");[skills sendActionsForControlEvents:UIControlEventTouchUpInside];
  TestControls* restored=[[TestControls alloc]initWithWindow:nullptr frame:c.bounds];
  Check(![restored.preferences[@"popupEnabled"] boolValue]&&[restored.preferences[@"hiddenIcons"][@"utility.group.3"] boolValue],@"paged settings retain saved menu and button values");
  [((UIControl*)Find(c.panel,@"rf.touch.settings.close")) sendActionsForControlEvents:UIControlEventTouchUpInside];Check(c.panel==nil,@"return closes full screen settings");
 });
 result[@"passed"]=@(failures.count==0);result[@"failures"]=failures;result[@"physical_device_tested"]=@NO;result[@"game_runtime_tested"]=@NO;[self writeResult:result];
}
