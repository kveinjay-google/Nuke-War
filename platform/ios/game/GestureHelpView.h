#pragma once
#import <UIKit/UIKit.h>
#import <QuartzCore/QuartzCore.h>
#include "GestureHelpContent.h"
#include "SkillGesturePreferences.h"

// Kept in its own view so launcher navigation can retain the current lesson.
// The illustration displays one generated atlas cell; no drawing substitutes
// for the artwork. Missing optional art never removes or hides instructions.
@interface RFGestureHelpView : UIView {
  BOOL _english;
  BOOL _holdForAutocast;
  NSArray<NSDictionary*>* _lessons;
  UIScrollView* _scroll;
  UIView* _canvas;
  UIView* _illustration;
  UIImage* _atlas;
  UILabel* _title;
  UILabel* _before;
  NSMutableArray<UILabel*>* _steps;
  UILabel* _notes;
  UIView* _navigationBar;
  UIButton* _previous;
  UIButton* _topics;
  UIButton* _next;
  UILabel* _position;
}
@property(nonatomic,readonly) NSInteger currentPage;
- (instancetype)initWithEnglish:(BOOL)english;
- (void)refreshWithEnglish:(BOOL)english;
- (void)showLesson:(NSInteger)index;
@end

@implementation RFGestureHelpView
- (UIColor*)headingColor {return [UIColor colorWithRed:.94 green:.87 blue:.66 alpha:1];}
- (UILabel*)readerLabel:(NSString*)identifier size:(CGFloat)size weight:(UIFontWeight)weight {
  UILabel* label=[UILabel new];label.numberOfLines=0;
  label.textColor=[UIColor colorWithRed:.88 green:.92 blue:.97 alpha:1];
  label.font=[[UIFontMetrics defaultMetrics] scaledFontForFont:[UIFont systemFontOfSize:size weight:weight]];
  label.adjustsFontForContentSizeCategory=YES;label.accessibilityIdentifier=identifier;
  [_canvas addSubview:label];return label;
}
- (UIButton*)navigationButton:(NSString*)identifier action:(SEL)action {
  UIButton* button=[UIButton buttonWithType:UIButtonTypeSystem];
  UIButtonConfiguration* config=UIButtonConfiguration.filledButtonConfiguration;
  config.baseBackgroundColor=[UIColor colorWithRed:.13 green:.22 blue:.32 alpha:1];
  config.baseForegroundColor=[self headingColor];config.cornerStyle=UIButtonConfigurationCornerStyleMedium;
  config.contentInsets=NSDirectionalEdgeInsetsMake(8,6,8,6);
  config.titleTextAttributesTransformer=^NSDictionary*(NSDictionary* attributes){
    NSMutableDictionary* result=[attributes mutableCopy];
    result[NSFontAttributeName]=[UIFont systemFontOfSize:16 weight:UIFontWeightSemibold];return result;
  };
  button.configuration=config;button.accessibilityIdentifier=identifier;
  if(action)[button addTarget:self action:action forControlEvents:UIControlEventTouchUpInside];
  [_navigationBar addSubview:button];return button;
}
- (instancetype)initWithEnglish:(BOOL)english {
  if((self=[super initWithFrame:CGRectZero])){
    self.accessibilityIdentifier=@"launcher.gestures";
    _scroll=[UIScrollView new];_scroll.alwaysBounceVertical=YES;_scroll.showsHorizontalScrollIndicator=NO;
    _scroll.accessibilityIdentifier=@"launcher.gestures.scroll";
    [self addSubview:_scroll];_canvas=[UIView new];[_scroll addSubview:_canvas];
    _atlas=[UIImage imageNamed:@"gesture-guide-atlas.png"];
    _illustration=[UIView new];_illustration.clipsToBounds=YES;
    _illustration.userInteractionEnabled=NO;_illustration.isAccessibilityElement=NO;
    _illustration.layer.contents=(__bridge id)_atlas.CGImage;
    _illustration.layer.contentsGravity=kCAGravityResize;
    _illustration.layer.contentsScale=_atlas?_atlas.scale:UIScreen.mainScreen.scale;
    [_canvas addSubview:_illustration];
    _navigationBar=[UIView new];_navigationBar.backgroundColor=[UIColor colorWithRed:.025 green:.055 blue:.09 alpha:1];
    [self addSubview:_navigationBar];
    _previous=[self navigationButton:@"launcher.gestures.previous" action:@selector(previousLesson)];
    _topics=[self navigationButton:@"launcher.gestures.topics" action:NULL];_topics.showsMenuAsPrimaryAction=YES;
    _next=[self navigationButton:@"launcher.gestures.next" action:@selector(nextLesson)];
    _position=[UILabel new];_position.font=[UIFont monospacedDigitSystemFontOfSize:16 weight:UIFontWeightMedium];
    _position.textColor=[self headingColor];_position.textAlignment=NSTextAlignmentCenter;
    _position.accessibilityIdentifier=@"launcher.gestures.position";[_navigationBar addSubview:_position];
    [NSNotificationCenter.defaultCenter addObserver:self selector:@selector(preferencesChanged:) name:NSUserDefaultsDidChangeNotification object:nil];
    [NSNotificationCenter.defaultCenter addObserver:self selector:@selector(textSizeChanged:) name:UIContentSizeCategoryDidChangeNotification object:nil];
    [self refreshWithEnglish:english];
  }return self;
}
- (void)dealloc {[NSNotificationCenter.defaultCenter removeObserver:self];}
- (void)preferencesChanged:(NSNotification*)notification {
  (void)notification;
  // Defaults can be written by workers; UIKit changes stay on the main queue.
  if(!NSThread.isMainThread){
    __weak RFGestureHelpView* weakSelf=self;
    dispatch_async(dispatch_get_main_queue(),^{
      RFGestureHelpView* owner=weakSelf;if(owner)[owner refreshWithEnglish:owner->_english];
    });
    return;
  }
  [self refreshWithEnglish:_english];
}
- (void)textSizeChanged:(NSNotification*)notification {(void)notification;[self rebuildLessonResetScroll:NO];}
- (void)refreshWithEnglish:(BOOL)english {
  BOOL hold=refrozen::ios::skillgestures::holdForAutocast([NSUserDefaults.standardUserDefaults dictionaryForKey:@"ReFrozen.TouchControls.v1"]);
  if(_lessons&&english==_english&&hold==_holdForAutocast)return;
  _english=english;_holdForAutocast=hold;
  _lessons=refrozen::ios::gesturehelp::pages(english,hold);
  [self rebuildLessonResetScroll:NO];
}
- (void)showLesson:(NSInteger)index {
  NSInteger next=refrozen::ios::gesturehelp::clampPage(index);
  if(next==_currentPage)return;
  _currentPage=next;[self rebuildLessonResetScroll:YES];
  UIAccessibilityPostNotification(UIAccessibilityScreenChangedNotification,_title);
}
- (void)previousLesson {[self showLesson:refrozen::ios::gesturehelp::adjacentPage(_currentPage,-1)];}
- (void)nextLesson {[self showLesson:refrozen::ios::gesturehelp::adjacentPage(_currentPage,1)];}
- (void)setReaderText:(NSString*)text label:(UILabel*)label {
  NSMutableParagraphStyle* style=[NSMutableParagraphStyle new];style.lineSpacing=4;
  style.lineBreakMode=NSLineBreakByWordWrapping;
  label.attributedText=[[NSAttributedString alloc] initWithString:text attributes:@{NSParagraphStyleAttributeName:style}];
}
- (void)rebuildLessonResetScroll:(BOOL)resetScroll {
  using namespace refrozen::ios::gesturehelp;
  if(!_lessons.count)return;
  _currentPage=clampPage(_currentPage);
  [_title removeFromSuperview];[_before removeFromSuperview];[_notes removeFromSuperview];
  for(UILabel* label in _steps)[label removeFromSuperview];_steps=[NSMutableArray array];
  NSDictionary* lesson=_lessons[_currentPage];NSString* topic=lesson[@"id"];
  _title=[self readerLabel:@"launcher.gestures.title" size:28 weight:UIFontWeightBold];
  _title.text=lesson[@"title"];_title.textColor=[self headingColor];_title.accessibilityTraits|=UIAccessibilityTraitHeader;
  _before=[self readerLabel:@"launcher.gestures.before" size:18 weight:UIFontWeightSemibold];
  [self setReaderText:lesson[@"before"] label:_before];
  NSUInteger number=1;
  for(NSDictionary* step in lesson[@"steps"]){
    UILabel* label=[self readerLabel:[NSString stringWithFormat:@"launcher.gestures.%@.%@",topic,step[@"action"]] size:18 weight:UIFontWeightRegular];
    [self setReaderText:[NSString stringWithFormat:@"%lu. %@",(unsigned long)number++,step[@"text"]] label:label];[_steps addObject:label];
  }
  _notes=[self readerLabel:@"launcher.gestures.notes" size:17 weight:UIFontWeightRegular];
  _notes.textColor=[UIColor colorWithRed:.78 green:.85 blue:.93 alpha:1];
  NSString* caution=localized(_english,@"注意",@"Keep in mind");
  [self setReaderText:[NSString stringWithFormat:@"%@\n%@",caution,[lesson[@"notes"] componentsJoinedByString:@"\n\n"]] label:_notes];
  _illustration.hidden=(_atlas==nil);
  _illustration.layer.contentsRect=CGRectMake((_currentPage%3)/3.0,(_currentPage/3)/4.0,1.0/3.0,1.0/4.0);
  _previous.enabled=_currentPage>0;_next.enabled=_currentPage<pageCount-1;
  UIButtonConfiguration* previous=_previous.configuration;previous.title=localized(_english,@"上一页",@"Back");_previous.configuration=previous;
  UIButtonConfiguration* next=_next.configuration;next.title=localized(_english,@"下一页",@"Next");_next.configuration=next;
  UIButtonConfiguration* topics=_topics.configuration;topics.title=localized(_english,@"目录",@"Topics");_topics.configuration=topics;
  _previous.accessibilityLabel=localized(_english,@"上一课",@"Previous lesson");
  _next.accessibilityLabel=localized(_english,@"下一课",@"Next lesson");
  _topics.accessibilityLabel=localized(_english,@"选择教程主题",@"Choose a tutorial topic");
  _position.text=[NSString stringWithFormat:@"%ld / %ld",(long)_currentPage+1,(long)pageCount];
  _position.accessibilityLabel=[NSString stringWithFormat:localized(_english,@"第 %ld 页，共 %ld 页",@"Page %ld of %ld"),(long)_currentPage+1,(long)pageCount];
  NSMutableArray<UIMenuElement*>* choices=[NSMutableArray array];
  __weak RFGestureHelpView* weakSelf=self;
  for(NSInteger i=0;i<pageCount;i++){
    NSString* title=[NSString stringWithFormat:@"%02ld  %@",(long)i+1,_lessons[i][@"title"]];
    UIAction* action=[UIAction actionWithTitle:title image:nil identifier:nil handler:^(__unused UIAction* selected){[weakSelf showLesson:i];}];
    action.state=i==_currentPage?UIMenuElementStateOn:UIMenuElementStateOff;[choices addObject:action];
  }
  _topics.menu=[UIMenu menuWithTitle:localized(_english,@"触控教程",@"Touch controls") children:choices];
  [self setNeedsLayout];[self layoutIfNeeded];
  if(resetScroll)_scroll.contentOffset=CGPointZero;
}
- (CGFloat)placeLabel:(UILabel*)label x:(CGFloat)x y:(CGFloat)y width:(CGFloat)width {
  CGFloat height=ceil([label sizeThatFits:CGSizeMake(width,CGFLOAT_MAX)].height);
  label.frame=CGRectMake(x,y,width,height);return CGRectGetMaxY(label.frame);
}
- (void)layoutSubviews {
  [super layoutSubviews];
  CGFloat width=CGRectGetWidth(self.bounds),height=CGRectGetHeight(self.bounds);
  if(width<=0||height<=0)return;
  const CGFloat margin=width<500?16:24,barHeight=56;
  _scroll.frame=CGRectMake(0,0,width,MAX(0,height-barHeight));
  _navigationBar.frame=CGRectMake(0,MAX(0,height-barHeight),width,MIN(height,barHeight));
  CGFloat navWidth=MIN(620.0,MAX(0,width-2*margin)),gap=8,countWidth=64;
  CGFloat buttonWidth=MAX(0,(navWidth-countWidth-3*gap)/3),x=(width-navWidth)/2;
  _previous.frame=CGRectMake(x,6,buttonWidth,44);x+=buttonWidth+gap;
  _position.frame=CGRectMake(x,6,countWidth,44);x+=countWidth+gap;
  _topics.frame=CGRectMake(x,6,buttonWidth,44);x+=buttonWidth+gap;
  _next.frame=CGRectMake(x,6,buttonWidth,44);
  CGFloat readingWidth=MIN(1100.0,MAX(0,width-2*margin)),left=(width-readingWidth)/2;
  // Short landscape phones must show the title and first step immediately.
  BOOL columns=_atlas&&(width>=680||(width>=520&&height<width*.65));
  CGFloat artWidth=columns?MIN(400.0,readingWidth*.36):readingWidth;
  CGFloat artHeight=0;
  if(_atlas&&_atlas.size.width>0)artHeight=artWidth*(_atlas.size.height/4.0)/(_atlas.size.width/3.0);
  CGFloat textX=columns?left+artWidth+28:left;
  CGFloat textWidth=columns?readingWidth-artWidth-28:readingWidth;
  CGFloat y=20;
  if(_atlas){
    _illustration.frame=CGRectMake(left,y,artWidth,artHeight);
    if(!columns)y+=artHeight+24;
  }
  y=[self placeLabel:_title x:textX y:y width:textWidth]+18;
  y=[self placeLabel:_before x:textX y:y width:textWidth]+24;
  for(UILabel* step in _steps)y=[self placeLabel:step x:textX y:y width:textWidth]+20;
  y=[self placeLabel:_notes x:textX y:y+4 width:textWidth]+28;
  CGFloat contentHeight=MAX(y,_atlas?artHeight+40:0);
  _canvas.frame=CGRectMake(0,0,width,contentHeight);_scroll.contentSize=CGSizeMake(width,contentHeight);
}
@end
