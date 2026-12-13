// Production UIKit/guest-owner boundary. Synthetic memory and UITouch delivery
// are explicit fixtures; these tests do not certify physical gameplay.
- (void)runInventory {
 NSMutableDictionary* result=[NSMutableDictionary dictionary];
 [NSUserDefaults.standardUserDefaults removeObjectForKey:kPreferences];
 TestControls* c=[[TestControls alloc]initWithWindow:nullptr frame:self.window.bounds];
 [self.window addSubview:c];c.gameplayVisible=YES;c.gameView=self.window.rootViewController.view;c.sdlID=1;
 c.preferences[@"language"]=[NSLocale.preferredLanguages.firstObject hasPrefix:@"zh"]?@"zh":@"en";
 TestHeldGesture* gesture=[[TestHeldGesture alloc]initWithOwner:c];c.gameGesture=gesture;[self.window addGestureRecognizer:gesture];
 TestFinger* finger=[TestFinger new];finger.time=10;finger.point=CGPointMake(c.bounds.size.width*.55,c.bounds.size.height*.77);
 void(^finish)(void)=^{[self.window removeGestureRecognizer:gesture];c.gameGesture=nil;layout_test::liveWindow=false;[self writeResult:result];};
 @try {
  layout_test::presentation={2360,1640,2360,1640,{0,0,2360,1640}};
  layout_test::liveWindow=true;layout_test::prepare();[c updateCommandPopup];layout_test::inventory();layout_test::present();
  const auto clicks=layout_test::clicks;
  [gesture touchesBegan:[NSSet setWithObject:finger] withEvent:nil];finger.time+=.1;
  [gesture touchesEnded:[NSSet setWithObject:finger] withEvent:nil];layout_test::dispatch();
  Check(layout_test::clicks==clicks+1&&layout_test::originalButton==1,@"inventory tap uses original left slot without world output");
  [c updateCommandPopup];Check(!c.inventoryTargetHint,@"instant item never creates UIKit target hint");
  // Retain hold-drag to world and another original slot at fitted coordinates.
  for(auto destination:{CGPointMake(.5,.5),CGPointMake(.59,.77)}) {
   layout_test::memory[0x11b4]=0x9000;layout_test::present();[gesture reset];
   finger.point=CGPointMake(c.bounds.size.width*.55,c.bounds.size.height*.77);finger.time+=2;
   [gesture touchesBegan:[NSSet setWithObject:finger] withEvent:nil];finger.time+=.65;
   finger.point=CGPointMake(c.bounds.size.width*destination.x,c.bounds.size.height*destination.y);
   [gesture touchesMoved:[NSSet setWithObject:finger] withEvent:nil];[gesture touchesEnded:[NSSet setWithObject:finger] withEvent:nil];
   const auto taps=layout_test::targetTaps;layout_test::dispatch();layout_test::present();layout_test::dispatch();
   Check(layout_test::targetTaps==taps+1&&fabs(layout_test::targetX-destination.x)<1e-5&&fabs(layout_test::targetY-destination.y)<1e-5,@"inventory hold drag retains original world and slot targets");
  }
  // Real delayed hold callback: not a direct call to the new panel method.
  layout_test::memory[0x11b4]=0x9000;layout_test::present();[gesture reset];
  finger.time=100;finger.point=CGPointMake(c.bounds.size.width*.55,c.bounds.size.height*.77);
  layout_test::inputEvents.clear();[gesture touchesBegan:[NSSet setWithObject:finger] withEvent:nil];
 }@catch(NSException* e){result[@"passed"]=@NO;result[@"failure"]=e.reason;finish();return;}
 const auto holdClicks=layout_test::clicks;
 dispatch_after(dispatch_time(DISPATCH_TIME_NOW,700*NSEC_PER_MSEC),dispatch_get_main_queue(),^{
  @try {
   layout_test::dispatch();
   result[@"hold_debug"]=@{@"events":@(layout_test::inputEvents.size()),@"clicks":@(layout_test::clicks),@"before":@(holdClicks),@"panel":@(c.inventoryActions!=nil),@"hit":@(bool([c inventoryAt:finger.point])),@"gestureState":@(gesture.state)};
   Check(std::count_if(layout_test::inputEvents.begin(),layout_test::inputEvents.end(),[](const SDL_Event& e){return e.type==SDL_EVENT_MOUSE_MOTION&&e.motion.which==recomp::hle::nativeHUDPointer&&e.motion.state==0;})==1&&layout_test::clicks==holdClicks,@"inventory delayed hold hovers without clicking");
   finger.time=100.7;[gesture touchesEnded:[NSSet setWithObject:finger] withEvent:nil];layout_test::dispatch();
   Check(layout_test::clicks==holdClicks,@"inventory held release never arms drop");
   Check(c.inventoryActions&&Find(c.inventoryActions,@"rf.inventory.drop"),@"inventory hold offers explicit drop give actions");
   Screen(self.window,@"inventory-actions");
   [(UIButton*)Find(c.inventoryActions,@"rf.inventory.use") sendActionsForControlEvents:UIControlEventTouchUpInside];layout_test::dispatch();
   Check(layout_test::clicks==holdClicks+1&&layout_test::originalButton==1&&!c.inventoryActions,@"inventory action bar uses original left click");
   layout_test::present();auto hit=popup::surfaceInventory({.55,.77});Check(bool(hit),@"item remains available after use fixture");
   [c showInventoryActions:*hit];
   // All supported landscape sizes retain touch-sized, nonoverlapping targets.
   for(NSValue* size in @[[NSValue valueWithCGSize:CGSizeMake(667,375)],[NSValue valueWithCGSize:CGSizeMake(1194,834)]]) {
    c.frame=(CGRect){CGPointZero,size.CGSizeValue};[c setNeedsLayout];[c layoutIfNeeded];[c layoutInventoryPanels];
    Check(Contains([c safeRect],c.inventoryActions.frame),@"inventory actions fit phone and tablet safe area");
    Check(CGRectGetMinY(c.inventoryActions.frame)>=[c utilityTop]+8,@"inventory actions clear game top bar");
    for(UIView* other in c.subviews)if([other isKindOfClass:UIButton.class]&&!other.hidden&&other.alpha>.01)
      {if(CGRectIntersectsRect(c.inventoryActions.frame,other.frame))result[@"collision_debug"]=@{@"bar":NSStringFromCGRect(c.inventoryActions.frame),@"other":NSStringFromCGRect(other.frame),@"id":other.accessibilityIdentifier?:@"nil",@"bounds":NSStringFromCGRect(c.bounds)};
       Check(!CGRectIntersectsRect(c.inventoryActions.frame,other.frame),@"inventory action bar clears floating buttons");}
    for(UIView* button in c.inventoryActions.subviews)Check(Contains(c.inventoryActions.bounds,button.frame)&&button.bounds.size.height>=44,@"inventory action targets fit panel");
    Check(!CGRectIntersectsRect(c.inventoryActions.subviews[0].frame,c.inventoryActions.subviews[1].frame),@"inventory action buttons never overlap");
   }
   c.frame=self.window.bounds;[c setNeedsLayout];[c layoutIfNeeded];[c layoutInventoryPanels];
   [(UIButton*)Find(c.inventoryActions,@"rf.inventory.drop") sendActionsForControlEvents:UIControlEventTouchUpInside];layout_test::dispatch();
   Check(layout_test::clicks==holdClicks+2&&layout_test::originalButton==3&&!c.inventoryActions,@"inventory action bar drop uses original right click");
   layout_test::present();[c updateCommandPopup];
   Check(c.inventoryTargetHint&&popup::inventoryTargetAction()==3,@"inventory targeting hint requires original controller");
   Screen(self.window,@"inventory-target");layout_test::keyEdges.clear();const auto selected=layout_test::memory[0x7010];
   [(UIButton*)Find(c.inventoryTargetHint,@"rf.inventory.cancel") sendActionsForControlEvents:UIControlEventTouchUpInside];
   Check(layout_test::keyEdges.size()==2&&layout_test::keyEdges[0].key.scancode==SDL_SCANCODE_ESCAPE&&layout_test::keyEdges[0].key.down&&layout_test::keyEdges[1].key.scancode==SDL_SCANCODE_ESCAPE&&!layout_test::keyEdges[1].key.down,@"inventory cancel sends exactly one Escape pair");
   Check(!c.inventoryTargetHint&&selected==layout_test::memory[0x7010],@"inventory cancel preserves selected hero");
   layout_test::memory[0x11b4]=0x9000;[c updateCommandPopup];layout_test::present();hit=popup::surfaceInventory({.55,.77});Check(bool(hit),@"inventory restored after cancellation");
   [c showInventoryActions:*hit];layout_test::memory[0x40074]++;layout_test::present();[c updateCommandPopup];
   Check(!c.inventoryActions,@"replaced inventory item dismisses stale action bar");
   [c showInventoryActions:*hit];const auto staleClicks=layout_test::clicks;[c useInspectedItem];layout_test::dispatch();
   Check(!c.inventoryActions&&layout_test::clicks==staleClicks,@"stale action button never activates replacement item");
   // Delayed inspection must independently revalidate item identity too.
   layout_test::inventory();layout_test::present();[gesture reset];finger.time=102;
   [gesture touchesBegan:[NSSet setWithObject:finger] withEvent:nil];layout_test::memory[0x40074]++;layout_test::present();layout_test::inputEvents.clear();
  }@catch(NSException* e){result[@"passed"]=@NO;result[@"failure"]=e.reason;finish();return;}
  const auto staleHoldClicks=layout_test::clicks;
  dispatch_after(dispatch_time(DISPATCH_TIME_NOW,700*NSEC_PER_MSEC),dispatch_get_main_queue(),^{
   @try {
    layout_test::dispatch();
    Check(layout_test::inputEvents.empty()&&layout_test::clicks==staleHoldClicks&&!c.inventoryActions,@"inventory hold rechecks complete identity");
    finger.time=102.7;[gesture touchesEnded:[NSSet setWithObject:finger] withEvent:nil];layout_test::dispatch();
    Check(layout_test::clicks==staleHoldClicks,@"stale inventory release never drops");
    c.settingsPage=4;[c buildSettings];[c layoutIfNeeded];
    UILabel* help=(UILabel*)Find(c.panel,@"rf.touch.help.body.inventory");
    const BOOL en=[c.preferences[@"language"] isEqual:@"en"];
    Check(help&&[help.text containsString:en?@"Drop / Give":@"丢弃／转交"]&&[help.text containsString:en?@"Cancel":@"取消"],@"in-game inventory help explains explicit actions and cancellation");
    [c.panelScroll scrollRectToVisible:help.frame animated:NO];Screen(self.window,@"inventory-help");
    result[@"passed"]=@YES;result[@"production_inventory_actions"]=@YES;result[@"physical_gameplay"]=@NO;
   }@catch(NSException* e){result[@"passed"]=@NO;result[@"failure"]=e.reason;}
   finish();
  });
 });
}
