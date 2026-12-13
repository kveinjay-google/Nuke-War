// Original pixels and copied tooltip metadata share the same owner snapshot.
// The game remains the authority for availability, subpages and placement.
@interface RFCommandCell:UIButton
@end
@implementation RFCommandCell
- (void)layoutSubviews {
 [super layoutSubviews];
 const CGFloat top=(self.bounds.size.height-96)/2;
 self.imageView.frame=CGRectMake((self.bounds.size.width-44)/2,top,44,44);
 [self viewWithTag:9101].frame=CGRectMake(2,top+46,self.bounds.size.width-4,26);
 [self viewWithTag:9102].frame=CGRectMake(2,top+72,self.bounds.size.width-4,24);
}
@end
static NSString* RFCommandName(const std::string& bytes) {
 NSString* text=[[NSString alloc]initWithBytes:bytes.data() length:bytes.size() encoding:NSUTF8StringEncoding];
 if(!text)text=[[NSString alloc]initWithBytes:bytes.data() length:bytes.size() encoding:recomp::GuestChineseLocale()?CFStringConvertEncodingToNSStringEncoding(kCFStringEncodingGB_18030_2000):NSWindowsCP1252StringEncoding];
 if(!text)return @"";
 // Preserve localized text, strip original color escapes and keyboard hints.
 static NSRegularExpression* colors=[NSRegularExpression regularExpressionWithPattern:@"\\|[cC][0-9a-fA-F]{8}|\\|[rR]" options:0 error:nil];
 text=[colors stringByReplacingMatchesInString:text options:0 range:NSMakeRange(0,text.length) withTemplate:@""];
 text=[text stringByReplacingOccurrencesOfString:@"|n" withString:@" "];
 static NSRegularExpression* key=[NSRegularExpression regularExpressionWithPattern:@"[（(][A-Za-z0-9][)）]" options:0 error:nil];
 text=[key stringByReplacingMatchesInString:text options:0 range:NSMakeRange(0,text.length) withTemplate:@""];
 return [text stringByTrimmingCharactersInSet:NSCharacterSet.whitespaceAndNewlineCharacterSet];
}
static NSAttributedString* RFCommandCosts(const refrozen::ios::popup::CommandInfo& info,BOOL english) {
 NSMutableAttributedString* result=[NSMutableAttributedString new];
 NSArray* symbols=@[@"dollarsign.circle.fill",@"leaf.fill",@"drop.fill",@"person.fill"];
 NSArray* colors=@[[UIColor colorWithRed:1 green:.83 blue:.36 alpha:1],[UIColor colorWithRed:.5 green:.86 blue:.49 alpha:1],[UIColor colorWithRed:.48 green:.74 blue:1 alpha:1],[UIColor colorWithWhite:.92 alpha:1]];
 unsigned shown=0,known=0;
 for(unsigned i=0;i<4;++i){
  if(!info.costs[i])continue;++known;if(!*info.costs[i])continue;
  if(shown)[result appendAttributedString:[[NSAttributedString alloc]initWithString:shown==2?@"\n":@"  "]];
  NSTextAttachment* icon=[NSTextAttachment new];icon.image=[[UIImage systemImageNamed:symbols[i]] imageWithTintColor:colors[i] renderingMode:UIImageRenderingModeAlwaysOriginal];icon.bounds=CGRectMake(0,-1,9,9);
  [result appendAttributedString:[NSAttributedString attributedStringWithAttachment:icon]];
  [result appendAttributedString:[[NSAttributedString alloc]initWithString:[NSString stringWithFormat:@"%u",*info.costs[i]] attributes:@{NSForegroundColorAttributeName:colors[i]}]];++shown;
 }
 if(!shown)[result appendAttributedString:[[NSAttributedString alloc]initWithString:known==4?(english?@"No cost":@"无消耗"):@"—" attributes:@{NSForegroundColorAttributeName:[UIColor colorWithWhite:.78 alpha:1]}]];
 return result;
}
@interface RFCommandPopup:RFChromePanel {
  std::shared_ptr<const refrozen::ios::popup::Snapshot> _snapshot,_pressed;
  NSMutableArray<UIButton*>* _cells;
  CommandGesture _commandGesture;
  BOOL _displayedEnglish;
  UIButton* _pageButton;
  UIButton* _closeButton;
  UIColor* _displayedAccent;
  uint64_t _autoActivation;
  refrozen::ios::popup::Selection _autoSelection;
  BOOL _autoAttempted;
  std::optional<refrozen::ios::popup::State> _waitingPage;
  CFTimeInterval _pageDeadline;
}
@property(nonatomic) SDL_WindowID sdlID;
@property(nonatomic) BOOL english;
@property(nonatomic) BOOL holdForAutocast;
@property(nonatomic) BOOL touching;
@property(nonatomic,copy) void(^activity)(void);
@property(nonatomic,copy) void(^close)(void);
- (void)showSnapshot:(std::shared_ptr<const refrozen::ios::popup::Snapshot>)snapshot anchor:(CGPoint)anchor safe:(CGRect)safe accent:(UIColor*)accent avoid:(const std::vector<refrozen::ios::Rect>&)reserved;
@end
@implementation RFCommandPopup
- (instancetype)init {
 if((self=[super initWithFrame:CGRectZero])){
   self.accessibilityIdentifier=@"rf.command.popup";self.layer.cornerRadius=8;
   self.backgroundColor=UIColor.clearColor;
   self.layer.borderWidth=1;self.layer.shadowColor=UIColor.blackColor.CGColor;self.layer.shadowOpacity=.35;self.layer.shadowRadius=4;
   _cells=[NSMutableArray array];
   for(unsigned i=0;i<12;++i){RFCommandCell* b=[RFCommandCell buttonWithType:UIButtonTypeCustom];b.tag=i;
     b.clipsToBounds=YES;
     for(int tag:{9101,9102}){UILabel* label=[UILabel new];label.tag=tag;label.userInteractionEnabled=NO;label.textAlignment=NSTextAlignmentCenter;label.numberOfLines=2;label.font=[UIFont systemFontOfSize:tag==9101?12:10 weight:UIFontWeightSemibold];label.textColor=UIColor.whiteColor;label.adjustsFontSizeToFitWidth=YES;label.minimumScaleFactor=.8;[b addSubview:label];}
     b.accessibilityIdentifier=[NSString stringWithFormat:@"rf.command.slot.%u",i];
     b.accessibilityLabel=[NSString stringWithFormat:NSLocalizedString(@"Command %u",nil),i+1];
     b.imageView.contentMode=UIViewContentModeScaleAspectFit;
     [b addTarget:self action:@selector(pressed:) forControlEvents:UIControlEventTouchDown];
     [b addTarget:self action:@selector(chosen:) forControlEvents:UIControlEventTouchUpInside];
     [b addTarget:self action:@selector(cancelled:) forControlEvents:UIControlEventTouchCancel|UIControlEventTouchUpOutside];
     UILongPressGestureRecognizer* hold=[[UILongPressGestureRecognizer alloc]initWithTarget:self action:@selector(held:)];
     hold.minimumPressDuration=.55;hold.allowableMovement=8;hold.allowedTouchTypes=@[@(UITouchTypeDirect)];hold.cancelsTouchesInView=NO;[b addGestureRecognizer:hold];
     UIPanGestureRecognizer* drag=[[UIPanGestureRecognizer alloc]initWithTarget:self action:@selector(dragged:)];drag.maximumNumberOfTouches=1;drag.cancelsTouchesInView=NO;[b addGestureRecognizer:drag];
     [self addSubview:b];[_cells addObject:b];
   }
   // Custom buttons update page text synchronously, without the system title fade.
   _pageButton=[UIButton buttonWithType:UIButtonTypeCustom];_pageButton.tag=-1;
   _pageButton.accessibilityIdentifier=@"rf.command.page";
   _pageButton.titleLabel.font=[UIFont systemFontOfSize:14 weight:UIFontWeightSemibold];
   _pageButton.hidden=YES;
   [_pageButton addTarget:self action:@selector(changePage:) forControlEvents:UIControlEventTouchUpInside];
   [self addSubview:_pageButton];
   _closeButton=[UIButton buttonWithType:UIButtonTypeCustom];_closeButton.tag=-2;
   _closeButton.accessibilityIdentifier=@"rf.command.close";_closeButton.titleLabel.font=[UIFont systemFontOfSize:14 weight:UIFontWeightSemibold];
   [_closeButton addTarget:self action:@selector(closePanel) forControlEvents:UIControlEventTouchUpInside];[self addSubview:_closeButton];
 }return self;
}
- (void)closePanel {
 _pressed.reset();_commandGesture.cancel();self.touching=NO;
 if(self.close)self.close();
}
- (void)changePage:(UIButton*)sender {
 if(!_snapshot)return;
 auto page=refrozen::ios::popup::workerPage(_snapshot->state,_snapshot->worker);
 auto slot=page.buildings?page.returnSlot:page.buildSlot;
 if(slot&&refrozen::ios::popup::queue(_snapshot,*slot,self.sdlID)){
  _pressed.reset();_commandGesture.cancel();self.touching=NO;
  _waitingPage=_snapshot->state;_pageDeadline=CACurrentMediaTime()+.75;self.hidden=YES;
  if(self.activity)self.activity();
 }
}
- (void)pressed:(UIButton*)sender {self.touching=YES;if(self.activity)self.activity();_pressed=_snapshot;_commandGesture.begin({0,0},self.holdForAutocast);}
- (void)cancelled:(UIButton*)sender {self.touching=NO;if(self.activity)self.activity();_pressed.reset();_commandGesture.cancel();}
- (void)intent:(CommandGesture::Intent)intent slot:(unsigned)slot {
 if(intent==CommandGesture::None)return;
 auto frame=_pressed;_pressed.reset();
 // A hold may outlive a capture. Renew only an identical complete command
 // grid and size; the guest owner independently validates freshness and state.
 if(frame&&_snapshot&&frame->state==_snapshot->state&&
    frame->sourceWidth==_snapshot->sourceWidth&&frame->sourceHeight==_snapshot->sourceHeight)
   refrozen::ios::popup::queue(_snapshot,slot,self.sdlID,
       intent==CommandGesture::Inspect?0:(intent==CommandGesture::Right?3:1));
}
- (void)chosen:(UIButton*)sender {self.touching=NO;if(self.activity)self.activity();[self intent:_commandGesture.end({0,0}) slot:unsigned(sender.tag)];_pressed.reset();}
- (void)held:(UILongPressGestureRecognizer*)hold {
 if(hold.state==UIGestureRecognizerStateBegan)[self intent:_commandGesture.inspect() slot:unsigned(hold.view.tag)];
}
- (void)dragged:(UIPanGestureRecognizer*)drag {
 if(drag.state==UIGestureRecognizerStateCancelled||drag.state==UIGestureRecognizerStateFailed){self.touching=NO;_pressed.reset();_commandGesture.cancel();return;}
 if(drag.state==UIGestureRecognizerStateEnded)self.touching=NO;
 if(self.activity)self.activity();
 CGPoint delta=[drag translationInView:drag.view];
 [self intent:_commandGesture.move({delta.x,delta.y}) slot:unsigned(drag.view.tag)];
}
- (void)showSnapshot:(std::shared_ptr<const refrozen::ios::popup::Snapshot>)frame anchor:(CGPoint)anchor safe:(CGRect)safe accent:(UIColor*)accent avoid:(const std::vector<refrozen::ios::Rect>&)reserved {
 const auto page=refrozen::ios::popup::workerPage(frame->state,frame->worker);
 if(!_autoAttempted||_autoActivation!=frame->activation||_autoSelection!=frame->state.selection){
  _autoAttempted=YES;_autoActivation=frame->activation;_autoSelection=frame->state.selection;_waitingPage.reset();
  // One original Build click per selection activation. Never replay every
  // readback or bypass the guest owner's full-state command lease.
  if(page.buildSlot&&refrozen::ios::popup::queue(frame,*page.buildSlot,self.sdlID)){
   _waitingPage=frame->state;_pageDeadline=CACurrentMediaTime()+.75;
  }
 }
 if(_waitingPage&&*_waitingPage==frame->state&&CACurrentMediaTime()<_pageDeadline){self.hidden=YES;_pressed.reset();return;}
 _waitingPage.reset();
 const unsigned count=unsigned(page.slots.size());
 const refrozen::ios::popup::Rect bounds{CGRectGetMinX(safe),CGRectGetMinY(safe),CGRectGetMaxX(safe),CGRectGetMaxY(safe)};
 const double gap=refrozen::ios::popup::halfCentimeterPoints(UIDevice.currentDevice.userInterfaceIdiom==UIUserInterfaceIdiomPad,UIScreen.mainScreen.nativeScale);
 constexpr double closeRail=44;
 auto layout=refrozen::ios::popup::commandLayout({anchor.x,anchor.y},bounds,gap,count,page.paged()?44:0,reserved,closeRail);
 const BOOL sidePage=page.paged()&&layout.frame.width()<=0;
 if(sidePage)layout=refrozen::ios::popup::commandLayout({anchor.x,anchor.y},bounds,gap,count,0,reserved,80);
 auto placed=layout.frame;
 static unsigned diagnosticReports=0;
 if(std::getenv("REFROZEN_POPUP_DIAGNOSTIC")&&diagnosticReports++<8)
   std::fprintf(stderr,"ios-command-panel: id=%u visible=%u frame=%.2f,%.2f,%.2f,%.2f roof=%.2f,%.2f\n",frame->id,placed.width()>0?1u:0u,placed.left,placed.top,placed.width(),placed.height(),double(anchor.x),double(anchor.y));
 self.hidden=placed.width()<=0;if(self.hidden){_pressed.reset();return;}
 self.frame=CGRectMake(placed.left,placed.top,placed.width(),placed.height());self.layer.borderColor=accent.CGColor;
 _pageButton.hidden=!page.paged();
 _pageButton.frame=CGRectMake(14,self.bounds.size.height-58,self.bounds.size.width-28,44);
 _closeButton.frame=CGRectMake(self.bounds.size.width-52,8,44,44);
 if(sidePage)_pageButton.frame=CGRectMake(self.bounds.size.width-86,60,72,60);
 [_closeButton setTitle:@"×" forState:UIControlStateNormal];[_closeButton setTitleColor:accent forState:UIControlStateNormal];
 _closeButton.accessibilityLabel=self.english?@"Close":@"关闭";
 NSString* pageTitle=page.buildings?(self.english?@"Buildings 1/2  ·  Actions →":@"建筑 1/2  ·  操作 →"):
                                    (self.english?@"← Buildings  ·  Actions 2/2":@"← 建筑  ·  操作 2/2");
 if(sidePage)pageTitle=page.buildings?(self.english?@"1/2\nActions →":@"1/2\n操作 →"):(self.english?@"2/2\n← Buildings":@"2/2\n← 建筑");
 _pageButton.titleLabel.numberOfLines=sidePage?2:1;_pageButton.titleLabel.textAlignment=NSTextAlignmentCenter;_pageButton.titleLabel.adjustsFontSizeToFitWidth=YES;
 [_pageButton setTitle:pageTitle forState:UIControlStateNormal];[_pageButton setTitleColor:accent forState:UIControlStateNormal];
 // A new capture ID renews the command lease; it need not repaint identical
 // pixels. Separate image, tooltip and layout changes to avoid recurring stalls.
 auto previous=_snapshot;
 BOOL languageChanged=_displayedEnglish!=self.english;
 BOOL rasterChanged=!previous||![_displayedAccent isEqual:accent]||
   previous->width!=frame->width||previous->height!=frame->height||
   previous->sourceWidth!=frame->sourceWidth||previous->sourceHeight!=frame->sourceHeight||
   previous->left!=frame->left||previous->top!=frame->top||
   (previous->bgra!=frame->bgra&&*previous->bgra!=*frame->bgra);
 _displayedEnglish=self.english;_displayedAccent=accent;_snapshot=frame;
 BOOL needsAtlas=rasterChanged;
 for(unsigned i:page.slots)needsAtlas|=![_cells[i] imageForState:UIControlStateNormal]||!previous||previous->state.cells[i].rect!=frame->state.cells[i].rect;
 CGDataProviderRef provider=nullptr;CGColorSpaceRef space=nullptr;CGImageRef atlas=nullptr;
 if(needsAtlas){
 NSData* pixels=[NSData dataWithBytes:frame->bgra->data() length:frame->bgra->size()];
 provider=CGDataProviderCreateWithCFData((__bridge CFDataRef)pixels);
 space=CGColorSpaceCreateDeviceRGB();
 atlas=CGImageCreate(frame->width,frame->height,8,32,frame->width*4,space,CGBitmapInfo(kCGBitmapByteOrder32Little)|CGBitmapInfo(kCGImageAlphaNoneSkipFirst),provider,nullptr,false,kCGRenderingIntentDefault);
 }
  for(unsigned i=0;i<12;++i){UIButton* b=_cells[i];b.hidden=!frame->state.cells[i].occupied();
    if(page.paged())b.hidden=std::find(page.slots.begin(),page.slots.end(),i)==page.slots.end();
    if(b.hidden)[b setImage:nil forState:UIControlStateNormal];
  }
  unsigned packed=0;
  const BOOL english=self.english;
  for(unsigned i:page.slots){UIButton* b=_cells[i];
    const auto cell=refrozen::ios::popup::commandCellFrame(packed++,count,layout.columns);
    b.frame=CGRectMake(cell.left,cell.top,cell.width(),cell.height());
    const BOOL imageChanged=rasterChanged||![b imageForState:UIControlStateNormal]||!previous||previous->state.cells[i].rect!=frame->state.cells[i].rect;
    if(imageChanged&&atlas){
      auto r=frame->state.cells[i].rect;
      CGRect rect=CGRectMake(r.left*frame->sourceWidth-frame->left,r.top*frame->sourceHeight-frame->top,r.width()*frame->sourceWidth,r.height()*frame->sourceHeight);
      CGImageRef crop=CGImageCreateWithImageInRect(atlas,rect);
      [b setImage:nil forState:UIControlStateNormal];
      if(crop){[b setImage:RFCircularArtwork([UIImage imageWithCGImage:crop],CGSizeMake(44,44),accent,[UIColor colorWithWhite:.08 alpha:1],NO) forState:UIControlStateNormal];CGImageRelease(crop);}
    }
    if(!((UILabel*)[b viewWithTag:9101]).text.length||!previous||languageChanged||previous->commands[i].name!=frame->commands[i].name||previous->commands[i].costs!=frame->commands[i].costs){
      NSString* name=RFCommandName(frame->commands[i].name);
      if(!name.length)name=[NSString stringWithFormat:english?@"Command %u":@"指令 %u",i+1];
      ((UILabel*)[b viewWithTag:9101]).text=name;
      ((UILabel*)[b viewWithTag:9102]).attributedText=RFCommandCosts(frame->commands[i],english);
      b.accessibilityLabel=name;
      NSMutableArray* costs=[NSMutableArray new];NSArray* names=english?@[@"Gold",@"Lumber",@"Mana",@"Food"]:@[@"金币",@"木材",@"魔法",@"人口"];
      for(unsigned k=0;k<4;++k)if(frame->commands[i].costs[k]&&*frame->commands[i].costs[k])[costs addObject:[NSString stringWithFormat:@"%@ %u",names[k],*frame->commands[i].costs[k]]];
      b.accessibilityValue=[costs componentsJoinedByString:@", "];
    }
    [b setNeedsLayout];[b layoutIfNeeded];
  }
 if(atlas)CGImageRelease(atlas);if(space)CGColorSpaceRelease(space);if(provider)CGDataProviderRelease(provider);
}
@end
