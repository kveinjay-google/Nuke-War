// Native controls stay at UIKit resolution. The game's framebuffer changes
// on its next launch, through a one-shot registry transaction, not while playing.
- (DisplaySize)graphicsNativeSize {
  UIScreen* screen=self.window.screen?:UIScreen.mainScreen;
  // The active game window can occupy a different area on each Duo display.
  CGSize points=self.gameView.bounds.size;
  CGSize pixels=screen.nativeBounds.size;
  if(points.width>0 && points.height>0){
    pixels=CGSizeMake(std::round(points.width*screen.nativeScale),
                      std::round(points.height*screen.nativeScale));
  }
  return landscapeDisplay(int(pixels.width),int(pixels.height));
}
- (void)chooseGraphics:(UIButton*)sender {
  const int percent=int(sender.tag);if(!graphics::validPercent(percent))return;
  const auto target=graphics::scaled([self graphicsNativeSize],percent);
  const auto current=recomp::gfx::LastPresentation();
  if(current.src_w==target.width&&current.src_h==target.height)graphics::cancel(NSUserDefaults.standardUserDefaults);
  else graphics::select(NSUserDefaults.standardUserDefaults,percent);
  [self buildSettings];
}
- (void)cancelGraphics {graphics::cancel(NSUserDefaults.standardUserDefaults);[self buildSettings];}
- (void)toggleAdvancedGraphics {self.graphicsAdvanced=!self.graphicsAdvanced;[self buildSettings];}
- (void)chooseTargetFPS:(UIButton*)sender {
  NSInteger fps=sender.tag;if(fps!=30&&fps!=60&&fps!=120)return;
  [NSUserDefaults.standardUserDefaults setInteger:fps forKey:@"NukeWar.TargetFPS"];
  recomp::hle::SetPresentationMaxFPS(int(fps));[self buildSettings];
}
- (void)chooseResolutionDraft:(UIButton*)sender {self.graphicsDraft=sender.tag;[self buildSettings];}
- (void)applyResolutionDraft {if(graphics::validPercent(int(self.graphicsDraft))){graphics::select(NSUserDefaults.standardUserDefaults,int(self.graphicsDraft));self.graphicsDraft=0;[self buildSettings];}}
- (void)toggleMetric:(RFSettingsToggle*)sender {
  NSArray* keys=@[@"metricFPS",@"metricCPU",@"metricRAM"];if(sender.tag<0||sender.tag>=3)return;
  for(NSString* key in keys)if(!self.preferences[key])self.preferences[key]=@([self.preferences[@"showPerformance"] boolValue]);
  self.preferences[keys[sender.tag]]=@(!sender.indicator.on);
  BOOL any=NO;for(NSString* key in keys){id v=self.preferences[key];any|=v?[v boolValue]:[self.preferences[@"showPerformance"] boolValue];}
  self.preferences[@"showPerformance"]=@(any);[self save];[self buildSettings];
}
- (void)toggleOriginalHUD:(RFSettingsToggle*)sender {sender.tag=5;[self runtimeOption:sender];}
- (void)buildGraphicsSettings {
  const auto native=[self graphicsNativeSize];const auto current=recomp::gfx::LastPresentation();
  const int pending=graphics::pending(NSUserDefaults.standardUserDefaults);
  int selected=pending;
  if(!pending)for(int percent:{100,80,60}){const auto s=graphics::scaled(native,percent);if(current.src_w==s.width&&current.src_h==s.height)selected=percent;}
  [self settingsSection:[self cheatText:@"画质" english:@"Quality"] full:NO columns:3];
  ((UIView*)self.settingsSections.lastObject[@"rows"][0]).accessibilityIdentifier=@"rf.graphics.heading.quality";
  NSArray* titles=@[[self cheatText:@"流畅" english:@"Smooth"],[self cheatText:@"均衡" english:@"Balanced"],[self cheatText:@"精致" english:@"Fine"]];
  const int presets[]={60,80,100};
  for(int i=0;i<3;++i){UIButton* b=[self settingButton:titles[i] y:0 action:@selector(chooseGraphics:)];b.tag=presets[i];b.accessibilityIdentifier=[NSString stringWithFormat:@"rf.graphics.preset.%d",presets[i]];if(selected==presets[i])[self selectSettingButton:b];}
  [self settingsSection:[self cheatText:@"分辨率" english:@"Resolution"] full:NO columns:2];
  ((UIView*)self.settingsSections.lastObject[@"rows"][0]).accessibilityIdentifier=@"rf.graphics.heading.resolution";
  const int choices[]={80,100,70,50};
  for(int i=0;i<4;++i){const auto size=graphics::scaled(native,choices[i]);NSString* title=i==0?[self cheatText:@"均衡分辨率" english:@"Balanced"]:i==1?[self cheatText:@"原生" english:@"Native"]:[NSString stringWithFormat:@"%d × %d",size.width,size.height];UIButton* b=[self settingButton:title y:0 action:@selector(chooseResolutionDraft:)];b.tag=choices[i];b.accessibilityIdentifier=[NSString stringWithFormat:@"rf.graphics.exact.%d",choices[i]];if((self.graphicsDraft?:selected)==choices[i])[self selectSettingButton:b];}
  UIButton* apply=[self settingButton:[self cheatText:@"应用" english:@"Apply"] y:0 action:@selector(applyResolutionDraft)];apply.accessibilityIdentifier=@"rf.graphics.apply";((RFSettingsButton*)apply).primaryAction=YES;apply.selected=NO;apply.enabled=self.graphicsDraft!=0;
  [self settingsSection:[self cheatText:@"目标帧率" english:@"Target FPS"] full:NO columns:3];
  ((UIView*)self.settingsSections.lastObject[@"rows"][0]).accessibilityIdentifier=@"rf.graphics.heading.fps";
  NSInteger cap=[NSUserDefaults.standardUserDefaults integerForKey:@"NukeWar.TargetFPS"];
  for(int fps:{30,60,120}){UIButton* b=[self settingButton:[NSString stringWithFormat:@"%d",fps] y:0 action:@selector(chooseTargetFPS:)];b.tag=fps;b.accessibilityIdentifier=[NSString stringWithFormat:@"rf.graphics.fps.%d",fps];b.selected=cap==fps;}
  [self settingsSection:[self cheatText:@"界面显示" english:@"Interface"] full:NO columns:1];
  ((UIView*)self.settingsSections.lastObject[@"rows"][0]).accessibilityIdentifier=@"rf.graphics.heading.interface";
  [self settingToggle:[self cheatText:@"原版HUD" english:@"Original HUD"] ident:@"rf.touch.option.hideHUD" on:![self.preferences[@"hideHUD"] boolValue] tag:5 action:@selector(toggleOriginalHUD:)];
  [self settingRuntimeOption:7];[self settingRuntimeOption:4];
  [self settingsSection:[self cheatText:@"性能监测" english:@"Monitoring"] full:NO columns:1];
  ((UIView*)self.settingsSections.lastObject[@"rows"][0]).accessibilityIdentifier=@"rf.graphics.heading.monitor";
  NSArray* keys=@[@"metricFPS",@"metricCPU",@"metricRAM"],*names=@[@"FPS",@"CPU",[self cheatText:@"内存" english:@"Memory"]];
  for(int i=0;i<3;++i){id value=self.preferences[keys[i]];BOOL on=[self.preferences[@"showPerformance"] boolValue]&&(!value||[value boolValue]);[self settingToggle:names[i] ident:[@"rf.graphics." stringByAppendingString:keys[i]] on:on tag:i action:@selector(toggleMetric:)];}
  [self settingsSection:@"" full:YES columns:1];
  NSString* actual=[NSString stringWithFormat:[self cheatText:@"当前：%d × %d" english:@"Current: %d × %d"],current.src_w,current.src_h];
  [self label:actual y:0 height:24].accessibilityIdentifier=@"rf.graphics.current";
  if(pending){const auto next=graphics::scaled(native,pending);[self label:[NSString stringWithFormat:[self cheatText:@"已保存：%d × %d · 重新打开应用后生效" english:@"Saved: %d × %d · Applies after reopening"],next.width,next.height] y:0 height:28].accessibilityIdentifier=@"rf.graphics.pending";[self settingButton:[self cheatText:@"保留当前画质" english:@"Keep current quality"] y:0 action:@selector(cancelGraphics)].accessibilityIdentifier=@"rf.graphics.cancel";}
}
- (void)layoutGraphicsReference {
  CGFloat w=self.panelScroll.bounds.size.width,s=w/1270.,h=MAX(self.panelScroll.bounds.size.height,880*s);
  auto place=[&](NSString* ident,CGFloat x,CGFloat y,CGFloat width,CGFloat height){for(UIView* v in self.panelScroll.subviews)if([v.accessibilityIdentifier isEqual:ident]){v.frame=CGRectMake(x*s,y*s,width*s,MAX(44,height*s));if([v isKindOfClass:UILabel.class])((UILabel*)v).font=[UIFont systemFontOfSize:MAX(18,36*s) weight:UIFontWeightSemibold];if([v isKindOfClass:UIButton.class])((UIButton*)v).titleLabel.font=[UIFont systemFontOfSize:MAX(17,32*s) weight:UIFontWeightMedium];break;}};
  for(NSDictionary* section in self.settingsSections)((UIView*)section[@"backdrop"]).hidden=YES;
  place(@"rf.graphics.heading.quality",46,28,530,60);place(@"rf.graphics.heading.resolution",674,28,540,60);
  int presets[]={60,80,100};for(int i=0;i<3;i++)place([NSString stringWithFormat:@"rf.graphics.preset.%d",presets[i]],46+i*180,110,180,78);
  place(@"rf.graphics.heading.fps",46,220,530,60);int rates[]={30,60,120};for(int i=0;i<3;i++)place([NSString stringWithFormat:@"rf.graphics.fps.%d",rates[i]],46+i*180,292,180,78);
  int choices[]={80,100,70,50};for(int i=0;i<4;i++)place([NSString stringWithFormat:@"rf.graphics.exact.%d",choices[i]],674+(i%2)*290,110+(i/2)*102,272,78);
  place(@"rf.graphics.apply",1022,332,210,64);
  place(@"rf.graphics.heading.interface",46,456,530,60);place(@"rf.graphics.heading.monitor",674,456,540,60);
  NSArray* left=@[@"rf.touch.option.hideHUD",@"rf.touch.option.popupEnabled",@"rf.touch.option.popupAutoHide"],*right=@[@"rf.graphics.metricFPS",@"rf.graphics.metricCPU",@"rf.graphics.metricRAM"];
  for(int i=0;i<3;i++){place(left[i],46,530+i*86,540,72);place(right[i],674,530+i*86,558,72);}
  place(@"rf.graphics.current",46,800,540,32);place(@"rf.graphics.pending",46,844,1150,44);place(@"rf.graphics.cancel",900,902,332,52);
  for(UIView* v in [self.panelScroll.subviews copy])if(v.tag==9853)[v removeFromSuperview];
  for(NSValue* rect in @[[NSValue valueWithCGRect:CGRectMake(622*s,8*s,1,MAX(850*s,h-16))],[NSValue valueWithCGRect:CGRectMake(8*s,434*s,w-16*s,1)]]){UIView* line=[[UIView alloc]initWithFrame:rect.CGRectValue];line.backgroundColor=[UIColor colorWithWhite:.72 alpha:.32];line.userInteractionEnabled=NO;line.tag=9853;[self.panelScroll addSubview:line];}
  for(int column=0;column<2;column++)for(int row=0;row<2;row++){UIView* line=[[UIView alloc]initWithFrame:CGRectMake((column?674:46)*s,(616+row*86)*s,(column?558:540)*s,0.5)];line.tag=9853;line.backgroundColor=[UIColor colorWithWhite:.78 alpha:.4];line.userInteractionEnabled=NO;[self.panelScroll addSubview:line];}
  UILabel* status=(UILabel*)[self.panelScroll.subviews filteredArrayUsingPredicate:[NSPredicate predicateWithBlock:^BOOL(UIView* v,NSDictionary* bindings){return [v.accessibilityIdentifier isEqual:@"rf.graphics.current"];}]].firstObject;status.font=[UIFont systemFontOfSize:MAX(14,22*s)];
  self.panelScroll.contentSize=CGSizeMake(w,MAX(h,(graphics::pending(NSUserDefaults.standardUserDefaults)?972:860)*s));
}
