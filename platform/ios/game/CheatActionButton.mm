#import "CheatActionButton.h"
#import <AudioToolbox/AudioToolbox.h>
#import <QuartzCore/QuartzCore.h>

@implementation RFCheatActionButton
- (instancetype)initWithFrame:(CGRect)frame {
  if((self=[super initWithFrame:frame])){
    self.layer.cornerRadius=8;self.layer.borderWidth=1;
    self.contentEdgeInsets=UIEdgeInsetsMake(12,14,12,14);
    self.titleLabel.font=[UIFont systemFontOfSize:16 weight:UIFontWeightSemibold];
    self.titleLabel.numberOfLines=2;self.titleLabel.textAlignment=NSTextAlignmentCenter;
    [self setTitleColor:UIColor.whiteColor forState:UIControlStateNormal];
    [self setTitleColor:[UIColor colorWithWhite:1 alpha:.4] forState:UIControlStateDisabled];
    [self addTarget:self action:@selector(pressSound) forControlEvents:UIControlEventTouchDown];
    [self updatePressAppearance];
  }return self;
}
- (void)pressSound {
  // The short system input click follows the device's sound/silent policy.
  // Do not play from setHighlighted: UIKit can call it repeatedly while dragging.
  if(self.enabled)AudioServicesPlaySystemSound(1104);
}
- (void)updatePressAppearance {
  BOOL pressed=self.enabled&&self.highlighted;
  self.transform=pressed?CGAffineTransformMakeScale(.96,.96):CGAffineTransformIdentity;
  self.backgroundColor=[self.tintColor colorWithAlphaComponent:pressed?.36:.16];
  self.layer.borderColor=[self.tintColor colorWithAlphaComponent:pressed?1:.6].CGColor;
}
- (void)setHighlighted:(BOOL)highlighted {
  [super setHighlighted:highlighted];[self updatePressAppearance];
}
- (void)setEnabled:(BOOL)enabled {
  [super setEnabled:enabled];if(!enabled)[super setHighlighted:NO];[self updatePressAppearance];
}
- (void)tintColorDidChange {
  [super tintColorDidChange];[self updatePressAppearance];
}
@end
