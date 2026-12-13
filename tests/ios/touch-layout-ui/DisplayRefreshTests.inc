// Execute production display updates with bounded counters at UIKit boundaries.
// No guest gameplay or physical input acceptance is inferred from this fixture.
- (void)runDisplayRefresh {
 NSMutableDictionary* result=[NSMutableDictionary dictionary];
 @try {
  [NSUserDefaults.standardUserDefaults removeObjectForKey:kPreferences];
  TestControls* c=[[TestControls alloc]initWithWindow:nullptr frame:self.window.bounds];
  [self.window addSubview:c];c.gameView=self.window.rootViewController.view;c.gameplayVisible=YES;
  c.preferences[@"language"]=[NSLocale.preferredLanguages.firstObject hasPrefix:@"zh"]?@"zh":@"en";
  auto hero=std::make_shared<popup::Snapshot>(*Fixture(@"worker"));
  hero->hero=true;hero->world={0,.06,1,.72};hero->heroOrigin=popup::Point{.5,.4};
  hero->state.selection.count=1;hero->state.selection.units[0]={0x7000,21,42};
  for(unsigned i=0;i<12;++i){hero->state.cells[i].visible=i>=8;hero->state.cells[i].words[10]=i+1;hero->state.cells[i].command[2]=852100+i;}
  layout_test::frame=hero;[c updateCommandPopup];[c layoutIfNeeded];
  Check(c.heroDock!=nil&&layout_test::enabled,@"visible hero establishes display refresh fixture");
  for(unsigned reason=0;reason<4;++reason){
   if(reason==0)c.hidden=YES;
   if(reason==1)c.gameplayVisible=NO;
   if(reason==2)c.editingLayout=YES;
   if(reason==3)c.panel=[UIView new];
   [c updateCommandPopup];[c layoutIfNeeded];
   Check(!layout_test::enabled&&!c.heroDock&&!c.commandPopup,@"suspended display clears live commands on first tick");
   const auto geometry=c.reservedQueryCount,inventory=c.inventoryRefreshCount,movement=c.movementRefreshCount;
   for(unsigned tick=0;tick<120;++tick)[c updateCommandPopup];
   Check(c.reservedQueryCount==geometry,@"suspended display avoids repeated reserved queries");
   Check(c.inventoryRefreshCount==inventory&&c.movementRefreshCount==movement,@"suspended display avoids repeated action refresh");
   // The next visible tick must read the new snapshot, not a suspended result.
   auto changed=std::make_shared<popup::Snapshot>(*hero);changed->id+=reason+1;
   layout_test::frame=changed;
   c.hidden=NO;c.gameplayVisible=YES;c.editingLayout=NO;c.panel=nil;
   [c updateCommandPopup];
   Check(layout_test::enabled&&c.heroDock&&c.reservedQueryCount>geometry&&c.inventoryRefreshCount==inventory+1&&c.movementRefreshCount==movement+1,
     @"visible display resumes fresh geometry and action refresh on next tick");
  }
  // Hidden fixed shortcuts do not disable direct finger inventory/commands.
  c.collapsed=YES;c.hardwareKeyboard=YES;c.hardwareMouse=YES;[c updateCommandPopup];
  const auto inventory=c.inventoryRefreshCount,movement=c.movementRefreshCount;
  for(unsigned tick=0;tick<120;++tick)[c updateCommandPopup];
  Check(layout_test::enabled&&c.inventoryRefreshCount==inventory+120&&c.movementRefreshCount==movement+120,
    @"collapsed hardware controls retain direct touch sampling every tick");
  result[@"suspended_ticks"]=@480;result[@"passed"]=@YES;result[@"display_refresh_fixture"]=@YES;result[@"physical_gameplay"]=@NO;
 }@catch(NSException* e){result[@"passed"]=@NO;result[@"failure"]=e.reason;}
 [self writeResult:result];
}
