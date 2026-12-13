// The real UIKit controller/panel. Guest execution is a boundary fixture.
- (void)runMenuControls {
 NSMutableDictionary* result=[NSMutableDictionary dictionary];NSMutableArray* failures=[NSMutableArray array];
 auto test=[&](NSString* name,void(^body)(void)){
  @try{body();result[name]=@YES;}@catch(NSException* e){[failures addObject:e.reason?:e.name];}
 };
 [NSUserDefaults.standardUserDefaults removeObjectForKey:kPreferences];
 TestControls* c=[[TestControls alloc]initWithWindow:nullptr frame:self.window.bounds];[self.window addSubview:c];
 c.gameView=self.window.rootViewController.view;c.gameplayVisible=YES;c.preferences[@"language"]=[NSLocale.preferredLanguages.firstObject hasPrefix:@"zh"]?@"zh":@"en";
 test(@"popup_switch",^{
  Check(![c.preferences[@"hideHUD"] boolValue]&&![c.preferences[@"popupWithHUD"] boolValue],@"default shows native HUD without overhead menu");
#ifndef RF_POPUP_PRODUCTION_BRIDGE
  auto hall=std::make_shared<popup::Snapshot>(*Fixture(@"hall"));hall->anchor={.5,.85};
  for(unsigned i=6;i<12;++i)hall->state.cells[i].visible=false;
  layout_test::frame=hall;
  [c updateCommandPopup];Check(!c.commandPopup,@"visible HUD suppresses default overhead menu");
  c.preferences[@"hideHUD"]=@YES;[c updateCommandPopup];
  Check(c.commandPopup&&!c.commandPopup.hidden,@"hidden HUD allows overhead menu");
  UIButton* cell=(UIButton*)Find(c.commandPopup,@"rf.command.slot.0");
  UIButton* fourth=(UIButton*)Find(c.commandPopup,@"rf.command.slot.3");
  Check(CGRectGetMidX(cell.imageView.frame)==CGRectGetMidX(cell.bounds)&&
        (CGRectGetMinY(cell.imageView.frame)+CGRectGetMaxY([cell viewWithTag:9102].frame))*.5==CGRectGetMidY(cell.bounds),@"icon, label and costs are centered inside the cell");
  if(c.bounds.size.height>=600)
    Check(cell.frame.origin.x==fourth.frame.origin.x&&fourth.frame.origin.y-cell.frame.origin.y==104,@"tablet fits six commands as a centered three by two grid");
  Screen(self.window,@"menu-grid-hidden-hud");
  c.preferences[@"hideHUD"]=@NO;[c updateCommandPopup];Check(!c.commandPopup,@"restored HUD suppresses overhead menu");
#endif
  c.settingsPage=6;[c toggleSettings];[c layoutIfNeeded];
  RFSettingsToggle* option=(RFSettingsToggle*)Find(c.panel,@"rf.touch.option.popupEnabled");
  Check(option&&option.indicator.on,@"independent overhead menu switch exists and defaults on");
  Check([option.titleLabel.text isEqual:[c text:@"显示头顶菜单"]],@"overhead switch localized");
  RFSettingsToggle* withHUD=(RFSettingsToggle*)Find(c.panel,@"rf.touch.option.popupWithHUD");
  Check(withHUD&&!withHUD.indicator.on,@"HUD override defaults off");
  [withHUD sendActionsForControlEvents:UIControlEventTouchUpInside];
  TestControls* overrideRestored=[[TestControls alloc]initWithWindow:nullptr frame:c.bounds];
  Check([overrideRestored.preferences[@"popupWithHUD"] boolValue],@"HUD override persists");
#ifndef RF_POPUP_PRODUCTION_BRIDGE
  [c toggleSettings];[c updateCommandPopup];
  Check(c.commandPopup&&!c.commandPopup.hidden,@"HUD override shows overhead menu with native HUD");
  [c toggleSettings];option=(RFSettingsToggle*)Find(c.panel,@"rf.touch.option.popupEnabled");
#endif
  [option sendActionsForControlEvents:UIControlEventTouchUpInside];
  TestControls* restored=[[TestControls alloc]initWithWindow:nullptr frame:c.bounds];
  Check(![restored.preferences[@"popupEnabled"] boolValue],@"overhead off persists across overlay recreation");
  Screen(self.window,@"menu-settings");[c toggleSettings];
#ifdef RF_POPUP_PRODUCTION_BRIDGE
  layout_test::prepare();[c updateCommandPopup];layout_test::pick();layout_test::present();
#else
  layout_test::frame=Fixture(@"hall");
#endif
  [c updateCommandPopup];
  Check(!c.commandPopup,@"overhead off suppresses popup");
#ifndef RF_POPUP_PRODUCTION_BRIDGE
  Check(layout_test::enabled,@"overhead off retains shared gameplay bridge");
#endif
  c.settingsPage=6;[c toggleSettings];option=(RFSettingsToggle*)Find(c.panel,@"rf.touch.option.popupEnabled");[option sendActionsForControlEvents:UIControlEventTouchUpInside];[c toggleSettings];
 });
 if(c.panel)[c toggleSettings];c.preferences[@"popupEnabled"]=@YES;c.preferences[@"popupAutoHide"]=@NO;
 test(@"hide_utility_tabs",^{
  for(RFActionButton* tab in c.groupTabs){
   [c startEdit];[c layoutIfNeeded];
   RFActionButton* reserve=(RFActionButton*)Find(c.palette,[@"rf.touch.palette." stringByAppendingString:tab.actionID]);
   Check(reserve!=nil,@"group switch buttons are available in reserve tray");
   TestPan* drag=[TestPan new];[tab addGestureRecognizer:drag];drag.simulatedState=UIGestureRecognizerStateBegan;[c editDrag:drag];
   drag.delta=CGPointMake(c.palette.center.x-tab.center.x,c.palette.center.y-tab.center.y);drag.simulatedState=UIGestureRecognizerStateEnded;[c editDrag:drag];[c layoutIfNeeded];
   Check(tab.hidden,@"dragging group switch to tray hides it");[tab removeGestureRecognizer:drag];[c finishEdit];
   TestControls* restored=[[TestControls alloc]initWithWindow:nullptr frame:c.bounds];
   Check([restored.preferences[@"hiddenIcons"][tab.actionID] boolValue],@"hidden group switch survives validation and restart");
   c.settingsPage=1;[c toggleSettings];[c layoutIfNeeded];
   RFSettingsToggle* toggle=(RFSettingsToggle*)Find(c.panel,[@"rf.touch.option." stringByAppendingString:tab.actionID]);
   Check(toggle&&!toggle.indicator.on,@"hidden group switch recoverable from settings");
   if([c.preferences[@"language"] isEqual:@"en"]&&tab.tag==3)Check([toggle.titleLabel.text isEqual:@"Skills switch button"],@"skills switch uses English translation");
   [toggle sendActionsForControlEvents:UIControlEventTouchUpInside];[c toggleSettings];[c layoutIfNeeded];
   Check(!tab.hidden,@"settings restores hidden group switch");
   [c startEdit];[c layoutIfNeeded];BOOL hasTap=NO;
   for(UIGestureRecognizer* gesture in tab.gestureRecognizers)if([gesture isKindOfClass:UITapGestureRecognizer.class]&&gesture.delegate==c)hasTap=YES;
   Check(hasTap,@"group switch has editor tap recognizer");
   TestEditTap* tap=[TestEditTap new];[tab addGestureRecognizer:tap];[c editVisibility:tap];[tab removeGestureRecognizer:tap];[c layoutIfNeeded];
   Check(tab.hidden,@"editor tap hides group switch");
   reserve=(RFActionButton*)Find(c.palette,[@"rf.touch.palette." stringByAppendingString:tab.actionID]);
   TestPaletteHold* hold=[TestPaletteHold new];[reserve addGestureRecognizer:hold];hold.dropPoint=c.palette.center;hold.simulatedState=UIGestureRecognizerStateBegan;[c paletteDrag:hold];
   CGRect safe=[c safeRect];hold.dropPoint=CGPointMake(CGRectGetMaxX(safe)-65,CGRectGetMaxY(safe)-65);
   Check(!CGRectContainsPoint(c.palette.frame,hold.dropPoint),@"restore target outside reserve tray");
   hold.simulatedState=UIGestureRecognizerStateEnded;[c paletteDrag:hold];[reserve removeGestureRecognizer:hold];[c layoutIfNeeded];
   Check(!tab.hidden,@"dragging group switch out of tray restores it");[c finishEdit];
   restored=[[TestControls alloc]initWithWindow:nullptr frame:c.bounds];
   Check(![restored.preferences[@"hiddenIcons"][tab.actionID] boolValue],@"restored group switch persists");
  }
  Check(!c.gear.hidden,@"settings remains reachable");
 });
 if(c.editingLayout)[c finishEdit];if(c.panel)[c toggleSettings];
#ifndef RF_POPUP_PRODUCTION_BRIDGE
 test(@"hero_hidden_without_fallback",^{
  auto hero=std::make_shared<popup::Snapshot>(*Fixture(@"worker"));hero->hero=true;hero->world={0,.06,1,.72};hero->heroOrigin=popup::Point{.5,.4};
  hero->state.selection.count=1;hero->state.selection.units[0]={0x7000,21,42};
  for(unsigned i=0;i<12;++i){hero->state.cells[i].visible=i>=8;hero->state.cells[i].command[2]=852100+i;}
  layout_test::frame=hero;c.preferences[@"groups"][@"3"]=@YES;[c updateCommandPopup];Check(c.heroDock!=nil,@"hero skills initially visible");
  c.preferences[@"groups"][@"3"]=@NO;[c updateCommandPopup];
  Check(!c.heroDock&&!c.commandPopup,@"disabled hero skills cannot reappear as overhead menu");
 });
 test(@"new_cell_metadata",^{
  auto base=std::make_shared<popup::Snapshot>(*Fixture(@"hall"));base->anchor={.5,.8};base->state.cells[0].visible=false;
  RFCommandPopup* panel=[RFCommandPopup new];std::vector<refrozen::ios::Rect> avoid;
  [panel showSnapshot:base anchor:CGPointMake(500,700) safe:CGRectMake(0,0,1000,750) accent:UIColor.orangeColor avoid:avoid];
  auto next=std::make_shared<popup::Snapshot>(*base);next->state.cells[0].visible=true;
  [panel showSnapshot:next anchor:CGPointMake(500,700) safe:CGRectMake(0,0,1000,750) accent:UIColor.orangeColor avoid:avoid];
  UIButton* cell=(UIButton*)Find(panel,@"rf.command.slot.0");
  Check(!cell.hidden&&((UILabel*)[cell viewWithTag:9101]).text.length&&((UILabel*)[cell viewWithTag:9102]).attributedText.length,@"newly visible command initializes unchanged metadata");
 });
 test(@"compact_close_rail",^{
  auto frame=std::make_shared<popup::Snapshot>(*Fixture(@"hall"));
  for(unsigned i=5;i<11;++i)frame->state.cells[i].visible=false;
  RFCommandPopup* panel=[RFCommandPopup new];std::vector<refrozen::ios::Rect> avoid;
  for(BOOL worker:{NO,YES}){
   frame->worker=worker;
   if(worker){frame->state.cells[0].command[2]=0x68686f75;frame->state.cells[11].command[2]=851976;}
   [panel showSnapshot:frame anchor:CGPointMake(400,300) safe:CGRectMake(10,100,820,155) accent:UIColor.orangeColor avoid:avoid];
   Check(!panel.hidden&&Contains(CGRectMake(10,100,820,155),panel.frame),@"short screen keeps full labelled menu and close rail");
   UIButton* close=(UIButton*)Find(panel,@"rf.command.close");UIButton* page=(UIButton*)Find(panel,@"rf.command.page");
   Check(close.frame.origin.y==8&&CGRectGetMaxX(close.frame)==CGRectGetWidth(panel.bounds)-8&&close.bounds.size.width>=44&&close.bounds.size.height>=44,@"short screen close stays reachable in side rail");
   Check(panel.bounds.size.height==132,@"close does not reserve an extra row");
   if(worker)Check(!page.hidden&&Contains(panel.bounds,page.frame)&&[[page titleForState:UIControlStateNormal] containsString:@"1/2"],@"short screen retains worker page control");
   for(UIView* cell in panel.subviews)if(cell.tag>=0&&!cell.hidden){
    Check(cell.bounds.size.width==92&&cell.bounds.size.height==102&&Contains(panel.bounds,cell.frame),@"short screen preserves full command size");
    Check(!CGRectIntersectsRect(cell.frame,close.frame)&&(!worker||!CGRectIntersectsRect(cell.frame,page.frame)),@"side rail avoids command artwork and labels");
   }
  }
 });
 test(@"popup_raster_cache",^{
  auto base=std::make_shared<popup::Snapshot>(*Fixture(@"hall"));base->anchor={.5,.8};layout_test::frame=base;[c updateCommandPopup];
  RFCommandPopup* panel=c.commandPopup;Check(panel&&!panel.hidden,@"base popup visible for raster test");
  UIButton* cell=(UIButton*)Find(panel,@"rf.command.slot.0");
  UIImage* original=[cell imageForState:UIControlStateNormal];Check(original!=nil,@"base command image rendered");
  auto start=CACurrentMediaTime();unsigned replacements=0;
  for(unsigned i=0;i<120;++i){
   auto next=std::make_shared<popup::Snapshot>(*base);next->id+=i+1;
   next->bgra=std::make_shared<std::vector<uint8_t>>(*base->bgra);
   layout_test::frame=next;[c updateCommandPopup];
   replacements+=[cell imageForState:UIControlStateNormal]!=original;
  }
  result[@"base_120_refresh_ms"]=@((CACurrentMediaTime()-start)*1000);result[@"base_120_replaced_rasters"]=@(replacements);
  Check(replacements==0,@"unchanged base command pixels reuse artwork across new capture IDs");
  [cell sendActionsForControlEvents:UIControlEventTouchDown];[cell sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(layout_test::queuedFrame==layout_test::frame,@"cached art still dispatches freshest command lease");
  auto changed=std::make_shared<popup::Snapshot>(*base);changed->id+=200;
  changed->commands[0].name="Changed";changed->commands[0].costs[0]=73;layout_test::frame=changed;[c updateCommandPopup];
  Check([cell.accessibilityLabel isEqual:@"Changed"]&&[cell.accessibilityValue containsString:@"73"],@"cost and title refresh independently of cached artwork");
  auto pixels=std::make_shared<std::vector<uint8_t>>(*base->bgra);std::fill(pixels->begin(),pixels->end(),0x33);changed=std::make_shared<popup::Snapshot>(*changed);changed->bgra=pixels;changed->id++;layout_test::frame=changed;[c updateCommandPopup];
  Check([cell imageForState:UIControlStateNormal]!=original,@"changed command pixels refresh artwork");
  original=[cell imageForState:UIControlStateNormal];c.preferences[@"raceMode"]=@"manual";c.preferences[@"race"]=@3;[c updateCommandPopup];
  Check([cell imageForState:UIControlStateNormal]!=original,@"theme change refreshes command artwork");
  UIButton* close=(UIButton*)Find(panel,@"rf.command.close");
  Check(close.bounds.size.width>=44&&close.bounds.size.height>=44&&Contains(panel.bounds,close.frame),@"close target fits panel");
  for(UIView* view in panel.subviews)if(view!=close&&!view.hidden)Check(!CGRectIntersectsRect(close.frame,view.frame),@"close target avoids commands and page control");
  layout_test::frame=base;[c updateCommandPopup];Screen(self.window,@"menu-close");
  panel.english=!panel.english;changed=std::make_shared<popup::Snapshot>(*changed);changed->commands[0].name="";changed->commands[0].costs={0,0,0,0};
  std::vector<refrozen::ios::Rect> avoid;[panel showSnapshot:changed anchor:CGPointMake(500,700) safe:CGRectMake(0,0,1000,750) accent:UIColor.orangeColor avoid:avoid];
  Check([cell.accessibilityLabel isEqual:panel.english?@"Command 1":@"指令 1"]&&[((UILabel*)[cell viewWithTag:9102]).attributedText.string isEqual:panel.english?@"No cost":@"无消耗"],@"language change refreshes cached labels");
 });
#else
 test(@"close_production_popup",^{
  layout_test::prepare();[c updateCommandPopup];layout_test::memory[0x10164]=std::bit_cast<uint32_t>(-8.4f);layout_test::pick();layout_test::present();[c updateCommandPopup];
  auto selection=popup::latest()->state.selection;
  UIButton* close=(UIButton*)Find(c.commandPopup,@"rf.command.close");
  Check(close&&!close.hidden&&close.bounds.size.width>=44&&close.bounds.size.height>=44,@"overhead popup has reachable close button");
  const auto clicks=layout_test::clicks;
  [close sendActionsForControlEvents:UIControlEventTouchUpInside];
  for(unsigned i=0;i<6;++i){layout_test::present();[c updateCommandPopup];}
  Check(!c.commandPopup&&layout_test::clicks==clicks,@"close persists across captures without game commands");
  layout_test::pick();layout_test::present();[c updateCommandPopup];
  Check(c.commandPopup&&popup::latest()->state.selection==selection,@"deliberate same-unit repick reopens closed popup");
 });
#endif
 [c releaseInputs];result[@"failures"]=failures;result[@"passed"]=@(failures.count==0);result[@"game_runtime_tested"]=@NO;[self writeResult:result];
}
