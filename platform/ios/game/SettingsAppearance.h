#pragma once
#import <UIKit/UIKit.h>
#import <QuartzCore/QuartzCore.h>

// Native settings chrome: no gameplay texture atlas, raster stretching or
// animated materials. Colors are opaque so the world cannot show through.
static UIColor* RFSettingsColor(NSInteger race,NSInteger role) {
  static const unsigned colors[4][5]={
    {0x243447,0x33495f,0x43596e,0x245da6,0xc9ad76},
    {0x392e2c,0x4b3b36,0x604b43,0xa13f32,0xc99c77},
    {0x302d45,0x423d5b,0x554e70,0x7251aa,0xbab0da},
    {0x253a3d,0x344d51,0x446167,0x28796f,0x9ebeb4}
  };
  unsigned rgb=colors[MAX(0,MIN(3,race))][MAX(0,MIN(4,role))];
  return [UIColor colorWithRed:((rgb>>16)&255)/255. green:((rgb>>8)&255)/255. blue:(rgb&255)/255. alpha:1];
}
static UIColor* RFSettingsText(){return [UIColor colorWithRed:.95 green:.96 blue:.97 alpha:1];}

@interface RFSettingsButton:UIButton
@property(nonatomic) NSInteger settingsRace;
@property(nonatomic) BOOL navigationStyle;
@property(nonatomic) BOOL primaryAction;
@property(nonatomic,strong) CAGradientLayer* metal;
@property(nonatomic,strong) CALayer* selectionMark;
@end
@implementation RFSettingsButton
- (instancetype)initWithFrame:(CGRect)frame {
  if((self=[super initWithFrame:frame])){
    _metal=[CAGradientLayer layer];_metal.cornerRadius=7;[self.layer insertSublayer:_metal atIndex:0];
    _selectionMark=[CALayer layer];[self.layer addSublayer:_selectionMark];
    self.layer.cornerRadius=7;self.layer.borderWidth=1.5;self.layer.shadowColor=UIColor.blackColor.CGColor;self.layer.shadowOffset=CGSizeMake(0,2);self.layer.shadowRadius=2;self.layer.shadowOpacity=.65;[self refreshSettingsMaterial];
  }return self;
}
- (void)refreshSettingsMaterial {
  UIColor* base=RFSettingsColor(self.settingsRace,(self.selected||self.primaryAction)?3:2);
  self.backgroundColor=self.navigationStyle&&!self.selected?UIColor.clearColor:base;
  self.metal.hidden=self.navigationStyle||self.highlighted;
  self.metal.colors=@[(id)[UIColor colorWithWhite:1 alpha:.22].CGColor,(id)UIColor.clearColor.CGColor,(id)[UIColor colorWithWhite:0 alpha:.24].CGColor];
  self.layer.borderWidth=self.navigationStyle?0:1.5;self.layer.cornerRadius=self.navigationStyle?0:7;self.metal.cornerRadius=self.layer.cornerRadius;self.layer.shadowOpacity=self.navigationStyle?0:.65;
  self.layer.borderColor=(self.selected?RFSettingsColor(self.settingsRace,4):[UIColor colorWithWhite:.82 alpha:.38]).CGColor;
  self.selectionMark.backgroundColor=RFSettingsColor(self.settingsRace,4).CGColor;
  self.selectionMark.hidden=!self.selected||self.primaryAction;
  self.alpha=self.enabled?(self.highlighted?.78:1):.55;
}
- (void)setSettingsRace:(NSInteger)value {_settingsRace=value;[self refreshSettingsMaterial];}
- (void)setNavigationStyle:(BOOL)value {_navigationStyle=value;[self refreshSettingsMaterial];}
- (void)setSelected:(BOOL)value {[super setSelected:value];[self refreshSettingsMaterial];}
- (void)setHighlighted:(BOOL)value {[super setHighlighted:value];[self refreshSettingsMaterial];}
- (void)setEnabled:(BOOL)value {[super setEnabled:value];[self refreshSettingsMaterial];}
- (void)layoutSubviews {
  [super layoutSubviews];[CATransaction begin];[CATransaction setDisableActions:YES];
  self.metal.frame=self.bounds;self.selectionMark.frame=self.navigationStyle?CGRectMake(12,7,6,MAX(0,self.bounds.size.height-14)):CGRectMake(CGRectGetMidX(self.bounds)-4,-4,8,8);self.selectionMark.transform=self.navigationStyle?CATransform3DIdentity:CATransform3DMakeRotation(M_PI_4,0,0,1);self.selectionMark.cornerRadius=1;
  [CATransaction commit];
}
@end

// A noninteractive metal indicator; the enclosing row remains the accessible control.
@interface RFMetalSwitch:UIView
@property(nonatomic) BOOL on;
@property(nonatomic,strong) UIColor* onTintColor;
@property(nonatomic,strong) CAGradientLayer* track;
@property(nonatomic,strong) CAGradientLayer* knob;
@end
@implementation RFMetalSwitch
- (instancetype)initWithFrame:(CGRect)frame {
 if((self=[super initWithFrame:frame])){
  _track=[CAGradientLayer layer];_knob=[CAGradientLayer layer];[self.layer addSublayer:_track];[self.layer addSublayer:_knob];
  self.layer.shadowColor=UIColor.blackColor.CGColor;self.layer.shadowOffset=CGSizeMake(0,1);self.layer.shadowRadius=2;self.layer.shadowOpacity=.7;
 }return self;
}
- (void)setOn:(BOOL)value{_on=value;[self setNeedsLayout];}
- (void)setOnTintColor:(UIColor*)value{_onTintColor=value;[self setNeedsLayout];}
- (void)sizeToFit{self.bounds=CGRectMake(0,0,64,30);}
- (void)layoutSubviews{
 [super layoutSubviews];[CATransaction begin];[CATransaction setDisableActions:YES];
 _track.frame=self.bounds;_track.cornerRadius=self.bounds.size.height/2;_track.borderWidth=1.5;_track.borderColor=[UIColor colorWithWhite:.76 alpha:1].CGColor;
 _track.colors=self.on?@[(id)[UIColor colorWithRed:.10 green:.34 blue:.73 alpha:1].CGColor,(id)(self.onTintColor?:UIColor.blueColor).CGColor]:@[(id)[UIColor colorWithWhite:.12 alpha:1].CGColor,(id)[UIColor colorWithWhite:.29 alpha:1].CGColor];
 CGFloat d=self.bounds.size.height-6;_knob.frame=CGRectMake(self.on?self.bounds.size.width-d-3:3,3,d,d);_knob.cornerRadius=d/2;_knob.borderWidth=1;_knob.borderColor=UIColor.blackColor.CGColor;
 _knob.colors=@[(id)[UIColor colorWithRed:.93 green:.91 blue:.85 alpha:1].CGColor,(id)[UIColor colorWithWhite:.56 alpha:1].CGColor];
 [CATransaction commit];
}
@end
