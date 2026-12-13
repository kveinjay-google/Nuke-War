#pragma once
#import <UIKit/UIKit.h>
#include "GestureHelpContent.h"

// One measured reading page at a time. Text is split at composed-character
// boundaries, never clipped or shrunk to fit a fixed number of pages.
@interface RFPagedControlsHelp:UIView
@property(nonatomic,strong) NSArray<NSArray*>* sections;
@property(nonatomic,strong) NSMutableArray<NSDictionary*>* pages;
@property(nonatomic,strong) UILabel *heading,*body,*position;
@property(nonatomic,strong) UIView* illustration;
@property(nonatomic,strong) UIButton *previous,*next,*topics,*input;
@property(nonatomic,strong) UIImage* atlas;
@property(nonatomic) NSInteger page;
@property(nonatomic) BOOL english;
@property(nonatomic) CGSize measuredSize;
@property(nonatomic) CGFloat measuredFont;
@end
@implementation RFPagedControlsHelp
- (instancetype)initWithFrame:(CGRect)frame {
 if((self=[super initWithFrame:frame])){
  self.accessibilityIdentifier=@"rf.touch.help.reader";
  _atlas=[UIImage imageNamed:@"gesture-guide-atlas.png"];
  _illustration=[UIView new];_illustration.layer.contents=(__bridge id)_atlas.CGImage;_illustration.clipsToBounds=YES;_illustration.accessibilityIdentifier=@"rf.touch.help.art";[self addSubview:_illustration];
  _heading=[UILabel new];_heading.numberOfLines=0;_heading.textColor=RFSettingsColor(0,4);_heading.accessibilityIdentifier=@"rf.touch.help.heading";[self addSubview:_heading];
  _body=[UILabel new];_body.numberOfLines=0;_body.textColor=RFSettingsText();_body.accessibilityIdentifier=@"rf.touch.help.body";[self addSubview:_body];
  _position=[UILabel new];_position.textAlignment=NSTextAlignmentCenter;_position.textColor=RFSettingsText();_position.accessibilityIdentifier=@"rf.touch.help.position";[self addSubview:_position];
  _previous=[self button:@"rf.touch.help.previous" action:@selector(previousPage)];_next=[self button:@"rf.touch.help.next" action:@selector(nextPage)];_topics=[self button:@"rf.touch.help.topics" action:NULL];_topics.showsMenuAsPrimaryAction=YES;
  for(NSNumber* direction in @[@(UISwipeGestureRecognizerDirectionLeft),@(UISwipeGestureRecognizerDirectionRight)]){UISwipeGestureRecognizer* swipe=[[UISwipeGestureRecognizer alloc]initWithTarget:self action:@selector(swipe:)];swipe.direction=(UISwipeGestureRecognizerDirection)direction.integerValue;[self addGestureRecognizer:swipe];}
 }
 return self;
}
- (UIButton*)button:(NSString*)identifier action:(SEL)action {
 RFSettingsButton* b=[[RFSettingsButton alloc]init];[b setTitleColor:RFSettingsText() forState:UIControlStateNormal];b.titleLabel.font=[UIFont systemFontOfSize:16 weight:UIFontWeightSemibold];b.accessibilityIdentifier=identifier;if(action)[b addTarget:self action:action forControlEvents:UIControlEventTouchUpInside];[self addSubview:b];return b;
}
- (void)previousPage {[self go:self.page-1];}
- (void)nextPage {[self go:self.page+1];}
- (void)swipe:(UISwipeGestureRecognizer*)gesture {[self go:self.page+(gesture.direction==UISwipeGestureRecognizerDirectionLeft?1:-1)];}
- (void)go:(NSInteger)page {
 if(page<0||page>=self.pages.count)return;self.page=page;
 if(!UIAccessibilityIsReduceMotionEnabled()){CATransition* fade=[CATransition animation];fade.type=kCATransitionFade;fade.duration=.18;[self.body.layer addAnimation:fade forKey:@"page"];[self.illustration.layer addAnimation:fade forKey:@"page"];}
 [self showPage];UIAccessibilityPostNotification(UIAccessibilityScreenChangedNotification,self.heading);
}
- (void)showPage {
 if(!self.pages.count)return;self.page=MAX(0,MIN(self.page,(NSInteger)self.pages.count-1));NSDictionary* page=self.pages[self.page];NSArray* section=self.sections[[page[@"section"] integerValue]];
 self.heading.text=section[1];self.body.text=page[@"text"];
 CGRect textFrame=self.body.frame;
 textFrame.size.height=ceil([self.body sizeThatFits:CGSizeMake(textFrame.size.width,CGFLOAT_MAX)].height);
 self.body.frame=textFrame;
 self.previous.enabled=self.page>0;self.next.enabled=self.page+1<self.pages.count;
 [self.previous setTitle:self.english?@"Previous":@"上一页" forState:UIControlStateNormal];[self.next setTitle:self.english?@"Next":@"下一页" forState:UIControlStateNormal];[self.topics setTitle:self.english?@"Topics":@"目录" forState:UIControlStateNormal];self.position.text=[NSString stringWithFormat:@"%ld / %lu",(long)self.page+1,(unsigned long)self.pages.count];
 NSArray* atlasTopics=@[@"selection",@"commands",@"camera",@"cancel",@"skills",@"autocast",@"inventory",@"build",@"follow",@"shops",@"groups",@"layout"];
 NSUInteger index=[atlasTopics indexOfObject:section[0]];if(index==NSNotFound)index=11;
 self.illustration.hidden=!self.atlas;self.illustration.layer.contentsRect=CGRectMake((index%3)/3.,(index/3)/4.,1./3.,1./4.);
 self.input.hidden=![section[0] isEqual:@"text"];
}
- (void)layoutSubviews {
 [super layoutSubviews];CGFloat w=self.bounds.size.width,h=self.bounds.size.height;if(w<1||h<1)return;
 // Illustration accompanies the heading; the reading area uses the full width.
 // Larger text creates more pages instead of shrinking or introducing scrolling.
 CGFloat margin=w<600?16:32,footer=56;
 CGFloat headerHeight=h>=420?132:80,bodyTop=headerHeight+12;
 CGFloat bodyHeight=MAX(28,h-footer-bodyTop-54);
 CGFloat textX=margin,textW=MAX(40,w-2*margin);
 CGFloat ratio=self.atlas?self.atlas.size.height*3/(self.atlas.size.width*4):.75;
 CGFloat artH=headerHeight-12,artW=MIN(textW*.28,artH/MAX(.1,ratio));
 artH=artW*ratio;
 self.illustration.frame=CGRectMake(w-margin-artW,6,artW,artH);
 self.heading.font=[UIFont systemFontOfSize:w>=720?32:26 weight:UIFontWeightSemibold];
 self.heading.frame=CGRectMake(textX,8,MAX(40,textW-artW-24),headerHeight-12);
 CGFloat font=MIN(34,[[UIFontMetrics defaultMetrics] scaledValueForValue:w>=720?26:23]);
 self.body.font=[UIFont systemFontOfSize:font];
 self.body.frame=CGRectMake(textX,bodyTop,textW,bodyHeight);
 CGFloat navW=MIN(w-2*margin,620),x=(w-navW)/2,bw=(navW-80-24)/3,y=h-50;
 self.previous.frame=CGRectMake(x,y,bw,44);self.position.frame=CGRectMake(x+bw+8,y,80,44);self.topics.frame=CGRectMake(x+bw+96,y,bw,44);self.next.frame=CGRectMake(x+2*bw+104,y,bw,44);self.input.frame=CGRectMake(textX,h-footer-50,MIN(textW,280),44);
 if(!CGSizeEqualToSize(self.measuredSize,self.bounds.size)||self.measuredFont!=font||!self.pages){
  NSInteger oldSection=self.pages.count?[self.pages[MIN(self.page,(NSInteger)self.pages.count-1)][@"section"] integerValue]:0;
  self.measuredSize=self.bounds.size;self.measuredFont=font;self.pages=[NSMutableArray array];NSMutableArray* menu=[NSMutableArray array];
  for(NSUInteger i=0;i<self.sections.count;i++){
   NSArray* section=self.sections[i];NSUInteger first=self.pages.count;NSString* remaining=section[2];
   while(remaining.length){
    NSUInteger lo=1,hi=remaining.length,best=1;
    while(lo<=hi){NSUInteger n=lo+(hi-lo)/2;NSString* part=[remaining substringToIndex:n];CGFloat height=[part boundingRectWithSize:CGSizeMake(textW,CGFLOAT_MAX) options:NSStringDrawingUsesLineFragmentOrigin|NSStringDrawingUsesFontLeading attributes:@{NSFontAttributeName:self.body.font} context:nil].size.height;if(ceil(height)<=bodyHeight){best=n;lo=n+1;}else hi=n-1;}
    NSRange composed=[remaining rangeOfComposedCharacterSequenceAtIndex:best-1];best=MAX(1,NSMaxRange(composed)<=best?best:composed.location);
    if(best<remaining.length){NSString* part=[remaining substringToIndex:best];NSRange boundary=[part rangeOfCharacterFromSet:[NSCharacterSet characterSetWithCharactersInString:@"。！？\n. "] options:NSBackwardsSearch];if(boundary.location!=NSNotFound&&boundary.location>best/2)best=NSMaxRange(boundary);}
    [self.pages addObject:@{@"section":@(i),@"text":[remaining substringToIndex:best]}];remaining=[remaining substringFromIndex:best];
   }
   __weak RFPagedControlsHelp* weakSelf=self;[menu addObject:[UIAction actionWithTitle:section[1] image:nil identifier:nil handler:^(__unused UIAction* a){[weakSelf go:first];}]];
   if(i==oldSection)self.page=first;
  }
  self.topics.menu=[UIMenu menuWithChildren:menu];
 }
 [self showPage];
}
@end
