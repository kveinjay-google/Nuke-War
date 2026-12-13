// Drag feedback is noninteractive: the captured inventory gesture owns input.
- (void)endInventoryDrag { [self.inventoryDragHint removeFromSuperview];self.inventoryDragHint=nil; }
- (void)updateInventoryDrag:(CGPoint)point origin:(CGPoint)origin {
  if(std::hypot(point.x-origin.x,point.y-origin.y)<=8){[self endInventoryDrag];return;}
  if(!self.inventoryDragHint){
    UILabel* label=[UILabel new];label.userInteractionEnabled=NO;
    label.font=[UIFont boldSystemFontOfSize:16];label.textColor=UIColor.whiteColor;
    label.backgroundColor=[self surface];label.textAlignment=NSTextAlignmentCenter;
    label.layer.cornerRadius=10;label.clipsToBounds=YES;
    label.text=[self inventoryEnglish]?@"Release on ground / unit / shop · Return to cancel":@"松到地面／单位／商店 · 拖回取消";
    self.inventoryDragHint=label;[self addSubview:label];
  }
  CGRect safe=[self safeRect];CGFloat w=MIN(360,safe.size.width-16);
  CGFloat x=MAX(CGRectGetMinX(safe)+8,MIN(point.x-w/2,CGRectGetMaxX(safe)-w-8));
  self.inventoryDragHint.frame=CGRectMake(x,MAX(CGRectGetMinY(safe)+8,MIN(point.y-64,CGRectGetMaxY(safe)-52)),w,44);
  self.inventoryDragHint.adjustsFontSizeToFitWidth=YES;
  [self bringSubviewToFront:self.inventoryDragHint];
}
// Included inside RFControls. These controls request original inventory clicks;
// UIKit never changes item ownership, charges or the selected unit's inventory.
- (BOOL)inventoryEnglish { return [[self text:@"技能"] isEqual:@"Skills"]; }
- (UIButton*)inventoryButton:(NSString*)title identifier:(NSString*)identifier action:(SEL)action {
  UIButton* button=[UIButton buttonWithType:UIButtonTypeSystem];
  [button setTitle:title forState:UIControlStateNormal];
  [button setTitleColor:[self accent] forState:UIControlStateNormal];
  button.titleLabel.font=[UIFont boldSystemFontOfSize:16];
  button.titleLabel.adjustsFontSizeToFitWidth=YES;button.titleLabel.minimumScaleFactor=.8;
  button.accessibilityIdentifier=identifier;
  [button addTarget:self action:action forControlEvents:UIControlEventTouchUpInside];
  return button;
}
- (void)dismissInventoryActions {
  [self.inventoryActions removeFromSuperview];self.inventoryActions=nil;_inspectedItem.reset();
}
- (void)showInventoryActions:(const popup::InventoryHit&)hit {
  [self dismissInventoryActions];_inspectedItem=hit;
  UIView* bar=[UIView new];bar.backgroundColor=[self surface];bar.layer.cornerRadius=12;
  bar.layer.borderColor=[self accent].CGColor;bar.layer.borderWidth=1;
  bar.accessibilityIdentifier=@"rf.inventory.actions";
  const BOOL en=[self inventoryEnglish];
  [bar addSubview:[self inventoryButton:en?@"Use":@"使用" identifier:@"rf.inventory.use" action:@selector(useInspectedItem)]];
  [bar addSubview:[self inventoryButton:en?@"Drop / Give":@"丢弃／转交" identifier:@"rf.inventory.drop" action:@selector(dropInspectedItem)]];
  UIButton* close=[self inventoryButton:@"×" identifier:@"rf.inventory.close" action:@selector(dismissInventoryActions)];
  close.accessibilityLabel=en?@"Close item actions":@"关闭物品操作";[bar addSubview:close];
  self.inventoryActions=bar;[self addSubview:bar];[self layoutInventoryPanels];
}
- (void)performInspectedItem:(int)button {
  if(!_inspectedItem)return;
  auto fresh=popup::refreshInventory(*_inspectedItem);
  if(!fresh){[self dismissInventoryActions];return;}
  if(popup::queueInventory(*fresh,self.sdlID,std::nullopt,button)){
    self.commandMode=NO;self.forceBoxSelection=NO;[self dismissInventoryActions];
  }
}
- (void)useInspectedItem { [self performInspectedItem:1]; }
- (void)dropInspectedItem { [self performInspectedItem:3]; }
- (void)cancelInventoryTarget {
  // Escape cancels the current target without deselecting or cancelling a
  // selected building. Unlike a generic Cancel, this never issues a second action.
  [self releaseInputs];[self sendKey:SDL_SCANCODE_ESCAPE down:YES];[self sendKey:SDL_SCANCODE_ESCAPE down:NO];
  self.commandMode=NO;self.forceBoxSelection=NO;
}
- (void)layoutInventoryPanels {
  CGRect safe=[self safeRect];CGFloat width=MIN(400,MAX(0,safe.size.width-24));
  CGFloat top=MAX(CGRectGetMinY(safe)+12,[self utilityTop]+12);
  auto reserved=[self reservedControlRects];
  for(UIView* control in self.subviews){
    if(control.hidden||control.alpha<.01||![control isKindOfClass:UIButton.class])continue;
    const auto f=CGRectInset(control.frame,-6,-6);
    reserved.push_back({f.origin.x,f.origin.y,f.size.width,f.size.height});
  }
  for(UIView* bar in @[self.inventoryActions?:[NSNull null],self.inventoryTargetHint?:[NSNull null]]){
    if(![bar isKindOfClass:UIView.class])continue;
    auto center=avoidReserved({CGRectGetMidX(safe),top+28},
      {safe.origin.x,top,safe.size.width,MAX(56,CGRectGetMaxY(safe)-top)},width,56,reserved);
    while(!center&&width>240){
      width=MAX(240,width-40);
      center=avoidReserved({CGRectGetMidX(safe),top+28},
        {safe.origin.x,top,safe.size.width,MAX(56,CGRectGetMaxY(safe)-top)},width,56,reserved);
    }
    bar.frame=CGRectMake((center?center->x: CGRectGetMidX(safe))-width/2,
      (center?center->y:MIN(top+28,CGRectGetMaxY(safe)-40))-28,width,56);
    if(bar==self.inventoryActions){
      bar.subviews[0].frame=CGRectMake(8,6,(width-76)*.38,44);
      bar.subviews[1].frame=CGRectMake(16+(width-76)*.38,6,(width-76)*.62-8,44);
      bar.subviews[2].frame=CGRectMake(width-52,6,44,44);
    }else{
      bar.subviews[0].frame=CGRectMake(14,4,width-102,48);
      bar.subviews[1].frame=CGRectMake(width-84,6,76,44);
    }
    [self bringSubviewToFront:bar];
  }
}
- (void)updateInventoryActions:(BOOL)enabled {
  if(!enabled){[self dismissInventoryActions];}
  else if(_inspectedItem&&!popup::refreshInventory(*_inspectedItem)){[self dismissInventoryActions];}
  const int action=enabled?popup::inventoryTargetAction():0;
  if(action!=self.inventoryHintAction){
    self.inventoryHintAction=action;[self.inventoryTargetHint removeFromSuperview];self.inventoryTargetHint=nil;
    if(action){
      [self dismissInventoryActions];
      UIView* bar=[UIView new];bar.backgroundColor=[self surface];bar.layer.cornerRadius=12;
      bar.accessibilityIdentifier=@"rf.inventory.target";
      UILabel* label=[UILabel new];label.font=[UIFont systemFontOfSize:15 weight:UIFontWeightMedium];
      label.textColor=UIColor.whiteColor;label.numberOfLines=2;
      label.text=action==1?([self inventoryEnglish]?@"Tap the item's target":@"点击物品的使用目标"):
        ([self inventoryEnglish]?@"Tap ground, a unit or shop":@"点击地面、接收单位或商店");
      [bar addSubview:label];
      [bar addSubview:[self inventoryButton:[self inventoryEnglish]?@"Cancel":@"取消" identifier:@"rf.inventory.cancel" action:@selector(cancelInventoryTarget)]];
      self.inventoryTargetHint=bar;[self addSubview:bar];
    }
  }
  [self layoutInventoryPanels];
}
