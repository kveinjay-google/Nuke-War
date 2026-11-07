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
- (void)editBinding:(UIButton*)sender {
  NSString* ident=sender.accessibilityValue;if(!ActionFor(ident))return;
  [self.panelScroll.subviews makeObjectsPerformSelector:@selector(removeFromSuperview)];
  BOOL custom=CustomKeyID(ident);
  NSString* title=[self.preferences[@"language"] isEqual:@"en"]?@"Choose key":@"选择新按键";
  if(custom)title=[title stringByAppendingFormat:@" · %@",[self customChordTitle:ident]];
  UILabel* heading=[self label:title y:4 height:28];heading.accessibilityIdentifier=@"rf.touch.key.heading";
  [self settingButton:@"返回设置" y:38 action:@selector(buildSettings)];
  CGFloat top=92;
  if(custom){
    unsigned mask=[self.preferences[@"keyModifiers"][ident] unsignedIntValue];
    NSArray* names=@[@"Ctrl",@"Shift",@"Alt"];
    for(unsigned i=0;i<3;++i){
      UIButton* toggle=[self settingButton:names[i] y:92 action:@selector(editModifier:)];
      toggle.frame=CGRectMake(4+i*260,92,250,44);toggle.tag=1u<<i;toggle.accessibilityValue=ident;
      toggle.accessibilityIdentifier=[@"rf.touch.key.modifier." stringByAppendingString:names[i]];
      toggle.selected=bool(mask&(1u<<i));toggle.accessibilityTraits|=toggle.selected?UIAccessibilityTraitSelected:0;
      toggle.layer.borderWidth=toggle.selected?3:1;
    }
    BOOL chinese=![self.preferences[@"language"] isEqual:@"en"];
    UILabel* help=[self label:chinese?@"可组合 Ctrl / Shift / Alt；轻点一次发送组合键。长按悬浮键编辑布局。":@"Combine Ctrl / Shift / Alt. Tap once to send the chord; hold a floating key to edit its layout." y:144 height:52];
    help.accessibilityIdentifier=@"rf.touch.key.help";top=204;
  }
  unsigned index=0;
  for(auto k:keys){
    UIButton* b=[self settingButton:@(k.name) y:top+(index/4)*52 action:@selector(bind:)];
    b.accessibilityValue=ident;b.accessibilityIdentifier=[@"rf.touch.key." stringByAppendingString:@(k.name)];
    b.frame=CGRectMake(4+(index%4)*195,top+(index/4)*52,185,44);++index;
  }
  self.panelScroll.contentSize=CGSizeMake(780,top+((index+3)/4)*52+12);
}
