// Included inside RFControls: bounded key/chord editor using the existing panel.
- (NSString*)customChordTitle:(NSString*)ident {
  const Action* action=ActionFor(ident);if(!action)return @"";
  unsigned mask=[self.preferences[@"keyModifiers"][ident] unsignedIntValue];
  NSMutableString* title=[NSMutableString string];
  if(mask&1)[title appendString:@"Ctrl+"];
  if(mask&2)[title appendString:@"Shift+"];
  if(mask&4)[title appendString:@"Alt+"];
  [title appendString:[self binding:*action]];return title;
}
// Keep the full chord in the editor/accessibility; fit the separate icon label.
- (NSString*)customButtonTitle:(NSString*)ident {
  const Action* action=ActionFor(ident);if(!action)return @"";
  NSString* key=[self binding:*action];
  NSDictionary* shortKeys=@{@"INSERT":@"Ins",@"DELETE":@"Del",@"PAGEUP":@"PgUp",@"PAGEDOWN":@"PgDn",
    @"BACKSPACE":@"⌫",@"RETURN":@"↵",@"ESCAPE":@"Esc",@"SPACE":@"Space",
    @"UP":@"↑",@"DOWN":@"↓",@"LEFT":@"←",@"RIGHT":@"→",@"NUMENTER":@"N↵"};
  NSString* primary=shortKeys[key]?:key;
  if([primary hasPrefix:@"NUM"])primary=[@"N" stringByAppendingString:[primary substringFromIndex:3]];
  unsigned mask=[self.preferences[@"keyModifiers"][ident] unsignedIntValue];
  NSMutableString* prefix=[NSMutableString string];
  if(mask&1)[prefix appendString:@"⌃"];
  if(mask&2)[prefix appendString:@"⇧"];
  if(mask&4)[prefix appendString:@"⌥"];
  return prefix.length?[NSString stringWithFormat:@"%@ %@",prefix,primary]:primary;
}
- (void)editModifier:(UIButton*)sender {
  NSString* ident=sender.accessibilityValue;
  if(!CustomKeyID(ident)||(sender.tag!=1&&sender.tag!=2&&sender.tag!=4))return;
  unsigned mask=[self.preferences[@"keyModifiers"][ident] unsignedIntValue];
  self.preferences[@"keyModifiers"][ident]=@(mask^unsigned(sender.tag));
  [self save];[self editBinding:sender];
}
// Reuse the eight registered actions: no unbounded allocations or new input path.
- (void)customControlsSettings {
  [self settingsSection:[self cheatText:@"自定义按键" english:@"Custom buttons"] full:NO columns:1];
  BOOL available=NO;
  for(int i=1;i<=8;++i){
    NSString* ident=[NSString stringWithFormat:@"custom%d",i];
    BOOL hidden=[self.preferences[@"hiddenIcons"][ident] boolValue];available|=hidden;
    if(hidden&&!self.preferences[@"bindings"][ident]&&!self.preferences[@"customIcons"][ident])continue;
    NSString* title=[NSString stringWithFormat:@"%d · %@%@",i,[self customChordTitle:ident],hidden?[self cheatText:@" · 隐藏" english:@" · Hidden"]:@""];
    UIButton* edit=[self settingButton:title y:0 action:@selector(editBinding:)];edit.accessibilityValue=ident;
    edit.accessibilityIdentifier=[@"rf.touch.custom.edit." stringByAppendingString:ident];
  }
  UIButton* add=[self settingButton:[self cheatText:@"添加自定义按键" english:@"Add custom button"] y:0 action:@selector(addCustomControl:)];
  add.accessibilityIdentifier=@"rf.touch.custom.add";add.enabled=available;
  if(!available)[self label:[self cheatText:@"已使用全部 8 个自定义按键" english:@"All 8 custom buttons are in use"] y:0 height:28];
}
- (void)addCustomControl:(UIButton*)sender {
  for(int i=1;i<=8;++i){
    NSString* ident=[NSString stringWithFormat:@"custom%d",i];
    if(![self.preferences[@"hiddenIcons"][ident] boolValue])continue;
    [self releaseInputs];[self setControl:ident visible:YES];
    self.preferences[@"hideControls"]=@NO;self.collapsed=NO;[self save];
    UIButton* edit=[UIButton new];edit.accessibilityValue=ident;[self editBinding:edit];return;
  }
}
- (void)customVisibilityChanged:(UIButton*)sender {
  if(sender.tag<1||sender.tag>8)return;
  NSString* ident=[NSString stringWithFormat:@"custom%ld",(long)sender.tag];
  [self releaseInputs];[self setControl:ident visible:[self.preferences[@"hiddenIcons"][ident] boolValue]];
  UIButton* edit=[UIButton new];edit.accessibilityValue=ident;[self editBinding:edit];
}
- (void)customIconChanged:(UIButton*)sender {
  NSString* ident=sender.accessibilityValue;NSArray* choices=CustomIconChoices();
  if(!CustomKeyID(ident)||sender.tag<0||sender.tag>=NSInteger(choices.count))return;
  self.preferences[@"customIcons"][ident]=choices[sender.tag];[self save];[self editBinding:sender];
}
- (void)editBinding:(UIButton*)sender {
  NSString* ident=sender.accessibilityValue;if(!ActionFor(ident))return;
  CGFloat offset=self.settingsKeyEditor?self.panelScroll.contentOffset.y:0;
  if(!self.settingsKeyEditor)self.settingsOffsets[@(self.settingsPage)]=@(self.panelScroll.contentOffset.y);
  self.settingsKeyEditor=YES;self.settingsSections=[NSMutableArray array];self.settingsLayoutSize=CGSizeZero;
  [self.panelScroll.subviews makeObjectsPerformSelector:@selector(removeFromSuperview)];
  [self settingsSection:@"" full:YES columns:1];
  BOOL custom=CustomKeyID(ident);
  NSString* title=[self.preferences[@"language"] isEqual:@"en"]?@"Choose key":@"选择新按键";
  if(custom)title=[title stringByAppendingFormat:@" · %@",[self customChordTitle:ident]];
  UILabel* heading=[self label:title y:4 height:28];heading.accessibilityIdentifier=@"rf.touch.key.heading";
  [self settingButton:@"返回设置" y:38 action:@selector(buildSettings)];
  CGFloat top=92;
  if(custom){
    [self settingsSection:@"" full:YES columns:3];
    unsigned mask=[self.preferences[@"keyModifiers"][ident] unsignedIntValue];
    NSArray* names=@[@"Ctrl",@"Shift",@"Alt"];
    for(unsigned i=0;i<3;++i){
      UIButton* toggle=[self settingButton:names[i] y:92 action:@selector(editModifier:)];
      toggle.frame=CGRectMake(4+i*260,92,250,44);toggle.tag=1u<<i;toggle.accessibilityValue=ident;
      toggle.accessibilityIdentifier=[@"rf.touch.key.modifier." stringByAppendingString:names[i]];
      toggle.selected=bool(mask&(1u<<i));toggle.accessibilityTraits|=toggle.selected?UIAccessibilityTraitSelected:0;
      if(toggle.selected)[self selectSettingButton:toggle];
    }
    [self settingsSection:[self cheatText:@"图标样式" english:@"Icon style"] full:YES columns:3];
    NSArray* choices=CustomIconChoices();
    NSArray* titles=@[[self cheatText:@"键盘" english:@"Keyboard"],[self cheatText:@"战斗" english:@"Combat"],[self cheatText:@"技能" english:@"Ability"],[self cheatText:@"物品" english:@"Item"],[self cheatText:@"建造" english:@"Build"],[self cheatText:@"英雄" english:@"Hero"],[self cheatText:@"任务" english:@"Quest"],[self cheatText:@"生命" english:@"Health"]];
    NSString* selected=self.preferences[@"customIcons"][ident]?:@"custom1";
    for(NSUInteger i=0;i<choices.count;++i){
      UIButton* icon=[self settingButton:titles[i] y:0 action:@selector(customIconChanged:)];icon.tag=i;icon.accessibilityValue=ident;
      icon.accessibilityIdentifier=[@"rf.touch.key.icon." stringByAppendingString:choices[i]];
      [icon setImage:RFRoundBadgeArtwork([self race],RFTouchBadgeIndex(choices[i]),CGSizeMake(36,36),[self accent],[self surface]) forState:UIControlStateNormal];
      if([selected isEqual:choices[i]])[self selectSettingButton:icon];
    }
    [self settingsSection:@"" full:YES columns:1];
    [self settingToggle:[self cheatText:@"在屏幕上显示" english:@"Show on screen"] ident:@"rf.touch.key.visible" on:![self.preferences[@"hiddenIcons"][ident] boolValue] tag:[[ident substringFromIndex:6] integerValue] action:@selector(customVisibilityChanged:)];
    BOOL chinese=![self.preferences[@"language"] isEqual:@"en"];
    UILabel* help=[self label:chinese?@"可组合 Ctrl / Shift / Alt；轻点一次发送组合键。长按悬浮键编辑布局。":@"Combine Ctrl / Shift / Alt. Tap once to send the chord; hold a floating key to edit its layout." y:144 height:52];
    help.accessibilityIdentifier=@"rf.touch.key.help";top=204;
  }
  [self settingsSection:@"" full:YES columns:6];
  unsigned index=0;
  for(auto k:keys){
    UIButton* b=[self settingButton:@(k.name) y:top+(index/4)*52 action:@selector(bind:)];
    b.accessibilityValue=ident;b.accessibilityIdentifier=[@"rf.touch.key." stringByAppendingString:@(k.name)];
    b.frame=CGRectMake(4+(index%4)*195,top+(index/4)*52,185,44);++index;
  }
  [self layoutSettings];self.panelScroll.contentOffset=CGPointMake(0,MIN(offset,MAX(0,self.panelScroll.contentSize.height-self.panelScroll.bounds.size.height)));
  [self setNeedsLayout];
}
