// UIKit renders original command pixels only. The game remains the authority
// for availability, production queues, subpages and target placement.
@interface RFCommandPopup:RFChromePanel {
  std::shared_ptr<const refrozen::ios::popup::Snapshot> _snapshot,_pressed;
  NSMutableArray<UIButton*>* _cells;
  CommandGesture _commandGesture;
}
@property(nonatomic) SDL_WindowID sdlID;
@property(nonatomic) BOOL touching;
@property(nonatomic,copy) void(^activity)(void);
- (void)showSnapshot:(std::shared_ptr<const refrozen::ios::popup::Snapshot>)snapshot anchor:(CGPoint)anchor safe:(CGRect)safe accent:(UIColor*)accent;
@end
@implementation RFCommandPopup
- (instancetype)init {
 if((self=[super initWithFrame:CGRectZero])){
   self.accessibilityIdentifier=@"rf.command.popup";self.layer.cornerRadius=8;
   self.backgroundColor=[UIColor colorWithRed:.07 green:.06 blue:.045 alpha:.94];
   self.layer.borderWidth=1;self.layer.shadowColor=UIColor.blackColor.CGColor;self.layer.shadowOpacity=.35;self.layer.shadowRadius=4;
   _cells=[NSMutableArray array];
   for(unsigned i=0;i<12;++i){UIButton* b=[UIButton buttonWithType:UIButtonTypeCustom];b.tag=i;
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
 }return self;
}
- (void)pressed:(UIButton*)sender {self.touching=YES;if(self.activity)self.activity();_pressed=_snapshot;_commandGesture.begin({0,0});}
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
- (void)showSnapshot:(std::shared_ptr<const refrozen::ios::popup::Snapshot>)frame anchor:(CGPoint)anchor safe:(CGRect)safe accent:(UIColor*)accent {
 const unsigned count=frame->state.count();
 auto placed=refrozen::ios::popup::placePanel({anchor.x,anchor.y},{CGRectGetMinX(safe),CGRectGetMinY(safe),CGRectGetMaxX(safe),CGRectGetMaxY(safe)},refrozen::ios::popup::halfCentimeterPoints(UIDevice.currentDevice.userInterfaceIdiom==UIUserInterfaceIdiomPad,UIScreen.mainScreen.nativeScale),count);
 static unsigned diagnosticReports=0;
 if(std::getenv("REFROZEN_POPUP_DIAGNOSTIC")&&diagnosticReports++<8)
   std::fprintf(stderr,"ios-command-panel: id=%u visible=%u frame=%.2f,%.2f,%.2f,%.2f roof=%.2f,%.2f\n",frame->id,placed.width()>0?1u:0u,placed.left,placed.top,placed.width(),placed.height(),double(anchor.x),double(anchor.y));
 self.hidden=placed.width()<=0;if(self.hidden){_pressed.reset();return;}
 self.frame=CGRectMake(placed.left,placed.top,placed.width(),placed.height());self.layer.borderColor=accent.CGColor;
 if(_snapshot&&frame->id==_snapshot->id)return;
 _snapshot=frame;
 NSData* pixels=[NSData dataWithBytes:frame->bgra->data() length:frame->bgra->size()];
 CGDataProviderRef provider=CGDataProviderCreateWithCFData((__bridge CFDataRef)pixels);
 CGColorSpaceRef space=CGColorSpaceCreateDeviceRGB();
 CGImageRef atlas=CGImageCreate(frame->width,frame->height,8,32,frame->width*4,space,CGBitmapInfo(kCGBitmapByteOrder32Little)|CGBitmapInfo(kCGImageAlphaNoneSkipFirst),provider,nullptr,false,kCGRenderingIntentDefault);
 if(atlas){
  unsigned packed=0;
  for(unsigned i=0;i<12;++i){UIButton* b=_cells[i];b.hidden=!frame->state.cells[i].occupied();
    if(b.hidden){[b setImage:nil forState:UIControlStateNormal];continue;}
    auto r=frame->state.cells[i].rect;
    CGRect rect=CGRectMake(r.left*frame->sourceWidth-frame->left,r.top*frame->sourceHeight-frame->top,r.width()*frame->sourceWidth,r.height()*frame->sourceHeight);
    CGImageRef crop=CGImageCreateWithImageInRect(atlas,rect);
    b.frame=CGRectMake(6+(packed%4)*48,6+(packed/4)*48,44,44);++packed;
    [b setImage:nil forState:UIControlStateNormal];
    if(crop){[b setImage:RFCircularArtwork([UIImage imageWithCGImage:crop],b.bounds.size,accent,self.backgroundColor,NO) forState:UIControlStateNormal];CGImageRelease(crop);}
  }
  CGImageRelease(atlas);
 }
 CGColorSpaceRelease(space);CGDataProviderRelease(provider);
}
@end
