// UIKit owns only touch presentation. The guest-owner bridge validates the
// selected hero, original command and target controller before every action.
@class RFHeroSkillButton;
@interface RFSkillAimView:UIView
@property(nonatomic,weak) RFHeroSkillButton* owner;
@property(nonatomic) CGPoint origin;
@property(nonatomic) CGPoint displacement;
@property(nonatomic) CGPoint target;
@property(nonatomic,strong) UIColor* accent;
@end
@implementation RFSkillAimView
- (void)drawRect:(CGRect)rect {
 CGContextRef c=UIGraphicsGetCurrentContext();UIColor* color=self.accent?:UIColor.cyanColor;
 CGContextSetStrokeColorWithColor(c,[color colorWithAlphaComponent:.75].CGColor);CGContextSetLineWidth(c,2);
 CGContextSetFillColorWithColor(c,[color colorWithAlphaComponent:.12].CGColor);
 CGRect well=CGRectMake(self.origin.x-56,self.origin.y-56,112,112);CGContextFillEllipseInRect(c,well);CGContextStrokeEllipseInRect(c,well);
 CGRect knob=CGRectMake(self.origin.x+self.displacement.x*56-17,self.origin.y+self.displacement.y*56-17,34,34);CGContextFillEllipseInRect(c,knob);CGContextStrokeEllipseInRect(c,knob);
 CGContextMoveToPoint(c,self.origin.x,self.origin.y);CGContextAddLineToPoint(c,self.target.x,self.target.y);CGContextStrokePath(c);
 CGContextStrokeEllipseInRect(c,CGRectMake(self.target.x-13,self.target.y-13,26,26));
 for(int axis=0;axis<2;++axis){CGContextMoveToPoint(c,self.target.x-(axis?0:20),self.target.y-(axis?20:0));CGContextAddLineToPoint(c,self.target.x+(axis?0:20),self.target.y+(axis?20:0));CGContextStrokePath(c);}
}
@end
@class RFHeroSkillDock;
@interface RFHeroSkillButton:UIControl {
 popup::SkillAim _aim;CommandGesture _autoGesture;
 std::shared_ptr<const popup::Snapshot> _frame,_pressed;
 UITouch* _finger;NSTimer* _timer;BOOL _autoLane;NSMutableSet<UITouch*>* _contacts;
}
@property(nonatomic,weak) RFHeroSkillDock* dock;
@property(nonatomic) unsigned slot;
@property(nonatomic,strong) UIImage* artwork;
- (void)updateSnapshot:(std::shared_ptr<const popup::Snapshot>)frame;
- (void)cancel;
- (void)inspect;
- (void)refreshAim;
@end
@interface RFHeroSkillDock:UIView {
 std::shared_ptr<const popup::Snapshot> _frame;
 BOOL _displayedEnglish,_displayedHoldForAutocast;
}
@property(nonatomic) SDL_WindowID sdlID;
@property(nonatomic,copy) dispatch_block_t beginSkill;
@property(nonatomic,strong) NSArray<RFHeroSkillButton*>* buttons;
@property(nonatomic,strong) RFSkillAimView* aimView;
@property(nonatomic,strong) UIColor* accent;
@property(nonatomic,strong) UIColor* surface;
@property(nonatomic) CGRect safe;
@property(nonatomic) CGRect worldDisplay;
@property(nonatomic) BOOL english;
@property(nonatomic) BOOL holdForAutocast;
@property(nonatomic,strong) NSArray<NSValue*>* positions;
- (void)showSnapshot:(std::shared_ptr<const popup::Snapshot>)frame safe:(CGRect)safe world:(CGRect)world accent:(UIColor*)accent surface:(UIColor*)surface;
- (void)emit:(std::shared_ptr<const popup::Snapshot>)frame slot:(unsigned)slot target:(std::optional<popup::Point>)target button:(int)button;
- (void)aim:(popup::Point)vector button:(RFHeroSkillButton*)button frame:(std::shared_ptr<const popup::Snapshot>)frame;
@end
@implementation RFHeroSkillButton
- (void)drawRect:(CGRect)rect {[self.artwork drawInRect:self.bounds];
 // Bottom chevron is the configurable downward gesture lane, leaving full 360-degree
 // aiming on the spell painting. It is a gesture hint, never a hotkey caption.
 CGContextRef c=UIGraphicsGetCurrentContext();CGContextSetStrokeColorWithColor(c,[UIColor colorWithWhite:1 alpha:.8].CGColor);CGContextSetLineWidth(c,1.5);
 const CGFloat x=CGRectGetMidX(self.bounds),y=CGRectGetMaxY(self.bounds)-7;
 CGContextMoveToPoint(c,x-4,y-2);CGContextAddLineToPoint(c,x,y+1);CGContextAddLineToPoint(c,x+4,y-2);CGContextStrokePath(c);
}
- (BOOL)pointInside:(CGPoint)p withEvent:(UIEvent*)event {const double r=self.bounds.size.width/2;return hypot(p.x-r,p.y-r)<=r;}
- (void)cancel {[_timer invalidate];_timer=nil;_aim.cancel();_autoGesture.cancel();_pressed.reset();_finger=nil;if(self.dock.aimView.owner==self){self.dock.aimView.hidden=YES;self.dock.aimView.owner=nil;}self.transform=CGAffineTransformIdentity;}
- (void)updateSnapshot:(std::shared_ptr<const popup::Snapshot>)frame {
 if(_pressed&&(_pressed->state!=frame->state||_pressed->sourceWidth!=frame->sourceWidth||_pressed->sourceHeight!=frame->sourceHeight))[self cancel];_frame=frame;
}
- (void)consumeCommandIntent:(CommandGesture::Intent)intent {
 if(intent!=CommandGesture::Right&&intent!=CommandGesture::Inspect)return;
 if(_finger&&_pressed&&_frame&&_pressed->state==_frame->state){
  if(intent==CommandGesture::Right)[self.dock emit:_frame slot:self.slot target:std::nullopt button:3];
  else [self.dock emit:_frame slot:self.slot target:std::nullopt button:0];
 }
 [self cancel];
}
- (void)inspect {if(_finger&&_pressed)[self consumeCommandIntent:_autoGesture.inspect()];}
- (void)refreshAim {
 if(!_finger||_autoLane||!_frame)return;
 if(_aim.cancelled()||!_frame->heroOrigin){self.dock.aimView.hidden=YES;return;}
 auto vector=_aim.vector();if(hypot(vector.x,vector.y)>.15)[self.dock aim:vector button:self frame:_frame];
}
- (void)touchesBegan:(NSSet<UITouch*>*)touches withEvent:(UIEvent*)event {
 if(!_contacts)_contacts=[NSMutableSet set];[_contacts unionSet:touches];
 if(_finger||_contacts.count!=1||touches.count!=1){[self cancel];return;} _finger=touches.anyObject;
 if(self.dock.beginSkill)self.dock.beginSkill();
 CGPoint p=[_finger locationInView:self];_pressed=_frame;_autoLane=p.y>self.bounds.size.height*.80;
 _aim.begin({p.x,p.y});_autoGesture.begin({p.x,p.y},self.dock.holdForAutocast);self.transform=CGAffineTransformMakeScale(.96,.96);
 __weak RFHeroSkillButton* weak=self;_timer=[NSTimer scheduledTimerWithTimeInterval:.55 repeats:NO block:^(NSTimer*){[weak inspect];}];
}
- (void)touchesMoved:(NSSet<UITouch*>*)touches withEvent:(UIEvent*)event {
 if(!_finger||![touches containsObject:_finger])return;CGPoint p=[_finger locationInView:self];
 _aim.move({p.x,p.y});
 const auto commandIntent=_autoGesture.move({p.x,p.y});
 if(_autoLane){[self consumeCommandIntent:commandIntent];return;}
 if(_aim.cancelled()){self.dock.aimView.hidden=YES;return;}
 auto v=_aim.vector();if(hypot(v.x,v.y)>.15){[_timer invalidate];_timer=nil;[self.dock aim:v button:self frame:_frame];}
}
- (void)touchesEnded:(NSSet<UITouch*>*)touches withEvent:(UIEvent*)event {
 [_contacts minusSet:touches];
 if(!_finger||![touches containsObject:_finger])return;
 CGPoint p=[_finger locationInView:self];
 if(_autoLane){[self consumeCommandIntent:_autoGesture.move({p.x,p.y})];if(!_finger)return;}
 auto intent=_aim.end({p.x,p.y});
 if(_pressed&&_frame&&_pressed->state==_frame->state){
  if(intent==popup::SkillAim::Tap)[self.dock emit:_frame slot:self.slot target:std::nullopt button:1];
  else if(intent==popup::SkillAim::Cast&&!_autoLane&&_frame->heroOrigin){
   auto target=popup::aimTarget(*_frame->heroOrigin,_aim.vector(),_frame->world,double(_frame->sourceWidth)/std::max(1,_frame->sourceHeight));
   if(target)[self.dock emit:_frame slot:self.slot target:target button:1];
  }
 }[self cancel];
}
- (void)touchesCancelled:(NSSet<UITouch*>*)touches withEvent:(UIEvent*)event {[_contacts minusSet:touches];[self cancel];}
- (void)willMoveToSuperview:(UIView*)parent {if(!parent)[self cancel];[super willMoveToSuperview:parent];}
@end
@implementation RFHeroSkillDock
- (instancetype)init {if((self=[super initWithFrame:CGRectZero])){self.accessibilityIdentifier=@"rf.hero.skills";self.backgroundColor=UIColor.clearColor;self.aimView=[RFSkillAimView new];self.aimView.userInteractionEnabled=NO;self.aimView.hidden=YES;[self addSubview:self.aimView];}return self;}
- (UIView*)hitTest:(CGPoint)p withEvent:(UIEvent*)event {UIView* hit=[super hitTest:p withEvent:event];return hit==self?nil:hit;}
- (void)emit:(std::shared_ptr<const popup::Snapshot>)frame slot:(unsigned)slot target:(std::optional<popup::Point>)target button:(int)button {
 if(self.superview&&frame&&_frame&&frame->state==_frame->state)popup::queueSkill(_frame,slot,self.sdlID,target,button);
}
- (void)aim:(popup::Point)vector button:(RFHeroSkillButton*)button frame:(std::shared_ptr<const popup::Snapshot>)frame {
 if(!frame->heroOrigin)return;auto target=popup::aimTarget(*frame->heroOrigin,vector,frame->world,double(frame->sourceWidth)/std::max(1,frame->sourceHeight));if(!target)return;
 self.aimView.origin=[button.superview convertPoint:button.center toView:self];self.aimView.displacement=CGPointMake(vector.x,vector.y);
 self.aimView.target=CGPointMake(self.worldDisplay.origin.x+(target->x-frame->world.left)/frame->world.width()*self.worldDisplay.size.width,self.worldDisplay.origin.y+(target->y-frame->world.top)/frame->world.height()*self.worldDisplay.size.height);
 self.aimView.owner=button;self.aimView.accent=self.accent;self.aimView.hidden=NO;[self.aimView setNeedsDisplay];
}
- (void)showSnapshot:(std::shared_ptr<const popup::Snapshot>)frame safe:(CGRect)safe world:(CGRect)world accent:(UIColor*)accent surface:(UIColor*)surface {
 BOOL themeChanged=![self.accent isEqual:accent]||![self.surface isEqual:surface];
 self.safe=safe;self.worldDisplay=world;self.accent=accent;self.surface=surface;self.aimView.frame=self.bounds;
 const auto slots=popup::heroSlots(frame->state);BOOL rebuild=self.buttons.count!=slots.size();
 for(unsigned i=0;!rebuild&&i<slots.size();++i)rebuild=self.buttons[i].slot!=slots[i];
 if(rebuild){for(RFHeroSkillButton* b in self.buttons){[b cancel];[b removeFromSuperview];}
  NSMutableArray* buttons=[NSMutableArray array];for(auto slot:slots){RFHeroSkillButton* b=[RFHeroSkillButton new];b.slot=slot;b.dock=self;b.multipleTouchEnabled=YES;b.exclusiveTouch=NO;b.backgroundColor=UIColor.clearColor;b.accessibilityIdentifier=[NSString stringWithFormat:@"rf.hero.skill.%u",slot];[self addSubview:b];[buttons addObject:b];}self.buttons=buttons;}
 // Compare against each button's actual saved size after layout. The default
 // fallback size can differ permanently, causing a rasterization every tick.
 const BOOL contentChanged=rebuild||!_frame||_frame->id!=frame->id||themeChanged;
 const BOOL labelsChanged=rebuild||!_frame||_displayedEnglish!=self.english||_displayedHoldForAutocast!=self.holdForAutocast;
 _frame=frame;_displayedEnglish=self.english;_displayedHoldForAutocast=self.holdForAutocast;
 CGDataProviderRef provider=nullptr;CGColorSpaceRef space=nullptr;CGImageRef atlas=nullptr;BOOL atlasAttempted=NO;
 const CGFloat side=std::clamp(CGRectGetHeight(safe)*.09,48.,64.);const unsigned columns=std::min(4u,unsigned(slots.size()));
 for(unsigned i=0;i<slots.size();++i){RFHeroSkillButton* b=self.buttons[i];
  if(i<self.positions.count){CGRect saved=[self.positions[i] CGRectValue];CGFloat d=std::max(48.,double(saved.size.width));b.frame=CGRectMake(std::clamp(CGRectGetMidX(saved)-d/2,CGRectGetMinX(safe),CGRectGetMaxX(safe)-d),std::clamp(CGRectGetMidY(saved)-d/2,CGRectGetMinY(safe),CGRectGetMaxY(safe)-d),d,d);}
  else b.frame=CGRectMake(CGRectGetMaxX(safe)-16-side-(columns-1-i%columns)*(side+10),std::max(CGRectGetMinY(safe),CGRectGetMaxY(safe)-(6.+i/columns)*(side+10)),side,side);
  [b updateSnapshot:frame];[b refreshAim];if(labelsChanged){b.accessibilityLabel=[NSString stringWithFormat:self.english?@"Hero ability %u":@"英雄技能 %u",i+1];
  b.accessibilityHint=self.holdForAutocast?(self.english?@"Tap to cast; drag to aim; hold for autocast; pull down from the bottom chevron to inspect":@"轻点施法；拖动瞄准；长按切换自动施法；从底部箭头下拉查看"):(self.english?@"Tap to cast; drag to aim; hold to inspect; pull down from the bottom chevron for autocast":@"轻点施法；拖动瞄准；长按查看；从底部箭头下拉切换自动施法");}
  if(!contentChanged&&b.artwork&&CGSizeEqualToSize(b.artwork.size,b.bounds.size))continue;
  // Lazily make one atlas only when an actual button needs new pixels.
  if(!atlasAttempted){
   atlasAttempted=YES;
   NSData* data=[NSData dataWithBytes:frame->bgra->data() length:frame->bgra->size()];
   provider=data?CGDataProviderCreateWithCFData((__bridge CFDataRef)data):nullptr;space=provider?CGColorSpaceCreateDeviceRGB():nullptr;
   atlas=space?CGImageCreate(frame->width,frame->height,8,32,frame->width*4,space,CGBitmapInfo(kCGBitmapByteOrder32Little)|CGBitmapInfo(kCGImageAlphaNoneSkipFirst),provider,nullptr,false,kCGRenderingIntentDefault):nullptr;
  }
  if(atlas){auto r=frame->state.cells[b.slot].rect;CGRect cropRect=CGRectMake(r.left*frame->sourceWidth-frame->left,r.top*frame->sourceHeight-frame->top,r.width()*frame->sourceWidth,r.height()*frame->sourceHeight);CGImageRef crop=CGImageCreateWithImageInRect(atlas,cropRect);
   if(crop){b.artwork=RFCircularArtwork([UIImage imageWithCGImage:crop],b.bounds.size,accent,surface,NO);CGImageRelease(crop);[b setNeedsDisplay];}}
 }
 if(atlas)CGImageRelease(atlas);if(space)CGColorSpaceRelease(space);if(provider)CGDataProviderRelease(provider);
}
- (void)willMoveToSuperview:(UIView*)parent {if(!parent)for(RFHeroSkillButton* b in self.buttons)[b cancel];[super willMoveToSuperview:parent];}
@end
