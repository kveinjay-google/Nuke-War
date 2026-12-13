// RFControls methods. UIKit only exchanges values with CheatSession; all guest
// execution happens on the original input-poll owner in GameCheatBridge.cpp.
- (NSString*)cheatText:(NSString*)zh english:(NSString*)en {
  NSString* language=self.preferences[@"language"];
  BOOL english=[language isEqual:@"en"]||(!language&&![NSLocale.preferredLanguages.firstObject hasPrefix:@"zh"]);
  return english?en:zh;
}
- (UITextField*)cheatField:(NSString*)value ident:(NSString*)ident frame:(CGRect)frame {
  UITextField* field=[[UITextField alloc]initWithFrame:frame];field.text=value;
  field.keyboardType=UIKeyboardTypeNumberPad;field.textColor=UIColor.whiteColor;
  field.backgroundColor=[[self accent] colorWithAlphaComponent:.12];field.layer.borderColor=[self accent].CGColor;
  field.layer.borderWidth=1;field.layer.cornerRadius=6;field.textAlignment=NSTextAlignmentCenter;
  field.font=[UIFont monospacedDigitSystemFontOfSize:20 weight:UIFontWeightSemibold];field.accessibilityIdentifier=ident;
  [self addSettingView:field];return field;
}
- (CGFloat)buildCheats {
  [self settingsSection:@"" full:YES columns:2];
  self.cheatButtons=[NSMutableArray array];
  auto addCheat=[&](size_t i){
    const auto& entry=cheatCatalogue[i];CGFloat y=350+(i/2)*62;
    UIButton* button=[self cheatButton:[self cheatText:@(entry.zh) english:@(entry.en)] action:@selector(runCheat:)];
    button.frame=CGRectMake(4+(i%2)*400,y,370,52);button.tag=i;
    button.titleLabel.font=[UIFont systemFontOfSize:15 weight:UIFontWeightSemibold];button.titleLabel.numberOfLines=2;
    button.accessibilityIdentifier=[@"rf.cheat." stringByAppendingString:@(entry.command)];[self.cheatButtons addObject:button];
  };
  for(auto i:cheatQuickActions)addCheat(i);
  [self settingsSection:@"" full:YES columns:1];
  UILabel* help=[self label:[self cheatText:@"仅限离线单人，切换类再次点击切换。无敌同时附带原版一击必杀；快速生产与建造共用一个开关，并非固定 1 秒。换地图不自动启用，部分地图可能限制效果。" english:@"Offline single player; tap toggles again to switch. Invincibility includes original one-hit kills. Production and construction share one switch, not a fixed one-second timer. Not re-enabled on new maps; some maps restrict effects."] y:118 height:72];
  help.frame=CGRectMake(4,118,770,72);help.font=[UIFont systemFontOfSize:15];
  self.cheatStatus=[self label:@"" y:194 height:56];self.cheatStatus.frame=CGRectMake(4,194,770,56);self.cheatStatus.accessibilityIdentifier=@"rf.cheat.status";
  [self settingsSection:@"" full:NO columns:1];
  UILabel* amount=[self label:[self cheatText:@"资源数量（1–1,000,000）" english:@"Resource amount (1–1,000,000)"] y:256 height:28];amount.frame=CGRectMake(4,256,370,28);
  self.cheatAmount=[self cheatField:@"10000" ident:@"rf.cheat.amount" frame:CGRectMake(4,288,370,46)];
  [self settingsSection:@"" full:NO columns:1];
  UILabel* time=[self label:[self cheatText:@"时间（0–24）" english:@"Time of day (0–24)"] y:256 height:28];time.frame=CGRectMake(404,256,370,28);
  self.cheatHour=[self cheatField:@"12" ident:@"rf.cheat.hour" frame:CGRectMake(404,288,370,46)];
  [self settingsSection:@"" full:YES columns:2];
  for(size_t i=0;i<19;i++)if(!isQuickCheat(i))addCheat(i);
  [self settingsSection:@"" full:YES columns:1];
  UILabel* danger=[self label:[self cheatText:@"改变对局结果与战役 · 点击后需确认" english:@"Match results & campaign · Confirmation required"] y:990 height:32];danger.frame=CGRectMake(4,990,770,32);
  self.cheatRace=[[UISegmentedControl alloc]initWithItems:@[[self cheatText:@"人类" english:@"Human"],[self cheatText:@"兽人" english:@"Orc"],[self cheatText:@"亡灵" english:@"Undead"],[self cheatText:@"暗夜" english:@"Night Elf"]]];
  self.cheatRace.frame=CGRectMake(4,1030,570,44);self.cheatRace.selectedSegmentIndex=0;self.cheatRace.selectedSegmentTintColor=[self accent];self.cheatRace.accessibilityIdentifier=@"rf.cheat.campaignRace";[self addSettingView:self.cheatRace];
  [self label:[self cheatText:@"战役章节（1–12，需本版支持）" english:@"Campaign chapter (1–12, version-dependent)"] y:0 height:28];
  self.cheatChapter=[self cheatField:@"1" ident:@"rf.cheat.chapter" frame:CGRectMake(594,1030,180,44)];self.cheatChapter.accessibilityLabel=[self cheatText:@"战役章节（1–12，需本版支持）" english:@"Campaign chapter (1–12, version-dependent)"];
  for(size_t i=19;i<cheatCatalogue.size();i++){
    const auto& entry=cheatCatalogue[i];UIButton* button=[self cheatButton:[self cheatText:@(entry.zh) english:@(entry.en)] action:@selector(runCheat:)];
    button.frame=CGRectMake(4,1090+(i-19)*62,770,52);button.tag=i;button.layer.borderColor=[UIColor colorWithRed:.8 green:.3 blue:.2 alpha:1].CGColor;
    button.accessibilityIdentifier=[@"rf.cheat." stringByAppendingString:@(entry.command)];[self.cheatButtons addObject:button];
  }
  [self updateCheatStatus];return 1290;
}
- (UIButton*)cheatButton:(NSString*)title action:(SEL)action {
  RFCheatActionButton* button=[[RFCheatActionButton alloc]initWithFrame:CGRectMake(4,0,370,52)];
  button.tintColor=RFSettingsColor([self race],4);[button setTitle:title forState:UIControlStateNormal];
  [button addTarget:self action:action forControlEvents:UIControlEventTouchUpInside];[self addSettingView:button];return button;
}
- (void)updateCheatStatus {
  if(!self.panel||self.settingsPage!=3)return;
  auto snapshot=gameCheats.snapshot();NSString* status;
  switch(snapshot.availability){
    case CheatAvailability::NotMap:status=[self cheatText:@"等待单人地图载入完成" english:@"Waiting for a loaded single-player map"];break;
    case CheatAvailability::Network:status=[self cheatText:@"联机对局不可使用秘籍" english:@"Cheats are unavailable in multiplayer"];break;
    case CheatAvailability::Replay:status=[self cheatText:@"观看录像时不可使用秘籍" english:@"Cheats are unavailable during replay playback"];break;
    case CheatAvailability::Ready:status=[self cheatText:@"单人对局 · 选择秘籍执行" english:@"Single player · Select a cheat to execute"];break;
  }
  if(snapshot.availability==CheatAvailability::Ready){
    switch(snapshot.result){
      case CheatResult::Pending:status=[self cheatText:@"等待游戏线程执行…" english:@"Waiting for the game thread…"];break;
      case CheatResult::Accepted:status=[self cheatText:@"原版已接收。切换类再次点击可切换，实际效果取决于当前地图。" english:@"Accepted by the original game. Toggle again to switch; effects depend on the map."];break;
      case CheatResult::Unrecognized:status=[self cheatText:@"当前游戏未识别此秘籍或参数；未报告成功。" english:@"The game did not recognize this command or its parameters."];break;
      case CheatResult::Cancelled:status=[self cheatText:@"对局状态已变化，旧请求已取消。" english:@"Match state changed; the old request was cancelled."];break;
      case CheatResult::Failed:status=[self cheatText:@"游戏执行异常，详情见运行日志。" english:@"Game execution failed; see the runtime log."];break;
      default:break;
    }
  }
  if(![self.cheatStatus.text isEqual:status]){self.settingsLayoutSize=CGSizeZero;[self setNeedsLayout];}
  self.cheatStatus.text=status;self.cheatStatus.accessibilityValue=status;
  BOOL enabled=snapshot.availability==CheatAvailability::Ready&&snapshot.result!=CheatResult::Pending;
  for(UIButton* button in self.cheatButtons){button.enabled=enabled;button.alpha=enabled?1:.4;}
}
- (void)submitCheat:(size_t)index epoch:(uint64_t)epoch parameter:(NSString*)parameter race:(unsigned)race {
  if(!gameCheats.submit(epoch,index,parameter.UTF8String?:"",race)){
    self.cheatStatus.text=[self cheatText:@"未执行：请输入有效数量、时间或章节；也可能是对局已切换或仍有请求待执行。" english:@"Not executed: check the amount, time or chapter. The match may have changed, or another request is pending."];
  }else [self updateCheatStatus];
}
- (void)runCheat:(UIButton*)sender {
  if(sender.tag<0||size_t(sender.tag)>=cheatCatalogue.size())return;
  [self endEditing:YES];[self releaseInputs];size_t index=sender.tag;const auto& entry=cheatCatalogue[index];
  auto snapshot=gameCheats.snapshot();NSString* parameter=entry.argument==CheatArgument::Amount?self.cheatAmount.text:entry.argument==CheatArgument::Hour?self.cheatHour.text:entry.argument==CheatArgument::Campaign?self.cheatChapter.text:@"";
  unsigned race=unsigned(self.cheatRace.selectedSegmentIndex);
  if(!entry.destructive){[self submitCheat:index epoch:snapshot.epoch parameter:parameter race:race];return;}
  UIViewController* controller=self.window.rootViewController;if(!controller||controller.presentedViewController)return;
  UIAlertController* alert=[UIAlertController alertControllerWithTitle:[self cheatText:@(entry.zh) english:@(entry.en)] message:[self cheatText:@"这会结束或切换当前游戏，未保存的进度可能丢失。" english:@"This ends or switches the current game. Unsaved progress may be lost."] preferredStyle:UIAlertControllerStyleAlert];
  [alert addAction:[UIAlertAction actionWithTitle:[self cheatText:@"取消" english:@"Cancel"] style:UIAlertActionStyleCancel handler:nil]];
  __weak RFControls* weakSelf=self;
  [alert addAction:[UIAlertAction actionWithTitle:[self cheatText:@"执行" english:@"Execute"] style:UIAlertActionStyleDestructive handler:^(__unused UIAlertAction* action){[weakSelf submitCheat:index epoch:snapshot.epoch parameter:parameter race:race];}]];
  [controller presentViewController:alert animated:YES completion:nil];
}
