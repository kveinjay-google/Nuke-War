#import "TouchControls.h"
#import "TouchButtonArtwork.h"
#import "TouchControlsModel.h"
#include "TouchJoystickModel.h"
#include "PerformanceStats.h"
#include "ProcessStats.h"
#include "runtime/hle/native_runtime_options.h"
#import "TouchTextInput.h"
#include "TouchTextBridge.h"
#include "GameCheatBridge.h"
#import "CheatActionButton.h"
#include "CameraFollow.h"
#include "PopupIdle.h"
#include "HudPresentation.h"
#include "GuestScoreScreen.h"
#include "PortraitLayout.h"
#import <QuartzCore/QuartzCore.h>
#include "RaceTheme.h"
#include "SettingsAppearance.h"
#include "PagedControlsHelp.h"
#include "TouchSelection.h"
#include "ControlGroups.h"
#include "CommandPopup.h"
#include "HeroMovementModel.h"
#include "CommandGestureModel.h"
#include "SkillGesturePreferences.h"
#include "CameraGesturePreferences.h"
#include "DisplayPolicy.h"
#include "GraphicsPreferences.h"
#import <UIKit/UIKit.h>
#import <GameController/GameController.h>
#import <objc/runtime.h>
#import <UIKit/UIGestureRecognizerSubclass.h>
#include <SDL3/SDL.h>
#include "runtime/runtime.h"
#include "runtime/display.h"
#include "runtime/cursor.h"
#include "runtime/hle/present.h"
#include "runtime/hle/native_touch_event.h"
#include "runtime/hle/native_text_event.h"
#include "runtime/hle/native_cancel_event.h"
#include "runtime/hle/guest_locale.h"
#include <map>
#include <set>
#include <string>
using namespace refrozen::ios;
using RFPoint=refrozen::ios::Point;
namespace {
constexpr SDL_MouseID kNativeTouch=SDL_TOUCH_MOUSEID;
NSString* const kPreferences=@"ReFrozen.TouchControls.v1";
UIColor* Gold(){return [UIColor colorWithRed:.81 green:.65 blue:.31 alpha:1];}
UIColor* Stone(){return [UIColor colorWithRed:.12 green:.105 blue:.085 alpha:1];}
struct Key { const char* name; SDL_Scancode scan; };
const Key keys[]={
{"A",SDL_SCANCODE_A},{"S",SDL_SCANCODE_S},{"H",SDL_SCANCODE_H},{"P",SDL_SCANCODE_P},
{"Q",SDL_SCANCODE_Q},{"W",SDL_SCANCODE_W},{"E",SDL_SCANCODE_E},{"R",SDL_SCANCODE_R},
{"F2",SDL_SCANCODE_F2},{"F3",SDL_SCANCODE_F3},{"F8",SDL_SCANCODE_F8},{"F9",SDL_SCANCODE_F9},{"F11",SDL_SCANCODE_F11},{"O",SDL_SCANCODE_O},{"BACKSPACE",SDL_SCANCODE_BACKSPACE},{"RETURN",SDL_SCANCODE_RETURN},
{"F1",SDL_SCANCODE_F1},{"SPACE",SDL_SCANCODE_SPACE},{"ESC",SDL_SCANCODE_ESCAPE},{"F10",SDL_SCANCODE_F10},
{"1",SDL_SCANCODE_1},{"2",SDL_SCANCODE_2},{"3",SDL_SCANCODE_3},{"4",SDL_SCANCODE_4},{"5",SDL_SCANCODE_5},
{"NUM1",SDL_SCANCODE_KP_1},{"NUM2",SDL_SCANCODE_KP_2},{"NUM4",SDL_SCANCODE_KP_4},
{"NUM5",SDL_SCANCODE_KP_5},{"NUM7",SDL_SCANCODE_KP_7},{"NUM8",SDL_SCANCODE_KP_8},
{"TAB",SDL_SCANCODE_TAB},{"B",SDL_SCANCODE_B},{"M",SDL_SCANCODE_M},{"D",SDL_SCANCODE_D},{"F",SDL_SCANCODE_F},
{"G",SDL_SCANCODE_G},{"T",SDL_SCANCODE_T},{"V",SDL_SCANCODE_V},{"Z",SDL_SCANCODE_Z},{"X",SDL_SCANCODE_X},{"C",SDL_SCANCODE_C},
{"I",SDL_SCANCODE_I},{"J",SDL_SCANCODE_J},{"K",SDL_SCANCODE_K},{"L",SDL_SCANCODE_L},
{"N",SDL_SCANCODE_N},{"U",SDL_SCANCODE_U},{"Y",SDL_SCANCODE_Y},
{"0",SDL_SCANCODE_0},{"6",SDL_SCANCODE_6},{"7",SDL_SCANCODE_7},{"8",SDL_SCANCODE_8},{"9",SDL_SCANCODE_9},
{"F4",SDL_SCANCODE_F4},{"F5",SDL_SCANCODE_F5},{"F6",SDL_SCANCODE_F6},{"F7",SDL_SCANCODE_F7},{"F12",SDL_SCANCODE_F12},
{"INSERT",SDL_SCANCODE_INSERT},{"DELETE",SDL_SCANCODE_DELETE},{"HOME",SDL_SCANCODE_HOME},{"END",SDL_SCANCODE_END},
{"PAGEUP",SDL_SCANCODE_PAGEUP},{"PAGEDOWN",SDL_SCANCODE_PAGEDOWN},
{"UP",SDL_SCANCODE_UP},{"DOWN",SDL_SCANCODE_DOWN},{"LEFT",SDL_SCANCODE_LEFT},{"RIGHT",SDL_SCANCODE_RIGHT},
{"NUM0",SDL_SCANCODE_KP_0},{"NUM3",SDL_SCANCODE_KP_3},{"NUM6",SDL_SCANCODE_KP_6},{"NUM9",SDL_SCANCODE_KP_9},
{"NUM+",SDL_SCANCODE_KP_PLUS},{"NUM-",SDL_SCANCODE_KP_MINUS},{"NUM*",SDL_SCANCODE_KP_MULTIPLY},{"NUM/",SDL_SCANCODE_KP_DIVIDE},
{"NUM.",SDL_SCANCODE_KP_PERIOD},{"NUMENTER",SDL_SCANCODE_KP_ENTER},
{"-",SDL_SCANCODE_MINUS},{"=",SDL_SCANCODE_EQUALS},{"[",SDL_SCANCODE_LEFTBRACKET},{"]",SDL_SCANCODE_RIGHTBRACKET},
{";",SDL_SCANCODE_SEMICOLON},{"'",SDL_SCANCODE_APOSTROPHE},{",",SDL_SCANCODE_COMMA},{".",SDL_SCANCODE_PERIOD},{"/",SDL_SCANCODE_SLASH}};
SDL_Scancode Scan(NSString* name){for(auto k:keys)if([name isEqualToString:@(k.name)])return k.scan;return SDL_SCANCODE_UNKNOWN;}
struct Action { const char* ident;const char* title;const char* binding;int group;double x,y; };
// Coordinates describe centers within the safe-area rectangle. Clusters have
// no giant opaque backing: gaps expose the actual game.
const Action actions[]={
{"select","选择","",0,.055,.22},{"command","命令","",0,.055,.34},
{"attack","攻击","A",1,.935,.29},{"stop","停止","S",1,.935,.41},
{"hold","保持","H",1,.935,.53},{"patrol","巡逻","P",1,.935,.65},
{"follow","跟随","",0,.15,.58},
{"hero","英雄","F1",0,.055,.46},{"base","基地","SPACE",0,.055,.58},
{"townportal","回城","",0,.20,.66},
{"teleport","传送","",0,.26,.66},
{"escape","取消","ESC",0,.24,.52},{"menu","菜单","F10",0,.055,.10},
{"ctrl","编组","",2,.24,.91},{"group1","1","1",2,.34,.91},{"group2","2","2",2,.44,.91},
{"group3","3","3",2,.54,.91},{"group4","4","4",2,.64,.91},{"group5","5","5",2,.74,.91},
{"skillQ","技能","Q",3,.34,.78},{"skillW","技能","W",3,.44,.78},
{"skillE","技能","E",3,.54,.78},{"skillR","技能","R",3,.64,.78},
{"skill5","技能5","",3,.4,.3},{"skill6","技能6","",3,.5,.3},
{"skill7","技能7","",3,.6,.3},{"skill8","技能8","",3,.7,.3},
{"skill9","技能9","",3,.4,.45},{"skill10","技能10","",3,.5,.45},
{"skill11","技能11","",3,.6,.45},{"skill12","技能12","",3,.7,.45},
{"item7","使用","NUM7",4,.72,.18},{"item8","使用","NUM8",4,.82,.18},
{"item4","使用","NUM4",4,.72,.30},{"item5","使用","NUM5",4,.82,.30},
{"item1","使用","NUM1",4,.72,.42},{"item2","使用","NUM2",4,.82,.42},
{"shift","队列","",0,.83,.65},
{"joystick","摇杆","",0,.12,.80},{"control","Ctrl","",2,.24,.70},
// Additional controls start in reserve, avoiding a screen full of icons.
{"move","移动","M",5,.85,.29},{"build","建造","B",5,.85,.41},
{"worker","空闲农民","F8",5,.15,.46},{"hero2","英雄二","F2",5,.15,.34},{"hero3","英雄三","F3",5,.15,.22},
{"subgroup","子组","TAB",5,.83,.53},{"townhall","主基地","BACKSPACE",5,.15,.58},
{"group6","6","6",2,.34,.84},{"group7","7","7",2,.44,.84},{"group8","8","8",2,.54,.84},
{"group9","9","9",2,.64,.84},{"group0","10","0",2,.74,.84},
{"custom1","自定义1","L",5,.34,.58},{"custom2","自定义2","I",5,.44,.58},
{"custom3","自定义3","J",5,.54,.58},{"custom4","自定义4","K",5,.64,.58},
{"custom5","自定义5","N",5,.34,.66},{"custom6","自定义6","U",5,.44,.66},
{"custom7","自定义7","INSERT",5,.54,.66},{"custom8","自定义8","DELETE",5,.64,.66},
{"chat","输入框","RETURN",0,.24,.18},{"learn","学技能","O",5,.74,.78},
{"health","血条","",5,.24,.30},{"quests","任务","F9",5,.34,.18},{"allies","盟友","F11",5,.44,.18}};
const Action* ActionFor(NSString* ident){for(const auto& a:actions)if([ident isEqualToString:@(a.ident)])return &a;return nullptr;}
const Action tabActions[]={
 {"utility.group.2","编队切换按钮","",2,0,0},
 {"utility.group.3","技能切换按钮","",3,0,0},
 {"utility.group.4","物品切换按钮","",4,0,0}};
const Action* TabActionFor(NSString* ident){for(const auto& a:tabActions)if([ident isEqual:@(a.ident)])return &a;return nullptr;}
bool HideableID(NSString* ident){return ActionFor(ident)||TabActionFor(ident);}
NSArray<NSString*>* SkillLayoutIDs(){return @[@"skillQ",@"skillW",@"skillE",@"skillR",@"skill5",@"skill6",@"skill7",@"skill8",@"skill9",@"skill10",@"skill11",@"skill12"];}
NSArray<NSString*>* CustomIconChoices(){return @[@"custom1",@"attack",@"skillQ",@"item7",@"build",@"hero",@"quests",@"health"]; }
bool CustomKeyID(NSString* ident){return ActionFor(ident)&&[ident hasPrefix:@"custom"]; }
NSString* PortraitID(unsigned slot){return slot==portraits::worker?@"portrait.worker":[NSString stringWithFormat:@"portrait.hero.%u",slot];}
bool LayoutID(NSString* ident){
  for(unsigned i=0;i<portraits::count;++i)if([ident isEqual:PortraitID(i)])return true;
  return ActionFor(ident)||[@[@"utility.settings",@"utility.collapse",@"utility.minimap",@"utility.done",@"utility.picker",@"utility.group.2",@"utility.group.3",@"utility.group.4",@"palette"] containsObject:ident];
}
}
#include "CommandPopupPanel.inc"
#include "HeroSkillPanel.inc"
@class RFControls;
@interface RFActionButton:UIButton {
@public
  LayoutDrag layoutDrag;
}
@property(nonatomic,copy) NSString* actionID;
@property(nonatomic) BOOL paintedBadge;
@property(nonatomic) BOOL wideBadge;
@end
@implementation RFActionButton
- (void)layoutSubviews {
  [super layoutSubviews];
  if(!self.paintedBadge)return;
  CGFloat w=self.bounds.size.width,h=self.bounds.size.height;
  // Confine localized text to the painted shelf, including after UIKit relayout.
  self.titleLabel.frame=self.wideBadge?CGRectMake(h+2,2,MAX(0,w-h-8),h-4):
    CGRectMake(w*.18,h*.77,MAX(0,w*.64),h*.18);
}
- (void)setHighlighted:(BOOL)highlighted {
  [super setHighlighted:highlighted];
  // No endless pulsing: immediate, bounded thumb feedback; release is neutral.
  self.transform=highlighted?CGAffineTransformMakeScale(.96,.96):CGAffineTransformIdentity;
  [self viewWithTag:9876].alpha=highlighted?.75:1.;
}
@end
// Own a full-height tap target and preserve the switch's intrinsic size.
// The noninteractive indicator cannot intercept the row's touch delivery.
@interface RFSettingsToggle:RFSettingsButton
@property(nonatomic,strong) RFMetalSwitch* indicator;
@end
@implementation RFSettingsToggle
- (instancetype)initWithFrame:(CGRect)frame {
  if((self=[super initWithFrame:frame])){
    self.indicator=[[RFMetalSwitch alloc]init];self.indicator.userInteractionEnabled=NO;
    self.indicator.isAccessibilityElement=NO;[self addSubview:self.indicator];
    self.contentHorizontalAlignment=UIControlContentHorizontalAlignmentLeft;
  }return self;
}
- (void)layoutSubviews {
  [super layoutSubviews];self.backgroundColor=UIColor.clearColor;self.metal.hidden=YES;self.layer.borderWidth=0;self.layer.shadowOpacity=0;[self.indicator sizeToFit];
  self.indicator.center=CGPointMake(CGRectGetWidth(self.bounds)-42,CGRectGetMidY(self.bounds));
  self.titleLabel.frame=CGRectMake(0,0,MAX(0,CGRectGetWidth(self.bounds)-92),CGRectGetHeight(self.bounds));
}
@end
static void StickTrace(const char* name,double x=0,double y=0){
  if(!std::getenv("REFROZEN_HUD_DIAGNOSTIC"))return;
  static FILE* f=[](){char p[4096];std::snprintf(p,sizeof(p),"%s/Library/Application Support/refrozen-stick.log",std::getenv("HOME"));return std::fopen(p,"w");}();
  static unsigned n=0;if(f&&n++<500){std::fprintf(f,"%s %.5f %.5f\n",name,x,y);std::fflush(f);}
}
// UIButton's private gesture handling does not call UIControl tracking hooks
// on current iOS. A dedicated recognizer owns the direct finger, including
// stationary deflection; the centre remains available for layout long-press.
@interface RFJoystickButton:RFActionButton
@property(nonatomic) CGPoint displacement;
@property(nonatomic) BOOL inputEnabled;
@property(nonatomic,strong) UIColor* accent;
@property(nonatomic,strong) UIColor* surface;
@property(nonatomic) NSInteger artworkRace;
- (void)resetStick;
@end
@implementation RFJoystickButton
- (void)resetStick {self.displacement=CGPointZero;[self setNeedsDisplay];}
- (void)updateTouch:(UITouch*)touch {
  CGPoint p=[touch locationInView:self];CGFloat radius=MAX(1.,self.bounds.size.width*.34);
  CGPoint d=CGPointMake((p.x-CGRectGetMidX(self.bounds))/radius,(p.y-CGRectGetMidY(self.bounds))/radius);
  CGFloat length=hypot(d.x,d.y);if(length>1){d.x/=length;d.y/=length;}
  StickTrace("update",d.x,d.y);self.displacement=d;[self setNeedsDisplay];[self sendActionsForControlEvents:UIControlEventValueChanged];
}
- (void)drawRect:(CGRect)rect {
  UIImage* base=RFTouchChromeArtwork(self.artworkRace,0);
  UIImage* thumb=RFTouchChromeArtwork(self.artworkRace,1);
  CGFloat r=self.bounds.size.width*.22;
  CGPoint center=CGPointMake(CGRectGetMidX(self.bounds)+self.displacement.x*self.bounds.size.width*.289,CGRectGetMidY(self.bounds)+self.displacement.y*self.bounds.size.width*.289);
  CGRect knob=CGRectMake(center.x-r,center.y-r,r*2,r*2);
  if(base&&thumb){
    [RFCircularArtwork(base,self.bounds.size,self.accent?:UIColor.lightGrayColor,self.surface?:UIColor.darkGrayColor,NO) drawInRect:self.bounds];
    CGContextRef c=UIGraphicsGetCurrentContext();CGContextSaveGState(c);[[UIBezierPath bezierPathWithOvalInRect:knob] addClip];[thumb drawInRect:knob];CGContextRestoreGState(c);
  }
  else { // Optional art damage must not make the camera control disappear.
    CGContextRef c=UIGraphicsGetCurrentContext();
    CGContextSetFillColorWithColor(c,(self.surface?:UIColor.darkGrayColor).CGColor);CGContextFillEllipseInRect(c,CGRectInset(self.bounds,3,3));
    CGContextSetFillColorWithColor(c,(self.accent?:UIColor.lightGrayColor).CGColor);CGContextFillEllipseInRect(c,knob);
  }

}
@end
@interface RFJoystickGesture:UIGestureRecognizer
@property(nonatomic,weak) RFJoystickButton* stick;
@end
@implementation RFJoystickGesture {
  UITouch* _finger;
}
- (instancetype)initWithStick:(RFJoystickButton*)stick {
  if((self=[super initWithTarget:nil action:nil])){
    self.stick=stick;self.allowedTouchTypes=@[@(UITouchTypeDirect)];
    self.cancelsTouchesInView=YES;
  }return self;
}
- (void)touchesBegan:(NSSet<UITouch*>*)touches withEvent:(UIEvent*)event {
  if(_finger)return;
  UITouch* finger=touches.anyObject;
  if(!self.stick.inputEnabled||finger.type!=UITouchTypeDirect){self.state=UIGestureRecognizerStateFailed;return;}
  _finger=finger;StickTrace("direct-begin");[self.stick updateTouch:finger];
  if(hypot(self.stick.displacement.x,self.stick.displacement.y)>=.22)self.state=UIGestureRecognizerStateBegan;
}
- (void)touchesMoved:(NSSet<UITouch*>*)touches withEvent:(UIEvent*)event {
  if(!_finger||![touches containsObject:_finger])return;
  [self.stick updateTouch:_finger];
  if(self.state==UIGestureRecognizerStatePossible){
    if(hypot(self.stick.displacement.x,self.stick.displacement.y)>=.22)self.state=UIGestureRecognizerStateBegan;
  }else self.state=UIGestureRecognizerStateChanged;
}
- (void)releaseStick {
  if(!_finger)return;_finger=nil;StickTrace("direct-release");
  [self.stick resetStick];[self.stick sendActionsForControlEvents:UIControlEventValueChanged];
}
- (void)touchesEnded:(NSSet<UITouch*>*)touches withEvent:(UIEvent*)event {
  if(!_finger||![touches containsObject:_finger])return;
  [self releaseStick];self.state=self.state==UIGestureRecognizerStatePossible?UIGestureRecognizerStateFailed:UIGestureRecognizerStateEnded;
}
- (void)touchesCancelled:(NSSet<UITouch*>*)touches withEvent:(UIEvent*)event {
  [self releaseStick];self.state=UIGestureRecognizerStateCancelled;
}
- (void)reset {[self releaseStick];[super reset];}
@end
@interface RFGameGesture:UIGestureRecognizer
@property(nonatomic,weak) RFControls* owner;
@end
@interface RFControls:UIView<UIGestureRecognizerDelegate,UIPointerInteractionDelegate>
@property(nonatomic,strong) UIPointerInteraction* gamePointerInteraction;
@property(nonatomic) SDL_WindowID sdlID;
@property(nonatomic,weak) UIView* gameView;
@property(nonatomic,strong) NSMutableDictionary* preferences;
@property(nonatomic,strong) NSMutableDictionary<NSString*,RFActionButton*>* buttons;
@property(nonatomic,strong) UIView* panel;
@property(nonatomic,strong) UIScrollView* panelScroll;
@property(nonatomic,strong) UIScrollView* settingsNavigation;
@property(nonatomic,strong) UILabel* settingsTitle;
@property(nonatomic,strong) UIButton* settingsClose;
@property(nonatomic,strong) NSMutableArray<NSDictionary*>* settingsSections;
@property(nonatomic,strong) NSMutableDictionary<NSNumber*,NSNumber*>* settingsOffsets;
@property(nonatomic) NSInteger settingsBuiltPage;
@property(nonatomic) BOOL settingsKeyEditor;
@property(nonatomic) BOOL graphicsAdvanced;
@property(nonatomic) NSInteger graphicsDraft;
@property(nonatomic) CGSize settingsLayoutSize;
@property(nonatomic) UIEdgeInsets settingsLayoutInsets;
@property(nonatomic,strong) RFGameGesture* gameGesture;
@property(nonatomic,strong) RFActionButton* minimapHandle;
@property(nonatomic,strong) UIButton* gear;
@property(nonatomic,strong) UIButton* collapse;
@property(nonatomic,strong) UIButton* done;
@property(nonatomic,strong) UIButton* editPicker;
@property(nonatomic,strong) UIView* palette;
@property(nonatomic,strong) UIScrollView* paletteScroll;
@property(nonatomic,strong) RFActionButton* editPreview;
@property(nonatomic) BOOL controlMode;
@property(nonatomic) BOOL healthMode;
@property(nonatomic,copy) NSString* editingActionID;
@property(nonatomic,strong) NSArray<UIButton*>* groupTabs;
@property(nonatomic,strong) UILabel* status;
@property(nonatomic,strong) UILabel* groupBadge;
@property(nonatomic) uint16_t selectedGroups;
- (void)updateControlGroups;
@property(nonatomic,strong) UILabel* performanceLabel;
- (void)updatePerformance;
@property(nonatomic) NSInteger settingsPage;
@property(nonatomic,strong) UILabel* cheatStatus;
@property(nonatomic,strong) UITextField* cheatAmount;
@property(nonatomic,strong) UITextField* cheatHour;
@property(nonatomic,strong) UITextField* cheatChapter;
@property(nonatomic,strong) UISegmentedControl* cheatRace;
@property(nonatomic,strong) NSMutableArray<UIButton*>* cheatButtons;
- (void)updateCheatStatus;
@property(nonatomic) BOOL gameplayVisible;
@property(nonatomic) BOOL hardwareKeyboard;
@property(nonatomic) BOOL hardwareMouse;
- (BOOL)shortcutsVisible;
@property(nonatomic) NSInteger detectedRace;
@property(nonatomic) NSInteger selectedCount;
@property(nonatomic,strong) RFCommandPopup* commandPopup;
@property(nonatomic,strong) RFHeroSkillDock* heroDock;
@property(nonatomic,strong) UILabel* inventoryDragHint;
- (void)updateInventoryDrag:(CGPoint)point origin:(CGPoint)origin;
- (void)endInventoryDrag;
@property(nonatomic,strong) UIView* inventoryActions;
@property(nonatomic,strong) UIView* inventoryTargetHint;
@property(nonatomic) NSInteger inventoryHintAction;
- (void)showInventoryActions:(const popup::InventoryHit&)hit;
- (void)dismissInventoryActions;
- (void)updateInventoryActions:(BOOL)enabled;
- (void)updateCommandPopup;
- (void)invalidateChangedLayout;
- (void)closeCommandPopup;
- (void)suspendHeroMovement;
- (void)updateHeroMovement;
@property(nonatomic) BOOL heroJoystickAvailable;
@property(nonatomic) BOOL editingLayout;
@property(nonatomic) BOOL collapsed;
@property(nonatomic) BOOL commandMode;
@property(nonatomic) BOOL forceBoxSelection;
@property(nonatomic) BOOL teleportTargeting;
- (BOOL)singlePanAt:(CGPoint)point;
- (std::optional<refrozen::ios::popup::Point>)displayPoint:(CGPoint)point;
- (std::optional<refrozen::ios::popup::Point>)sourcePoint:(CGPoint)point;
- (BOOL)minimapAt:(CGPoint)point;
- (CGPoint)portraitPoint:(popup::Point)point;
- (std::optional<unsigned>)portraitAt:(CGPoint)point;
- (void)movePortrait:(unsigned)slot point:(CGPoint)point frame:(popup::Rect)frame save:(BOOL)save;
- (void)syncPortraits;
- (std::optional<refrozen::ios::popup::InventoryHit>)inventoryAt:(CGPoint)point;
- (std::optional<refrozen::ios::popup::State>)commandAt:(CGPoint)point;
@property(nonatomic) BOOL assigningGroup;
@property(nonatomic) BOOL queueMode;
- (void)outputs:(const std::vector<Output>&)outputs;
- (void)releaseInputs;
- (void)cancelSelection:(BOOL)selectionOnly;
- (void)chordEdges:(const std::vector<KeyEdge>&)edges;
- (void)buildSettings;
- (void)save;
@end
@implementation RFGameGesture {
  portraits::Drag _portraitDrag;
  bool _portraitOwned;
  unsigned _portraitSlot;
  portraits::Snapshot _portraitStart;
  std::optional<popup::Point> _portraitPrevious;
  CGPoint _portraitOrigin;
  Gesture _gesture;
  std::map<UITouch*,int64_t> _ids;
  int64_t _nextID;
  uint64_t _holdEpoch;
  bool _commandOwned;
  CGPoint _commandOrigin;
  std::optional<refrozen::ios::popup::State> _commandState;
  CommandGesture _commandGesture;
  bool _inventoryOwned;
  CGPoint _inventoryOrigin;
  std::optional<refrozen::ios::popup::InventoryHit> _inventoryHit;
  refrozen::ios::popup::InventoryGesture _inventoryGesture;
}
- (instancetype)initWithOwner:(RFControls*)owner {
  if((self=[super initWithTarget:nil action:nil])){
    self.owner=owner;self.cancelsTouchesInView=YES;self.delaysTouchesBegan=YES;self.delaysTouchesEnded=YES;
    // Keep fingers working with a keyboard attached. Physical pointer events
    // belong to SDL and must never become selection/camera gestures here.
    self.allowedTouchTypes=@[@(UITouchTypeDirect)];
  }return self;
}
- (void)touchesBegan:(NSSet<UITouch*>*)touches withEvent:(UIEvent*)event {
  if(self.state==UIGestureRecognizerStatePossible)self.state=UIGestureRecognizerStateBegan;
  if(_ids.empty()){[self.owner suspendHeroMovement];[self.owner dismissInventoryActions];}
  if(_ids.empty()&&touches.count==1){
    UITouch* first=touches.anyObject;CGPoint p=[first locationInView:self.owner];
    auto portrait=[self.owner portraitAt:p];
    if(portrait){
      _portraitOwned=true;_portraitSlot=*portrait;_portraitOrigin=p;
      _portraitStart=portraits::current();_portraitPrevious=portraits::savedTargets()[*portrait];
      auto center=[self.owner portraitPoint:portraits::center(_portraitStart.frames[*portrait].rect)];
      _portraitDrag.begin({p.x,p.y},{center.x,center.y});
    }
  }
  if(_portraitOwned){
    for(UITouch* t in touches)_ids[t]=++_nextID;
    const uint64_t epoch=++_holdEpoch;
    if(_ids.size()!=1){[self cancelPortrait];return;}
    __weak RFGameGesture* weakSelf=self;
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW,550*NSEC_PER_MSEC),dispatch_get_main_queue(),^{
      RFGameGesture* owner=weakSelf;if(!owner||owner->_holdEpoch!=epoch)return;
      if([owner validPortrait]&&owner->_portraitDrag.hold()){
        UIImpactFeedbackGenerator* feedback=[[UIImpactFeedbackGenerator alloc]initWithStyle:UIImpactFeedbackStyleLight];[feedback impactOccurred];
      }
    });return;
  }
  if(_ids.empty()&&touches.count==1){
    UITouch* first=touches.anyObject;CGPoint p=[first locationInView:self.owner];
    // Use the sampled original minimap frame and presentation mapping, never
    // a guessed lower-left region. Leave the game's actual click untouched.
    if([self.owner minimapAt:p])BeginCameraExploration();
    _inventoryHit=[self.owner inventoryAt:p];_inventoryOwned=bool(_inventoryHit);
    if(_inventoryOwned){_inventoryOrigin=p;_inventoryGesture.begin({p.x,p.y},uint64_t(first.timestamp*1000));}
  }
  if(_inventoryOwned){
    for(UITouch* t in touches)_ids[t]=++_nextID;
    const uint64_t epoch=++_holdEpoch;
    if(_ids.size()!=1){_inventoryGesture.cancel();return;}
    __weak RFGameGesture* weakSelf=self;
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW,550*NSEC_PER_MSEC),dispatch_get_main_queue(),^{
      RFGameGesture* owner=weakSelf;if(!owner||owner->_holdEpoch!=epoch)return;
      if(!owner->_inventoryGesture.inspect())return;
      auto fresh=[owner.owner inventoryAt:owner->_inventoryOrigin];
      if(!owner->_inventoryHit||!fresh||fresh->slot!=owner->_inventoryHit->slot||fresh->state!=owner->_inventoryHit->state||
         fresh->width!=owner->_inventoryHit->width||fresh->height!=owner->_inventoryHit->height)return;
      if(refrozen::ios::popup::queueInventory(*fresh,owner.owner.sdlID,std::nullopt,0))
        [owner.owner showInventoryActions:*fresh];
    });
    return;
  }
  if(_ids.empty()&&touches.count==1){
    _commandOrigin=[touches.anyObject locationInView:self.owner];
    _commandState=[self.owner commandAt:_commandOrigin];_commandOwned=bool(_commandState);
    if(_commandOwned)_commandGesture.begin({_commandOrigin.x,_commandOrigin.y},skillgestures::holdForAutocast(self.owner.preferences));
  }
  if(_commandOwned){
    for(UITouch* t in touches)_ids[t]=++_nextID;
    const uint64_t epoch=++_holdEpoch;
    if(_ids.size()!=1){_commandGesture.cancel();return;}
    __weak RFGameGesture* weakSelf=self;
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW,550*NSEC_PER_MSEC),dispatch_get_main_queue(),^{
      RFGameGesture* owner=weakSelf;if(!owner||owner->_holdEpoch!=epoch)return;
      [owner commandIntent:owner->_commandGesture.inspect()];
    });return;
  }
  _gesture.button=self.owner.commandMode?SDL_BUTTON_RIGHT:SDL_BUTTON_LEFT;
  if(_ids.empty())_gesture.singleFingerPan=[self.owner singlePanAt:[[touches anyObject] locationInView:self.owner]];
  for(UITouch* t in touches){CGPoint p=[t locationInView:self.owner];int64_t id=++_nextID;_ids[t]=id;[self.owner outputs:_gesture.begin(id,{p.x,p.y})];}
}
- (BOOL)validPortrait {
  // A stale frame or a new game must never turn a delayed tap into a world order.
  auto current=portraits::current();
  return _portraitOwned&&[self.owner displayPoint:_portraitOrigin].has_value()&&
    current.ui==_portraitStart.ui&&current.ui&&current.frames[_portraitSlot].object&&
    current.frames[_portraitSlot].object==_portraitStart.frames[_portraitSlot].object;
}
- (void)cancelPortrait {
  if(_portraitOwned)portraits::setTarget(_portraitSlot,_portraitPrevious);
  _portraitDrag.cancel();
}
- (void)commandIntent:(CommandGesture::Intent)intent {
  if(intent==CommandGesture::None)return;
  auto current=[self.owner commandAt:_commandOrigin];
  if(!current||!_commandState||*current!=*_commandState)return;
  const RFPoint p{_commandOrigin.x,_commandOrigin.y};
  [self.owner outputs:{{Kind::Move,p}}];
  if(intent==CommandGesture::Inspect)return;
  const int button=intent==CommandGesture::Right?SDL_BUTTON_RIGHT:SDL_BUTTON_LEFT;
  [self.owner outputs:{{Kind::Button,p,button,true},{Kind::Button,p,button,false}}];
}
- (void)touchesMoved:(NSSet<UITouch*>*)touches withEvent:(UIEvent*)event {
  self.state=UIGestureRecognizerStateChanged;
  if(_portraitOwned){
    if(![self validPortrait]){[self cancelPortrait];return;}
    for(UITouch* t in touches)if(_ids.count(t)){
      CGPoint p=[t locationInView:self.owner];
      if(_portraitDrag.move({p.x,p.y})){
        const auto center=_portraitDrag.position();
        [self.owner movePortrait:_portraitSlot point:CGPointMake(center.x,center.y) frame:_portraitStart.frames[_portraitSlot].rect save:NO];
      }
    }return;
  }
  if(_inventoryOwned){for(UITouch* t in touches)if(_ids.count(t)){CGPoint p=[t locationInView:self.owner];if(std::hypot(p.x-_inventoryOrigin.x,p.y-_inventoryOrigin.y)>8)[self.owner dismissInventoryActions];_inventoryGesture.move({p.x,p.y},uint64_t(t.timestamp*1000));[self.owner updateInventoryDrag:p origin:_inventoryOrigin];}return;}
  if(_commandOwned){for(UITouch* t in touches)if(_ids.count(t)){CGPoint p=[t locationInView:self.owner];[self commandIntent:_commandGesture.move({p.x,p.y})];}return;}
  std::map<int64_t,RFPoint> changed;
  for(UITouch* t in touches){auto it=_ids.find(t);if(it==_ids.end())continue;CGPoint p=[t locationInView:self.owner];changed[it->second]={p.x,p.y};}
  [self.owner outputs:_gesture.moveMany(changed)];
}
- (void)touchesEnded:(NSSet<UITouch*>*)touches withEvent:(UIEvent*)event {
  ++_holdEpoch;
  if(_portraitOwned){
    for(UITouch* t in touches)if(_ids.erase(t)){
      if(![self validPortrait]){[self cancelPortrait];continue;}
      CGPoint p=[t locationInView:self.owner];_portraitDrag.move({p.x,p.y});
      if(_portraitDrag.moving()){
        const auto center=_portraitDrag.position();
        [self.owner movePortrait:_portraitSlot point:CGPointMake(center.x,center.y) frame:_portraitStart.frames[_portraitSlot].rect save:YES];
      }else if(_portraitDrag.tap()){
        const RFPoint point{_portraitOrigin.x,_portraitOrigin.y};
        [self.owner outputs:{{Kind::Move,point},{Kind::Button,point,SDL_BUTTON_LEFT,true},{Kind::Button,point,SDL_BUTTON_LEFT,false}}];
      }
      _portraitDrag.cancel();
    }
    if(_ids.empty()){_portraitOwned=false;self.state=UIGestureRecognizerStateEnded;}return;
  }
  if(_inventoryOwned){
    [self.owner endInventoryDrag];
    for(UITouch* t in touches){if(!_ids.erase(t))continue;
      CGPoint p=[t locationInView:self.owner];auto intent=_inventoryGesture.end({p.x,p.y},uint64_t(t.timestamp*1000));
      auto fresh=[self.owner inventoryAt:_inventoryOrigin];
      if(_inventoryHit&&fresh&&fresh->slot==_inventoryHit->slot&&fresh->state==_inventoryHit->state&&
         fresh->width==_inventoryHit->width&&fresh->height==_inventoryHit->height){
        auto target=[self.owner sourcePoint:p];
        if(intent==refrozen::ios::popup::InventoryGesture::Use||
           (intent==refrozen::ios::popup::InventoryGesture::Drop&&target)){
          if(refrozen::ios::popup::queueInventory(*fresh,self.owner.sdlID,
               intent==refrozen::ios::popup::InventoryGesture::Drop?target:std::nullopt,
               intent==refrozen::ios::popup::InventoryGesture::Use?1:3)){self.owner.commandMode=NO;self.owner.forceBoxSelection=NO;}
        }
      }
    }
    if(_ids.empty()){_inventoryOwned=false;_inventoryHit.reset();self.state=UIGestureRecognizerStateEnded;}return;
  }
  if(_commandOwned){
    for(UITouch* t in touches)if(_ids.erase(t)){CGPoint p=[t locationInView:self.owner];[self commandIntent:_commandGesture.end({p.x,p.y})];}
    if(_ids.empty()){_commandOwned=false;_commandState.reset();self.state=UIGestureRecognizerStateEnded;}return;
  }
  std::map<int64_t,RFPoint> ended;
  for(UITouch* t in touches){auto it=_ids.find(t);if(it==_ids.end())continue;CGPoint p=[t locationInView:self.owner];ended[it->second]={p.x,p.y};_ids.erase(it);}
  [self.owner outputs:_gesture.endMany(ended)];
  if(_ids.empty())self.state=UIGestureRecognizerStateEnded;
}
- (void)touchesCancelled:(NSSet<UITouch*>*)touches withEvent:(UIEvent*)event {
  ++_holdEpoch;[self.owner endInventoryDrag];[self cancelPortrait];_portraitOwned=false;_commandGesture.cancel();_commandOwned=false;_commandState.reset();_inventoryGesture.cancel();_inventoryOwned=false;_inventoryHit.reset();[self.owner outputs:_gesture.cancel()];_ids.clear();self.state=UIGestureRecognizerStateCancelled;
}
- (void)reset { ++_holdEpoch;[self.owner endInventoryDrag];[self cancelPortrait];_portraitOwned=false;_commandGesture.cancel();_commandOwned=false;_commandState.reset();_inventoryGesture.cancel();_inventoryOwned=false;_inventoryHit.reset();[self.owner outputs:_gesture.cancel()];_ids.clear();[super reset]; }
@end
@implementation RFControls {
  std::vector<refrozen::ios::Rect> _reservedControls;
  std::vector<refrozen::ios::Rect> _protectedPortraits;
  std::vector<refrozen::ios::Rect> _reservedCache;
  std::array<double,35> _reservedGeometry;
  portraits::Snapshot _reservedSnapshot;
  uintptr_t _reservedGameView;
  bool _reservedCached;
  bool _popupDisplaySuspended;
  recomp::gfx::Presentation _layoutPresentation;
  CGRect _layoutGameBounds;
  CGRect _layoutGameFrame;
  BOOL _layoutShortcutsVisible;
  bool _layoutFollowEnabled;
  NSArray<NSValue*>* _skillPositions;
  popup::HeroMovement _heroMovement;
  bool _stickRouting,_stickHero;
  popup::Selection _stickSelection;
  PerformanceStats _performanceStats;
  double _performanceTime;
  double _lastMapAspect;
  KeyHolds _keys;
  GroupChord _groupChord;
  NSString* _assignmentButton;
  refrozen::ios::popup::PopupIdle _popupIdle;
  std::map<NSString*,SDL_Scancode> _buttonKeys;
  std::map<NSString*,std::vector<SDL_Scancode>> _buttonModifiers;
  std::set<Uint8> _heldMouse;
  RFPoint _pointer, _lastWindowPoint;
  std::optional<popup::InventoryHit> _inspectedItem;
}
- (instancetype)initWithWindow:(SDL_Window*)window frame:(CGRect)frame {
  if((self=[super initWithFrame:frame])){
    self.detectedRace=-1;self.selectedCount=-1;self.sdlID=SDL_GetWindowID(window);self.backgroundColor=UIColor.clearColor;
    self.autoresizingMask=UIViewAutoresizingFlexibleWidth|UIViewAutoresizingFlexibleHeight;
    self.multipleTouchEnabled=YES;
    NSDictionary* stored=[NSUserDefaults.standardUserDefaults dictionaryForKey:kPreferences];
    self.preferences=stored?[stored mutableCopy]:[NSMutableDictionary dictionary];
    for(NSString* key in @[@"positions",@"bindings",@"groups",@"hiddenIcons"]){id value=self.preferences[key];self.preferences[key]=[value isKindOfClass:NSDictionary.class]?[value mutableCopy]:[NSMutableDictionary dictionary];}
    if(!self.preferences[@"raceMode"])self.preferences[@"raceMode"]=@"auto";
    [self validatePreferences];[self syncPortraits];
    self.collapsed=[self.preferences[@"hideControls"] boolValue];
    recomp::hle::SetMouseInvertY([self.preferences[@"invertMouseY"] boolValue]);recomp::hle::SetMouseSpeed(cameragestures::speed(self.preferences,@"mousePointerSpeed"));
    self.buttons=[NSMutableDictionary dictionary];
    for(const auto& action:actions){
      RFActionButton* b=[@(action.ident) isEqual:@"joystick"]?[RFJoystickButton buttonWithType:UIButtonTypeCustom]:[RFActionButton buttonWithType:UIButtonTypeCustom];b.actionID=@(action.ident);b.accessibilityIdentifier=[@"rf.touch." stringByAppendingString:b.actionID];
      [self style:b];
      if([b isKindOfClass:RFJoystickButton.class]){
        [b addTarget:self action:@selector(joystickChanged:) forControlEvents:UIControlEventValueChanged];
        RFJoystickGesture* direct=[[RFJoystickGesture alloc]initWithStick:(RFJoystickButton*)b];direct.delegate=self;[b addGestureRecognizer:direct];
      }else [b addTarget:self action:@selector(actionTap:) forControlEvents:UIControlEventTouchUpInside];
      UILongPressGestureRecognizer* hold=[[UILongPressGestureRecognizer alloc]initWithTarget:self action:@selector(longPressEdit:)];hold.minimumPressDuration=.55;hold.allowableMovement=12;hold.delegate=self;[b addGestureRecognizer:hold];
      UIPanGestureRecognizer* drag=[[UIPanGestureRecognizer alloc]initWithTarget:self action:@selector(editDrag:)];drag.delegate=self;[b addGestureRecognizer:drag];
      UITapGestureRecognizer* visibility=[[UITapGestureRecognizer alloc]initWithTarget:self action:@selector(editVisibility:)];visibility.delegate=self;[visibility requireGestureRecognizerToFail:drag];[visibility requireGestureRecognizerToFail:hold];[b addGestureRecognizer:visibility];
      [self addSubview:b];self.buttons[b.actionID]=b;
    }
    self.minimapHandle=[RFActionButton buttonWithType:UIButtonTypeCustom];self.minimapHandle.actionID=@"utility.minimap";
    self.minimapHandle.accessibilityIdentifier=@"rf.touch.minimap.drag";[self style:self.minimapHandle];[self addSubview:self.minimapHandle];
    UIPanGestureRecognizer* mapDrag=[[UIPanGestureRecognizer alloc]initWithTarget:self action:@selector(dragMinimap:)];[self.minimapHandle addGestureRecognizer:mapDrag];
    self.gear=[self utility:@"设置" ident:@"utility.settings" action:@selector(toggleSettings)];self.gear.accessibilityIdentifier=@"rf.touch.settings";
    self.collapse=[self utility:@"收起" ident:@"utility.collapse" action:@selector(toggleCollapse)];self.collapse.accessibilityIdentifier=@"rf.touch.collapse";
    self.done=[self utility:@"完成布局" ident:@"utility.done" action:@selector(finishEdit)];self.done.hidden=YES;self.done.accessibilityIdentifier=@"rf.touch.edit.done";
    self.editPicker=[self utility:@"选择编辑按键" ident:@"utility.picker" action:@selector(chooseEditButton)];self.editPicker.hidden=YES;self.editPicker.accessibilityIdentifier=@"rf.touch.edit.picker";
    NSMutableArray* tabs=[NSMutableArray array];NSArray* tabTitles=@[@"编队",@"技能",@"物品"];
    for(int i=0;i<3;i++){UIButton* tab=[self utility:tabTitles[i] ident:[NSString stringWithFormat:@"utility.group.%d",i+2] action:@selector(quickGroup:)];tab.tag=i+2;tab.accessibilityIdentifier=[NSString stringWithFormat:@"rf.touch.group.%d",i+2];[tabs addObject:tab];}self.groupTabs=tabs;
    self.status=[[UILabel alloc]init];self.status.textColor=Gold();self.status.font=[UIFont boldSystemFontOfSize:13];self.status.textAlignment=NSTextAlignmentCenter;self.status.backgroundColor=[Stone() colorWithAlphaComponent:.9];self.status.layer.cornerRadius=5;self.status.clipsToBounds=YES;[self addSubview:self.status];self.status.userInteractionEnabled=NO;
    self.groupBadge=[[UILabel alloc]init];self.groupBadge.font=[UIFont boldSystemFontOfSize:14];self.groupBadge.textAlignment=NSTextAlignmentCenter;
    self.groupBadge.accessibilityIdentifier=@"rf.touch.selectedGroups";self.groupBadge.userInteractionEnabled=NO;self.groupBadge.layer.cornerRadius=6;self.groupBadge.clipsToBounds=YES;self.groupBadge.hidden=YES;[self addSubview:self.groupBadge];
    self.performanceLabel=[[UILabel alloc]init];self.performanceLabel.accessibilityIdentifier=@"rf.performance";self.performanceLabel.font=[UIFont monospacedDigitSystemFontOfSize:13 weight:UIFontWeightSemibold];self.performanceLabel.textColor=UIColor.whiteColor;self.performanceLabel.backgroundColor=UIColor.clearColor;self.performanceLabel.textAlignment=NSTextAlignmentLeft;self.performanceLabel.shadowColor=[UIColor colorWithWhite:0 alpha:.8];self.performanceLabel.shadowOffset=CGSizeMake(0,1);self.performanceLabel.userInteractionEnabled=NO;
    [NSNotificationCenter.defaultCenter addObserver:self selector:@selector(resign:) name:UIApplicationWillResignActiveNotification object:nil];
  }return self;
}
- (void)validatePreferences {
  skillgestures::normalize(self.preferences);
  cameragestures::normalize(self.preferences);
  // Treat persisted dictionaries as versioned input. Invalid legacy values
  // must not reach UIKit layout, theme indexing or Objective-C scalar sends.
  for(NSString* key in @[@"positions",@"bindings",@"groups",@"hiddenIcons"]){
    id value=self.preferences[key];
    self.preferences[key]=[value isKindOfClass:NSDictionary.class]?[value mutableCopy]:[NSMutableDictionary dictionary];
  }
  for(NSString* key in @[@"scale",@"opacity"]){
    id value=self.preferences[key];
    double d=[value isKindOfClass:NSNumber.class]?[value doubleValue]:1;
    self.preferences[key]=@(std::isfinite(d)?std::clamp(d,[key isEqual:@"scale"]?.75:.35,[key isEqual:@"scale"]?1.5:1.):1);
  }
  // Migrate the shared scale once, then persist an independent stick size.
  id joystickScale=self.preferences[@"joystickScale"]?:self.preferences[@"scale"];
  double stickScale=[joystickScale isKindOfClass:NSNumber.class]?[joystickScale doubleValue]:1;
  self.preferences[@"joystickScale"]=@(std::isfinite(stickScale)?std::clamp(stickScale,.5,2.):1);
  id left=self.preferences[@"left"];
  self.preferences[@"left"]=@([left isKindOfClass:NSNumber.class]&&[left boolValue]);
  for(NSString* key in @[@"showPerformance",@"hideControls",@"invertMouseY",@"showWithHardware",@"hideHUD",@"sidebarHUD",@"cameraFollow"]){id value=self.preferences[key];self.preferences[key]=@([value isKindOfClass:NSNumber.class]&&[value boolValue]);}
  id heroMovement=self.preferences[@"heroMovement"];
  self.preferences[@"heroMovement"]=@([heroMovement isKindOfClass:NSNumber.class]&&[heroMovement boolValue]);
  id popupEnabled=self.preferences[@"popupEnabled"];
  self.preferences[@"popupEnabled"]=@(![popupEnabled isKindOfClass:NSNumber.class]||[popupEnabled boolValue]);
  id autoHide=self.preferences[@"popupAutoHide"];
  self.preferences[@"popupAutoHide"]=@(![autoHide isKindOfClass:NSNumber.class]||[autoHide boolValue]);
  hud::sidebarRequested.store([self.preferences[@"sidebarHUD"] boolValue]);hud::requested.store([self.preferences[@"hideHUD"] boolValue]||hud::sidebarRequested.load());
  SetCameraFollowEnabled([self.preferences[@"cameraFollow"] boolValue]);
  id mode=self.preferences[@"cameraFollowMode"];
  self.preferences[@"cameraFollowMode"]=@([mode isKindOfClass:NSNumber.class]&&[mode doubleValue]==1?1:0);
  id buffer=self.preferences[@"cameraFollowBuffer"];
  double ms=[buffer isKindOfClass:NSNumber.class]?[buffer doubleValue]:120;
  self.preferences[@"cameraFollowBuffer"]=@(std::isfinite(ms)?std::clamp(ms,60.,300.):120);
  cameraFollowMode.store([self.preferences[@"cameraFollowMode"] intValue]?FollowMode::Buffered:FollowMode::Absolute);
  cameraFollowHalfLifeMs.store([self.preferences[@"cameraFollowBuffer"] intValue]);
  id language=self.preferences[@"language"];
  if(![language isEqual:@"en"]&&![language isEqual:@"zh"])[self.preferences removeObjectForKey:@"language"];
  id race=self.preferences[@"race"];
  BOOL validRace=[race isKindOfClass:NSNumber.class]&&std::isfinite([race doubleValue])&&
    [race doubleValue]>=0&&[race doubleValue]<=3&&std::floor([race doubleValue])==[race doubleValue];
  if(!validRace)[self.preferences removeObjectForKey:@"race"];
  self.preferences[@"raceMode"]=validRace&&[self.preferences[@"raceMode"] isEqual:@"manual"]?@"manual":@"auto";
  NSMutableDictionary* positions=self.preferences[@"positions"];
  for(id key in [positions.allKeys copy]){
    id value=positions[key];
    if(![key isKindOfClass:NSString.class]||!LayoutID(key)||![value isKindOfClass:NSArray.class]||[value count]!=2||
       ![value[0] isKindOfClass:NSNumber.class]||![value[1] isKindOfClass:NSNumber.class]){
      [positions removeObjectForKey:key];continue;
    }
    positions[key]=@[@(unit([value[0] doubleValue])),@(unit([value[1] doubleValue]))];
  }
  NSMutableDictionary* groups=self.preferences[@"groups"];
  NSSet* groupIDs=[NSSet setWithArray:@[@"0",@"1",@"2",@"3",@"4",@"5"]];
  for(id key in [groups.allKeys copy]){
    id value=groups[key];
    if(![groupIDs containsObject:key]||![value isKindOfClass:NSNumber.class])[groups removeObjectForKey:key];
    else groups[key]=@([value boolValue]);
  }
  NSMutableDictionary* hidden=self.preferences[@"hiddenIcons"];
  for(id key in [hidden.allKeys copy]){
    id value=hidden[key];
    if(![key isKindOfClass:NSString.class]||!HideableID(key)||![value isKindOfClass:NSNumber.class])[hidden removeObjectForKey:key];
    else hidden[key]=@([value boolValue]);
  }
  // Only eight registered custom actions may persist a three-bit chord.
  id modifierValue=self.preferences[@"keyModifiers"];
  NSMutableDictionary* modifiers=[modifierValue isKindOfClass:NSDictionary.class]?[modifierValue mutableCopy]:[NSMutableDictionary dictionary];
  for(id key in [modifiers.allKeys copy]){
    id value=modifiers[key];
    if(![key isKindOfClass:NSString.class]||!CustomKeyID(key)||![value isKindOfClass:NSNumber.class]||
       !std::isfinite([value doubleValue])||[value doubleValue]<0||[value doubleValue]>7||std::floor([value doubleValue])!=[value doubleValue])
      [modifiers removeObjectForKey:key];
  }
  self.preferences[@"keyModifiers"]=modifiers;
  id iconValue=self.preferences[@"customIcons"];
  NSMutableDictionary* icons=[iconValue isKindOfClass:NSDictionary.class]?[iconValue mutableCopy]:[NSMutableDictionary dictionary];
  for(id key in [icons.allKeys copy])if(![key isKindOfClass:NSString.class]||!CustomKeyID(key)||![icons[key] isKindOfClass:NSString.class]||![CustomIconChoices() containsObject:icons[key]])[icons removeObjectForKey:key];
  self.preferences[@"customIcons"]=icons;
  for(NSString* key in @[@"group6",@"group7",@"group8",@"group9",@"group0",@"custom1",@"custom2",@"custom3",@"custom4",@"custom5",@"custom6",@"custom7",@"custom8"])
    if(!hidden[key])hidden[key]=@YES;
  NSMutableDictionary* bindings=self.preferences[@"bindings"];
  for(id key in [bindings.allKeys copy]){
    id value=bindings[key];
    if(![key isKindOfClass:NSString.class]||!ActionFor(key)||![value isKindOfClass:NSString.class]||Scan(value)==SDL_SCANCODE_UNKNOWN)
      [bindings removeObjectForKey:key];
  }
}
- (NSString*)text:(NSString*)source {
  NSString* language=self.preferences[@"language"];BOOL english=[language isEqual:@"en"]||(!language&&![NSLocale.preferredLanguages.firstObject hasPrefix:@"zh"]);if(!english)return source;
  if([source hasPrefix:@"技能"]&&source.length>2&&[source characterAtIndex:2]>='0'&&[source characterAtIndex:2]<='9')return [@"Skill " stringByAppendingString:[source substringFromIndex:2]];
  static NSDictionary* translations;static NSArray* ordered;
  if(!translations){translations=@{@"显示头顶菜单":@"Show overhead menu",@"显示 HUD 时也显示头顶菜单":@"Show overhead menu with HUD",@"编队切换按钮":@"Group switch button",@"技能切换按钮":@"Skills switch button",@"物品切换按钮":@"Items switch button",@"性能数据 · FPS / CPU / RAM":@"Performance · FPS / CPU / RAM",@"隐藏所有虚拟按键":@"Hide all virtual controls",@"鼠标反转 Y 轴":@"Invert mouse Y axis",@"CPU 为本应用占整机总处理能力的比例（0–100%）；RAM 为物理内存占用。齿轮可恢复隐藏的按键。反转仅影响外接鼠标的相对移动。":@"CPU: app share of total device capacity (0–100%). RAM: physical footprint. The gear restores hidden controls. Inversion affects relative physical mouse movement.",@"先轻点游戏中的文字输入框，再使用此入口。确认后追加文字；不会自动按回车。":@"Focus the game's text field first. Confirm to append text; Return is not sent.",@"先轻点游戏文字框。请输入1–128个当前游戏编码支持的字符；不支持表情和控制字符。":@"Focus the game field first. Enter 1–128 supported characters; no emoji or control characters.",@"存档名或文字":@"Save name or text",@"确定":@"OK",@"确认后更新游戏中的输入内容。":@"Confirm to update the game field.",@"确认后追加文字；不会自动按回车。":@"Confirm to append text; Return is not sent.",@"编辑文字":@"Edit text",@"输入到游戏":@"Type into game",@"输入文字（存档名等）":@"Type into game",@"退格一次":@"Backspace",@"输入":@"Insert",
@"上下滑动浏览 · 按住图标拖出添加":@"Swipe to browse · Hold an icon, then drag out to add",
@"备选按键":@"Control palette",@"备选按键 · 拖动标题移动":@"Control palette · Drag title to move",@"长按编辑 · 拖动调整 · 轻点移除 · 自动保存":@"Hold to edit · Drag to move · Tap to remove · Auto-saved",
@"移动":@"Move",@"建造":@"Build",@"空闲农民":@"Idle worker",@"英雄二":@"Hero 2",@"英雄三":@"Hero 3",@"子组":@"Subgroup",@"主基地":@"Town hall",@"聊天":@"Chat",@"学技能":@"Learn",@"血条":@"Health",@"任务":@"Quests",@"盟友":@"Allies",@"摇杆":@"Joystick",@"镜头":@"Camera",@"英雄移动":@"Hero move",@"英雄摇杆移动":@"Hero movement stick",
@"已添加":@"Added",@"可添加":@"Available",@"点选增减按键 · 拖动场上按键调整位置":@"Tap to add/remove · Drag active controls to reposition",
@"选择编辑按键":@"Choose control to edit",@"轻点隐藏或恢复，拖动调整位置":@"Tap to hide or restore; drag to reposition",
@"拖动调整 · 轻点隐藏/恢复 · 自动保存":@"Drag to move · Tap to hide/restore · Auto-saved",
@"亡灵 · 幽绿骨甲":@"Undead · Plague & Bone",
@"人类 · 皇家蓝金":@"Human · Royal Gold",
@"兽人 · 赤铁战纹":@"Orc · Iron & Crimson",
@"暗夜精灵 · 月银翡翠":@"Night Elf · Moon & Jade",
@"命令 · 点击目标下达右键指令":@"Command · Tap a target to issue an order",
@"基本控制":@"Core controls",
@"外观与布局":@"Appearance & Layout",
@"操作帮助":@"Controls Help",
@"完成 · 返回游戏":@"Done · Return to Game",
@"完成布局":@"Finish Layout",
@"展开":@"Expand",
@"左手布局 · 关":@"Left-handed · Off",
@"左手布局 · 开":@"Left-handed · On",
@"布局与可读性":@"Layout & Readability",
@"快捷键配置":@"Key Bindings",
@"恢复默认外观、布局与按键":@"Reset appearance, layout & keys",
@"应用推荐布局":@"Apply recommended layout",
@"战斗命令":@"Combat commands",
@"按键大小":@"Button size",
@"摇杆大小":@"Joystick size",
@"按键透明度":@"Button opacity",
@"操作与显示":@"Controls & Visibility",
@"收起":@"Collapse",
@"显示":@"Visible",
@"种族外观 · 自动或手动":@"Race Theme · Auto or Manual",
@"跟随玩家种族（自动）":@"Follow Player Race (Auto)",
@"编组：点 1–5 指派选中单位":@"Assign · Tap 1–5 to bind selected units",
@"编辑布局 · 拖动虚拟按键":@"Edit Layout · Drag Controls",
@"编辑：拖动按键，完成后生效":@"Editing · Drag controls, then tap Done",
@"编队数字":@"Control groups",
@"英雄技能":@"Hero abilities",
@"触控指挥台":@"Touch Command Center",
@"返回设置":@"Back to Settings",
@"选择新按键":@"Choose a Key",
@"隐藏":@"Hidden",
@"自定义":@"Custom",
@"选择":@"Select",
@"命令":@"Order",
@"攻击":@"Attack",
@"停止":@"Stop",
@"保持":@"Hold",
@"巡逻":@"Patrol",
@"英雄":@"Hero",
@"基地":@"Base",
@"传送":@"Teleport",
@"先选中一个己方英雄，传送仅限离线对局。":@"Select one of your heroes. Teleport is available in offline games.",
@"传送 · 浏览小地图后轻点大地图选点，再点传送或取消退出":@"Teleport · Browse the minimap, then tap terrain. Tap Teleport or Cancel to exit.",
@"回城":@"Recall",
@"选中携带回城卷轴的英雄，点击回城后再点友方主基地。":@"Select a hero carrying a Town Portal scroll, tap Recall, then tap a friendly town hall.",
@"取消":@"Cancel",
@"菜单":@"Menu",
@"编组":@"Assign",
@"跟随":@"Follow",@"输入框":@"Input",@"外接键鼠时显示触控按键":@"Show touch controls with keyboard or mouse",
@"镜头跟随选中单位":@"Follow selected units",
@"右侧 HUD 栏":@"Right sidebar HUD",@"隐藏下方HUD":@"Hide lower HUD",@"小地图 · 拖动移动":@"Minimap · drag to move",
@"头顶菜单闲置3秒后隐藏":@"Hide overhead commands after 3s idle",
@"绝对跟随":@"Absolute",
@"缓冲跟随":@"Buffered",
@"缓冲强度 · 轻柔 → 柔和":@"Buffer strength · Light → Soft",
@"绝对跟随即时居中；缓冲跟随平滑追随。编队以选中单位的中心为目标。拖动镜头或摇杆会退出跟随，缩放保持跟随。":@"Absolute keeps the selection centered; Buffered eases toward it. Groups follow their center. Dragging or using the camera stick unlocks; zoom keeps the lock.",
@"编队":@"Groups",
@"当前编队":@"Selected group",@"编队编号":@"Group",
@"技能":@"Skills",
@"物品栏":@"Inventory",
@"CPU：本应用占整机总处理能力；RAM：实际物理内存占用":@"CPU: app share of total device capacity; RAM: physical footprint",
@"物品":@"Items",
@"队列":@"Queue",
@"设置":@"Settings",
@"调试与秘籍":@"Debug & Cheats",
@"使用":@"Use",
@"轻点背包物品使用，需要时再点目标；长按查看，松手后点“丢弃／转交”再选目标，也可直接拖出，拖回取消。取消保留英雄选择。商店出售资格与价格遵循原游戏规则。":@"Tap an inventory item to use it, then a target if needed. Hold to inspect; release and choose Drop / Give, or drag out directly; return to cancel. Cancel keeps your hero selected. The original game decides shop eligibility and price.",
@"选择模式\n轻点选择单位；单指拖动框选。选中农民后轻点资源采集，选中部队后轻点敌人攻击。\n\n命令模式\n轻点地面移动，点目标攻击或采集。\n\n镜头与连续指令\n默认单指框选、双指拖动镜头；可在镜头与手势中切换单指移镜头。镜头反向跟随手指，双指捏合缩放。双指轻点取消选择；取消键也可取消选择，选中施工建筑时取消建造。队列键保持 Shift。\n编组键后点数字，将选中单位编队。":@"Selection\nTap to select; drag to box-select. With workers selected, tap resources to gather; with troops selected, tap enemies to attack.\n\nCommands\nTap ground to move; targets to attack or gather.\n\nCamera & Queues\nBy default, drag one finger to box-select and two fingers to pan. Change Camera drag in Camera & Gestures for one-finger panning. Camera moves against the drag. Pinch to zoom. Two-finger tap clears selection. Cancel also clears selection, or cancels construction on an unfinished building. Queue holds Shift.\nTap Assign, then a number to bind a group."};ordered=[translations.allKeys sortedArrayUsingComparator:^NSComparisonResult(NSString* a,NSString* b){return a.length>b.length?NSOrderedAscending:a.length<b.length?NSOrderedDescending:NSOrderedSame;}];}
  NSString* result=source;for(NSString* key in ordered)result=[result stringByReplacingOccurrencesOfString:key withString:translations[key]];return result;
}
- (void)chooseLanguage:(UIButton*)sender {self.preferences[@"language"]=sender.tag==1?@"zh":@"en";[self save];[self buildSettings];}
- (BOOL)automaticRace {return ![self.preferences[@"raceMode"] isEqual:@"manual"]; }
- (NSInteger)race {return effectiveRaceTheme([self automaticRace],int(self.detectedRace),int([self.preferences[@"race"] integerValue]));}
- (UIColor*)accent {
  const CGFloat colors[4][3]={{.88,.71,.36},{.88,.32,.18},{.60,.83,.35},{.48,.83,.79}};
  auto c=colors[[self race]];return [UIColor colorWithRed:c[0] green:c[1] blue:c[2] alpha:1];
}
- (UIColor*)surface {
  const CGFloat colors[4][3]={{.055,.10,.18},{.16,.065,.045},{.095,.055,.14},{.055,.10,.12}};
  auto c=colors[[self race]];return [UIColor colorWithRed:c[0] green:c[1] blue:c[2] alpha:1];
}
// Original paintings include an empty caption lane. Wide utility rows instead
// place an object crop beside their native title; neither mode burns in text.
- (void)emblem:(UIButton*)button symbol:(NSString*)symbol {
  RFActionButton* action=[button isKindOfClass:RFActionButton.class]?(RFActionButton*)button:nil;
  NSString* ident=action.actionID;
  if(CustomKeyID(ident))ident=self.preferences[@"customIcons"][ident]?:ident;
  if([ident isEqual:@"utility.collapse"]&&self.collapsed)ident=@"utility.expand";
  CGFloat w=button.bounds.size.width,h=button.bounds.size.height,d=MIN(w,h);
  BOOL wide=w>h*1.65;
  UIImage* painting=wide?RFTouchBadgeArtwork([self race],RFTouchBadgeIndex(ident),CGSizeMake(h-6,h-6),YES):RFRoundBadgeArtwork([self race],RFTouchBadgeIndex(ident),button.bounds.size,[self accent],[self surface]);
  action.paintedBadge=painting!=nil;action.wideBadge=wide;
  [button setBackgroundImage:(!wide&&painting)?painting:(RFTouchChromeArtwork([self race],2)?:RFTouchButtonArtwork(button.bounds.size,[self accent],[self surface])) forState:UIControlStateNormal];
  button.backgroundColor=UIColor.clearColor;button.layer.cornerRadius=wide?6:d/2;
  UIImageView* glyph=[button viewWithTag:9876];
  if(!glyph){glyph=[[UIImageView alloc]init];glyph.tag=9876;glyph.userInteractionEnabled=NO;glyph.contentMode=UIViewContentModeScaleAspectFit;[button addSubview:glyph];}
  if(painting){
    glyph.image=wide?painting:nil;glyph.frame=CGRectMake(3,3,h-6,h-6);
    glyph.layer.shadowOpacity=0;
  }else{
    // Visible fallback for a damaged/missing optional art resource, not a blank.
    glyph.image=[UIImage systemImageNamed:symbol withConfiguration:[UIImageSymbolConfiguration configurationWithPointSize:d*.38 weight:UIImageSymbolWeightSemibold]];
    CGFloat side=d*.43;glyph.frame=CGRectMake((w-side)/2,3+(h-18-6-side)/2,side,side);
    glyph.tintColor=[self accent];
  }
  UIView* strip=[button viewWithTag:9877];
  if(!strip){strip=[UIView new];strip.tag=9877;strip.userInteractionEnabled=NO;[button insertSubview:strip belowSubview:button.titleLabel];}
  strip.hidden=painting!=nil;strip.backgroundColor=[UIColor colorWithWhite:.015 alpha:.60];
  strip.frame=CGRectMake(4,h-19,MAX(0,w-8),15);strip.layer.cornerRadius=2;
  button.titleLabel.layer.shadowColor=UIColor.blackColor.CGColor;button.titleLabel.layer.shadowOpacity=1;button.titleLabel.layer.shadowRadius=1;button.titleLabel.layer.shadowOffset=CGSizeMake(0,1);
  button.titleLabel.font=[UIFont systemFontOfSize:wide?12:MAX(9.,MIN(12.,h*.18)) weight:UIFontWeightSemibold];
  button.titleLabel.numberOfLines=1;button.titleLabel.adjustsFontSizeToFitWidth=YES;button.titleLabel.minimumScaleFactor=.75;
  button.titleLabel.textAlignment=wide?NSTextAlignmentLeft:NSTextAlignmentCenter;
  button.contentVerticalAlignment=UIControlContentVerticalAlignmentBottom;
  button.contentEdgeInsets=UIEdgeInsetsMake(0,2,3,2);
  [button setTitleColor:[UIColor colorWithWhite:.94 alpha:1] forState:UIControlStateNormal];
  [button setNeedsLayout];
}
- (void)style:(UIButton*)b {
  b.backgroundColor=UIColor.clearColor;[b setBackgroundImage:RFTouchChromeArtwork([self race],2) forState:UIControlStateNormal];b.layer.cornerRadius=6;b.layer.borderWidth=0;b.layer.borderColor=[self accent].CGColor;
  b.titleLabel.font=[UIFont boldSystemFontOfSize:13];b.titleLabel.numberOfLines=1;b.titleLabel.adjustsFontSizeToFitWidth=YES;b.titleLabel.minimumScaleFactor=.65;b.titleLabel.textAlignment=NSTextAlignmentCenter;
  [b setTitleColor:[self accent] forState:UIControlStateNormal];[b setTitleColor:UIColor.whiteColor forState:UIControlStateHighlighted];
  b.layer.shadowColor=UIColor.blackColor.CGColor;b.layer.shadowOpacity=.15;b.layer.shadowRadius=2;b.layer.shadowOffset=CGSizeMake(0,2);
}
- (UIButton*)utility:(NSString*)title ident:(NSString*)ident action:(SEL)action {
  RFActionButton* b=[RFActionButton buttonWithType:UIButtonTypeCustom];b.actionID=ident;
  [self style:b];[b setTitle:[self text:title] forState:UIControlStateNormal];[b addTarget:self action:action forControlEvents:UIControlEventTouchUpInside];
  UILongPressGestureRecognizer* hold=[[UILongPressGestureRecognizer alloc]initWithTarget:self action:@selector(longPressEdit:)];hold.minimumPressDuration=.55;hold.delegate=self;[b addGestureRecognizer:hold];
  UIPanGestureRecognizer* drag=[[UIPanGestureRecognizer alloc]initWithTarget:self action:@selector(editDrag:)];drag.delegate=self;[b addGestureRecognizer:drag];
  if(TabActionFor(ident)){
    UITapGestureRecognizer* visibility=[[UITapGestureRecognizer alloc]initWithTarget:self action:@selector(editVisibility:)];visibility.delegate=self;
    [visibility requireGestureRecognizerToFail:drag];[visibility requireGestureRecognizerToFail:hold];[b addGestureRecognizer:visibility];
  }
  [self addSubview:b];return b;
}
// The fixed 1.26a upkeep strip occupies the upper 4% of the presented
// game image. Keep a 12-point touch/UI gap, including saved legacy positions.
- (CGFloat)utilityTop {
  CGRect safe=[self safeRect];CGFloat bottom=self.bounds.size.height*.04;
  auto p=recomp::gfx::LastPresentation();
  if(self.gameView&&p.out_w>0&&p.out_h>0&&p.rect.bottom>p.rect.top){
    CGPoint local=CGPointMake(0,(p.rect.top+(p.rect.bottom-p.rect.top)*.04)*self.gameView.bounds.size.height/p.out_h);
    bottom=[self.gameView convertPoint:local toView:self].y;
  }
  return std::min(CGRectGetMaxY(safe)-44,std::max(CGRectGetMinY(safe),bottom+12));
}
- (CGRect)dockedConsoleRect {
  if(!self.gameplayVisible)return CGRectZero;
  const auto layout=hud::current();
  if(layout.sidebar){
    const auto r=layout.sidebarBounds;
    CGPoint a=[self portraitPoint:{r.left,r.top}],b=[self portraitPoint:{r.right,r.bottom}];
    return CGRectMake(a.x,a.y,b.x-a.x,b.y-a.y);
  }
  if(layout.active)return CGRectZero;
  const auto p=recomp::gfx::LastPresentation();
  if(p.src_w<=0||p.src_h<=0)return CGRectZero;
  const double inset=(1.-std::min(1.,4.*p.src_h/(3.*p.src_w)))/2.;
  const auto a=[self portraitPoint:{inset,std::clamp(hud::consoleTop.load(),.5,.95)}];
  const auto b=[self portraitPoint:{1.-inset,1.}];
  return b.x>a.x&&b.y>a.y?CGRectMake(a.x,a.y,b.x-a.x,b.y-a.y):CGRectZero;
}
- (std::vector<refrozen::ios::Rect>)reservedControlRects {
  CGRect safe=[self safeRect];
  const auto p=recomp::gfx::LastPresentation();
  const auto layout=hud::current();
  const CGRect bounds=self.gameView.bounds;
  const CGRect frame=[self.gameView convertRect:bounds toView:self];
  const auto transform=self.gameView.transform;
  const auto view=reinterpret_cast<uintptr_t>((__bridge void*)self.gameView);
  auto snapshot=self.gameplayVisible?portraits::current():portraits::Snapshot{};
  const std::array<double,35> geometry={
    safe.origin.x,safe.origin.y,safe.size.width,safe.size.height,self.bounds.size.height,
    bounds.origin.x,bounds.origin.y,bounds.size.width,bounds.size.height,
    frame.origin.x,frame.origin.y,frame.size.width,frame.size.height,
    double(p.src_w),double(p.src_h),double(p.out_w),double(p.out_h),
    double(p.rect.left),double(p.rect.top),double(p.rect.right),double(p.rect.bottom),
    double(layout.active),double(layout.sidebar),layout.sidebarBounds.left,layout.sidebarBounds.top,
    layout.sidebarBounds.right,layout.sidebarBounds.bottom,hud::consoleTop.load(),double(self.gameplayVisible),
    transform.a,transform.b,transform.c,transform.d,transform.tx,transform.ty};
  bool samePortraits=snapshot.ui==_reservedSnapshot.ui;
  for(size_t i=0;samePortraits&&snapshot.ui&&i<snapshot.frames.size();++i){
    const auto a=snapshot.frames[i],b=_reservedSnapshot.frames[i];
    samePortraits=a.object==b.object&&a.rect==b.rect;
  }
  // born is freshness, not geometry. A stall still changes ui to zero, so the
  // existing protected portraits survive while console/clock stay current.
  if(_reservedCached&&_reservedGameView==view&&_reservedGeometry==geometry&&samePortraits)return _reservedCache;
  _reservedGameView=view;_reservedGeometry=geometry;_reservedSnapshot=snapshot;_reservedCached=true;
  std::vector<refrozen::ios::Rect> reserved={{safe.origin.x,safe.origin.y,safe.size.width,MAX(0,[self utilityTop]-safe.origin.y-10)}};
  if(!self.gameplayVisible){_protectedPortraits.clear();_reservedCache=reserved;return reserved;}
  // Preserve still-visible portraits during a guest stall. The console and
  // clock use current presentation geometry and must never use that cache.
  if(snapshot.ui){
    _protectedPortraits.clear();
    for(const auto& frame:snapshot.frames)if(frame.object){
      CGPoint a=[self portraitPoint:{frame.rect.left,frame.rect.top}],b=[self portraitPoint:{frame.rect.right,frame.rect.bottom}];
      if(std::isfinite(a.x)&&std::isfinite(a.y)&&b.x>a.x&&b.y>a.y)
        _protectedPortraits.push_back({a.x,a.y,b.x-a.x,b.y-a.y});
    }
  }
  reserved.insert(reserved.end(),_protectedPortraits.begin(),_protectedPortraits.end());
  // The original time-of-day ornament extends below the straight toolbar.
  CGPoint clockA=[self portraitPoint:{.43,0}],clockB=[self portraitPoint:{.57,.08}];
  if(clockB.x>clockA.x&&clockB.y>clockA.y)reserved.push_back({clockA.x,clockA.y,clockB.x-clockA.x,clockB.y-clockA.y});
  const CGRect console=[self dockedConsoleRect];
  if(!CGRectIsEmpty(console))reserved.push_back({console.origin.x,console.origin.y,console.size.width,console.size.height});
  _reservedCache=reserved;
  return reserved;
}
- (std::optional<RFPoint>)legalControlCenter:(CGPoint)point size:(CGSize)size safe:(CGRect)safe {
  return avoidReserved({point.x,point.y},{safe.origin.x,safe.origin.y,safe.size.width,safe.size.height},size.width,size.height,_reservedControls);
}
- (void)placeView:(UIView*)view ident:(NSString*)ident defaultFrame:(CGRect)frame safe:(CGRect)safe {
  NSArray* n=self.preferences[@"positions"][ident];
  if(n){
    auto p=placeSized({[n[0] doubleValue],[n[1] doubleValue]},{safe.origin.x,safe.origin.y,safe.size.width,safe.size.height},frame.size.width,frame.size.height,[self.preferences[@"left"] boolValue]);
    frame.origin=CGPointMake(p.x-frame.size.width/2,p.y-frame.size.height/2);
  }
  auto center=[self legalControlCenter:CGPointMake(CGRectGetMidX(frame),CGRectGetMidY(frame)) size:frame.size safe:safe];
  view.frame=center?CGRectMake(center->x-frame.size.width/2,center->y-frame.size.height/2,frame.size.width,frame.size.height):CGRectZero;
}
- (CGRect)safeRect { CGRect r=UIEdgeInsetsInsetRect(self.bounds,self.safeAreaInsets);return CGRectInset(r,10,10); }
- (NSString*)binding:(const Action&)a {return self.preferences[@"bindings"][@(a.ident)]?:@(a.binding);}
- (BOOL)groupVisible:(int)group {id v=self.preferences[@"groups"][@(group).stringValue];return !v||![v respondsToSelector:@selector(boolValue)]?group<=2:[v boolValue];}
- (BOOL)shortcutsVisible {return self.editingLayout||touchShortcutsVisible([self.preferences[@"showWithHardware"] boolValue],self.hardwareKeyboard,self.hardwareMouse);}
- (double)joystickDiameterForHeight:(double)height {
  return (height<420?44.:52.)*2.05*[self.preferences[@"joystickScale"] doubleValue];
}
- (void)safeAreaInsetsDidChange {
  [super safeAreaInsetsDidChange];
  [self setNeedsLayout];
}
- (void)invalidateChangedLayout {
  const auto p=recomp::gfx::LastPresentation();
  const auto a=p.rect,b=_layoutPresentation.rect;
  if(p.out_w!=_layoutPresentation.out_w||p.out_h!=_layoutPresentation.out_h||
     a.left!=b.left||a.top!=b.top||a.right!=b.right||a.bottom!=b.bottom||
     !CGRectEqualToRect(self.gameView.bounds,_layoutGameBounds)||
     !CGRectEqualToRect([self.gameView convertRect:self.gameView.bounds toView:self],_layoutGameFrame)||
     [self shortcutsVisible]!=_layoutShortcutsVisible||cameraFollowEnabled.load()!=_layoutFollowEnabled){
    [self setNeedsLayout];
  }
}
- (void)separateJoystickFromShortcuts:(CGRect)safe {
  UIView* joystick=self.buttons[@"joystick"];
  if(joystick.hidden||CGRectIsEmpty(joystick.frame))return;
  constexpr double gap=10.;
  const CGRect clearance=CGRectInset(joystick.frame,-gap,-gap);
  auto obstacles=_reservedControls;
  bool needsSpace=false;
  for(UIView* control in self.subviews){
    if(control==joystick||control.hidden||![control isKindOfClass:RFActionButton.class]||CGRectIsEmpty(control.frame))continue;
    const CGRect frame=control.frame;
    needsSpace|=CGRectIntersectsRect(frame,clearance);
    obstacles.push_back({frame.origin.x,frame.origin.y,frame.size.width,frame.size.height});
  }
  if(!needsSpace)return;
  auto center=avoidReserved({joystick.center.x,joystick.center.y},
    {safe.origin.x,safe.origin.y,safe.size.width,safe.size.height},joystick.bounds.size.width,joystick.bounds.size.height,obstacles,gap);
  if(center)joystick.center=CGPointMake(center->x,center->y);
}
- (void)layoutSubviews {
  _layoutPresentation=recomp::gfx::LastPresentation();
  _layoutGameBounds=self.gameView.bounds;
  _layoutGameFrame=[self.gameView convertRect:_layoutGameBounds toView:self];
  _layoutShortcutsVisible=[self shortcutsVisible];
  _layoutFollowEnabled=cameraFollowEnabled.load();
  // Lazily republish skill positions only after control layout changes.
  _skillPositions=nil;
  [super layoutSubviews];_reservedControls=[self reservedControlRects];CGRect r=[self safeRect];double side=std::clamp((r.size.height<420?44.:52.)*[self.preferences[@"scale"] doubleValue],44.,78.);BOOL left=[self.preferences[@"left"] boolValue];
  const CGRect console=[self dockedConsoleRect];
  const double bottom=CGRectGetMaxY(r);
  const double consoleBottom=CGRectIsEmpty(console)?bottom:std::min(bottom,CGRectGetMinY(console)-10.);
  const double rowBottom=(consoleBottom-r.origin.y)/r.size.height;
  for(const auto& a:actions){RFActionButton* b=self.buttons[@(a.ident)];NSArray* n=self.preferences[@"positions"][@(a.ident)];
    double controlSide=[b isKindOfClass:RFJoystickButton.class]?[self joystickDiameterForHeight:r.size.height]:([b.actionID isEqual:@"attack"]?side*1.26:side);
    if(a.group==3)controlSide=std::max(48.,controlSide); // Match the live hero dock touch target.
    RFPoint preferred={a.x,a.y};
    // Thumb zones in physical points, so iPhone and iPad retain useful gaps.
    auto leftBottom=[&](double x,double y){return RFPoint{x*side/r.size.width,rowBottom-y*side/r.size.height};};
    auto rightBottom=[&](double x,double y){return RFPoint{1-x*side/r.size.width,rowBottom-y*side/r.size.height};};
    NSString* ident=b.actionID;
    if([ident isEqual:@"joystick"])preferred=leftBottom(1.25,1.35);
    else if([ident isEqual:@"select"])preferred=leftBottom(.65,3.7);
    else if([ident isEqual:@"command"])preferred=leftBottom(2,3.7);
    else if([ident isEqual:@"townportal"])preferred=leftBottom(3.35,3.7);
    else if([ident isEqual:@"teleport"])preferred=leftBottom(4.7,3.7);
    else if([ident isEqual:@"hero"])preferred=leftBottom(.65,5);
    else if([ident isEqual:@"base"])preferred=leftBottom(2,5);
    else if([ident isEqual:@"follow"])preferred=leftBottom(3.05,5);
    else if([ident isEqual:@"control"]&&r.size.height<420)preferred=leftBottom(3.35,1.5);
    else if([ident isEqual:@"chat"])preferred=leftBottom(.65,6.3);
    else if([ident isEqual:@"menu"])preferred={.65*side/r.size.width,.65*side/r.size.height};
    else if([ident isEqual:@"attack"])preferred=rightBottom(.85,1.05);
    else if([ident isEqual:@"stop"])preferred=rightBottom(.85,2.65);
    else if([ident isEqual:@"hold"])preferred=rightBottom(2.2,2.05);
    else if([ident isEqual:@"patrol"])preferred=rightBottom(2.65,.65);
    else if([ident isEqual:@"escape"])preferred=rightBottom(.85,4.65);
    else if([ident isEqual:@"shift"])preferred=rightBottom(2.15,4.65);
    else if(a.group==2){
      int slot=[ident isEqual:@"ctrl"]?0:[ident isEqual:@"control"]?0:std::atoi(a.ident+5);
      preferred={.5+(slot-2.5)*1.12*side/r.size.width,rowBottom-([ident isEqual:@"control"]?2.1:.65)*side/r.size.height};
    }else if(a.group==3){
      NSUInteger slot=[SkillLayoutIDs() indexOfObject:ident];
      const double x[]={4.05,4.25,3.55,2.4},y[]={.65,2,3.25,3.5};
      if(slot<4)preferred=rightBottom(x[slot],y[slot]);
      else if(slot<12){const double cell=std::max(48.,side)+12;
        preferred={.5+(double((slot-4)%4)-1.5)*cell/r.size.width,(std::max(70.,r.size.height*.22)+(double((slot-4)/4)+.5)*cell)/r.size.height};}
    }else if(a.group==4){
      int slot=int([@[@"item7",@"item8",@"item4",@"item5",@"item1",@"item2"] indexOfObject:ident]);preferred=rightBottom(3.6+(slot%2)*1.18,.65+(slot/2)*1.18);
    }
    auto p=placeSized(n?RFPoint{[n[0] doubleValue],[n[1] doubleValue]}:preferred,{r.origin.x,r.origin.y,r.size.width,r.size.height},controlSide,controlSide,left);
    auto legal=[self legalControlCenter:CGPointMake(p.x,p.y) size:CGSizeMake(controlSide,controlSide) safe:r];
    b.frame=legal?CGRectMake(legal->x-controlSide/2,legal->y-controlSide/2,controlSide,controlSide):CGRectZero;
    BOOL individuallyHidden=[self.preferences[@"hiddenIcons"][b.actionID] boolValue];
    b.hidden=![self shortcutsVisible]||self.collapsed||![self groupVisible:a.group]||individuallyHidden||(a.group==3&&(self.heroDock!=nil||(!self.editingLayout&&[SkillLayoutIDs() indexOfObject:ident]>=4)));b.alpha=self.editingLayout?1.:[self.preferences[@"opacity"] doubleValue];
    // Every visible preview is directly editable. The picker only raises an
    // overlapped button; it must not disable the rest of the editor.
    b.userInteractionEnabled=YES;
    b.accessibilityValue=self.editingLayout?(individuallyHidden?@"hidden":@"visible"):@"";
    b.accessibilityHint=self.editingLayout?[self text:@"轻点隐藏或恢复，拖动调整位置"]:nil;
    NSString* title=CustomKeyID(b.actionID)?[self customButtonTitle:b.actionID]:[self text:@(a.title)];
    if([b.actionID isEqual:@"joystick"]){
      b.accessibilityLabel=[self text:self.heroJoystickAvailable?@"英雄移动":@"镜头"];
      title=nil;
    }
    if(CustomKeyID(b.actionID))b.accessibilityLabel=[self customChordTitle:b.actionID];
    if(a.group==3){NSString* slot=@{@"skillQ":@"1",@"skillW":@"2",@"skillE":@"3",@"skillR":@"4"}[b.actionID];if(slot)title=[title stringByAppendingFormat:@" %@",slot];}
    if(a.group==4){NSString* slot=@{@"item7":@"1",@"item8":@"2",@"item4":@"3",@"item5":@"4",@"item1":@"5",@"item2":@"6"}[b.actionID];title=[title stringByAppendingFormat:@" %@",slot];}
    if([b.actionID isEqual:@"follow"]&&!self.editingLayout)b.accessibilityValue=_layoutFollowEnabled?@"1":@"0";
    [b setTitle:title forState:UIControlStateNormal];
    NSString* binding=[self binding:a];int group=([b.actionID hasPrefix:@"group"]&&binding.length==1)?groups::digitGroup(char([binding characterAtIndex:0])):-1;
    BOOL selectedGroup=group>=0&&(self.selectedGroups&(1u<<group));
    if([b.actionID hasPrefix:@"group"]&&!self.editingLayout){b.accessibilityValue=selectedGroup?[self text:@"当前编队"]:@"";}
    b.accessibilityTraits=selectedGroup?(b.accessibilityTraits|UIAccessibilityTraitSelected):(b.accessibilityTraits&~UIAccessibilityTraitSelected);
    BOOL active=([b.actionID isEqual:@"teleport"]&&self.teleportTargeting)||selectedGroup||([b.actionID isEqual:@"select"]&&!self.commandMode)||([b.actionID isEqual:@"command"]&&self.commandMode)||([b.actionID isEqual:@"ctrl"]&&self.assigningGroup)||([b.actionID isEqual:@"shift"]&&self.queueMode)||([b.actionID isEqual:@"control"]&&self.controlMode)||([b.actionID isEqual:@"health"]&&self.healthMode)||([b.actionID isEqual:@"follow"]&&_layoutFollowEnabled);
    b.backgroundColor=UIColor.clearColor;
    b.layer.borderColor=[self accent].CGColor;b.layer.borderWidth=(active||self.editingLayout)?2:0;b.layer.shadowColor=UIColor.blackColor.CGColor;b.layer.shadowOpacity=.15;b.layer.shadowRadius=2;
  }
  for(NSUInteger i=0;i<self.groupTabs.count;i++){UIButton* tab=self.groupTabs[i];[self placeView:tab ident:((RFActionButton*)tab).actionID defaultFrame:CGRectMake(r.origin.x+136+i*56,r.origin.y+8,48,48) safe:r];tab.hidden=self.collapsed||![self shortcutsVisible]||[self.preferences[@"hiddenIcons"][((RFActionButton*)tab).actionID] boolValue];tab.backgroundColor=[self groupVisible:(int)tab.tag]?[UIColor colorWithRed:.35 green:.24 blue:.09 alpha:.96]:Stone();}
  [self placeView:self.gear ident:@"utility.settings" defaultFrame:CGRectMake(CGRectGetMaxX(r)-112,[self utilityTop],48,48) safe:r];[self placeView:self.collapse ident:@"utility.collapse" defaultFrame:CGRectMake(CGRectGetMaxX(r)-56,[self utilityTop],48,48) safe:r];
  self.collapse.hidden=self.collapsed||![self shortcutsVisible];
  [self.collapse setTitle:[self text:self.collapsed?@"展开":@"收起"] forState:UIControlStateNormal];
  [self placeView:self.done ident:@"utility.done" defaultFrame:CGRectMake(CGRectGetMidX(r)+30,CGRectGetMinY(r),128,44) safe:r];
  [self placeView:self.editPicker ident:@"utility.picker" defaultFrame:CGRectMake(CGRectGetMidX(r)-170,CGRectGetMinY(r),190,44) safe:r];self.editPicker.hidden=!self.editingLayout;
  [self.editPicker setTitle:[self text:@"备选按键"] forState:UIControlStateNormal];
  if(self.editingLayout){RFActionButton* selected=self.buttons[self.editingActionID];if(selected)[self bringSubviewToFront:selected];[self bringSubviewToFront:self.editPicker];[self bringSubviewToFront:self.done];}self.done.hidden=!self.editingLayout;
  [self.gear setTitle:[self text:@"设置"] forState:UIControlStateNormal];[self.done setTitle:[self text:@"完成布局"] forState:UIControlStateNormal];for(NSUInteger i=0;i<self.groupTabs.count;i++)[self.groupTabs[i] setTitle:[self text:@[@"编队",@"技能",@"物品"][i]] forState:UIControlStateNormal];
  for(UIButton* utility in [@[self.gear,self.collapse,self.done,self.editPicker] arrayByAddingObjectsFromArray:self.groupTabs])[self style:utility];
  self.gear.accessibilityValue=[NSString stringWithFormat:@"race=%ld;mode=%@;selected=%ld",(long)[self race],[self automaticRace]?@"auto":@"manual",(long)self.selectedCount];
  [self emblem:self.gear symbol:@"gearshape.fill"];[self emblem:self.collapse symbol:self.collapsed?@"arrow.up.left.and.arrow.down.right":@"arrow.down.right.and.arrow.up.left"];[self emblem:self.done symbol:@"checkmark.seal.fill"];[self emblem:self.editPicker symbol:@"square.grid.2x2.fill"];
  for(NSUInteger i=0;i<self.groupTabs.count;i++){UIButton* tab=self.groupTabs[i];[self emblem:tab symbol:@[@"person.3.fill",@"sparkles",@"bag.fill"][i]];tab.layer.borderWidth=[self groupVisible:(int)tab.tag]?2:0;tab.layer.borderColor=[self accent].CGColor;}
  for(const auto& a:actions){RFActionButton* b=self.buttons[@(a.ident)];
    if([b isKindOfClass:RFJoystickButton.class]){RFJoystickButton* stick=(RFJoystickButton*)b;stick.inputEnabled=!self.editingLayout;stick.accent=[self accent];stick.surface=[self surface];stick.artworkRace=[self race];
      [stick setBackgroundImage:nil forState:UIControlStateNormal];stick.backgroundColor=UIColor.clearColor;stick.layer.cornerRadius=stick.bounds.size.width/2;
      stick.paintedBadge=YES;stick.wideBadge=NO;stick.titleLabel.font=[UIFont systemFontOfSize:11 weight:UIFontWeightSemibold];[stick setNeedsDisplay];}
    else [self emblem:b symbol:[self symbolFor:@(a.ident)]];
  }
  [self separateJoystickFromShortcuts:r];
  [self layoutPalette:r];
  self.status.textColor=[self accent];self.status.backgroundColor=[[self surface] colorWithAlphaComponent:.9];
  self.status.frame=CGRectMake(CGRectGetMidX(r)-135,CGRectGetMinY(r)+48,270,24);
  self.status.text=self.editingLayout?@"长按编辑 · 拖动调整 · 轻点移除 · 自动保存":self.teleportTargeting?[self text:@"传送 · 浏览小地图后轻点大地图选点，再点传送或取消退出"]:self.assigningGroup?@"编组：点 1–5 指派选中单位":self.commandMode?@"命令 · 点击目标下达右键指令":@"";
  self.status.hidden=![self shortcutsVisible]||self.collapsed||self.status.text.length==0;
  self.status.text=[self text:self.status.text];
  NSMutableArray<NSString*>* numbers=[NSMutableArray array];for(unsigned i=0;i<10;++i)if(self.selectedGroups&(1u<<i))[numbers addObject:@(i+1).stringValue];
  self.groupBadge.text=[NSString stringWithFormat:@"%@ %@",[[self text:@"编队编号"] isEqual:@"Group"]?@"Group":@"编队",[numbers componentsJoinedByString:@" · "]];
  self.groupBadge.textColor=[self accent];self.groupBadge.backgroundColor=[[self surface] colorWithAlphaComponent:.86];
  self.groupBadge.layer.borderColor=[self accent].CGColor;self.groupBadge.layer.borderWidth=1;
  CGFloat badgeWidth=MIN(r.size.width,MAX(100,[self.groupBadge sizeThatFits:CGSizeMake(r.size.width,28)].width+24));
  self.groupBadge.frame=CGRectMake(CGRectGetMidX(r)-badgeWidth/2,CGRectGetMaxY(self.status.frame)+8,badgeWidth,28);
  self.groupBadge.hidden=!self.gameplayVisible||!self.selectedGroups||self.editingLayout||self.panel!=nil||self.hidden;

  if(self.panel)[self layoutSettings];

  [self layoutMinimap];
  [self bringSubviewToFront:self.gear];[self bringSubviewToFront:self.collapse];[self bringSubviewToFront:self.done];if(self.panel)[self bringSubviewToFront:self.panel];
}
- (BOOL)gestureRecognizerShouldBegin:(UIGestureRecognizer*)gesture {
  if([gesture isKindOfClass:UILongPressGestureRecognizer.class]&&[gesture.view isKindOfClass:RFJoystickButton.class]){
    CGPoint d=((RFJoystickButton*)gesture.view).displacement;StickTrace("hold-guard",d.x,d.y);
    return hypot(d.x,d.y)<.22;
  }
  return YES;
}
- (void)dragMinimap:(UIPanGestureRecognizer*)pan {
  RFActionButton* handle=self.minimapHandle;CGRect safe=[self safeRect];
  if(pan.state==UIGestureRecognizerStateBegan)[self releaseInputs];
  CGPoint delta=[pan translationInView:self];
  auto point=handle->layoutDrag.position({handle.center.x,handle.center.y},{delta.x,delta.y},pan.state==UIGestureRecognizerStateBegan);
  auto normalized=normalize(point,{safe.origin.x,safe.origin.y,safe.size.width,safe.size.height});
  if([self.preferences[@"left"] boolValue])normalized.x=1-normalized.x;
  self.preferences[@"positions"][@"utility.minimap"]=@[@(normalized.x),@(normalized.y)];[self save];[self layoutIfNeeded];
}
- (void)layoutMinimap {
  CGRect safe=[self safeRect];CGFloat side=std::clamp(double(safe.size.width)*.16,116.,190.);
  double aspect=hud::mapAspect.load();if(!std::isfinite(aspect)||aspect<=0)aspect=1;
  _lastMapAspect=aspect;
  const CGFloat width=aspect>=1?side:side*aspect,height=aspect>=1?side/aspect:side,handleWidth=MAX(44,width);
  self.minimapHandle.hidden=!(self.gameplayVisible&&[self.preferences[@"hideHUD"] boolValue])||self.panel!=nil||self.editingLayout;
  [self.minimapHandle setTitle:[self text:@"小地图 · 拖动移动"] forState:UIControlStateNormal];self.minimapHandle.titleLabel.font=[UIFont systemFontOfSize:12 weight:UIFontWeightSemibold];
  [self placeView:self.minimapHandle ident:@"utility.minimap" defaultFrame:CGRectMake(CGRectGetMaxX(safe)-handleWidth,[self utilityTop]+56,handleWidth,26) safe:safe];
  CGRect handle=self.minimapHandle.frame;handle.origin.y=std::clamp(double(handle.origin.y),double(CGRectGetMinY(safe)),double(CGRectGetMaxY(safe)-height-30));self.minimapHandle.frame=handle;[self emblem:self.minimapHandle symbol:@"map.fill"];
  auto p=recomp::gfx::LastPresentation();if(!self.gameView||p.out_w<=0||p.out_h<=0||p.rect.right<=p.rect.left||p.rect.bottom<=p.rect.top)return;
  CGRect map=CGRectMake(CGRectGetMaxX(handle)-width,CGRectGetMaxY(handle)+4,width,height);
  CGPoint a=[self.gameView convertPoint:map.origin fromView:self],b=[self.gameView convertPoint:CGPointMake(CGRectGetMaxX(map),CGRectGetMaxY(map)) fromView:self];
  const auto bounds=self.gameView.bounds;
  auto normalized=[&](CGPoint v){return popup::Point{(v.x/bounds.size.width*p.out_w-p.rect.left)/(p.rect.right-p.rect.left),(v.y/bounds.size.height*p.out_h-p.rect.top)/(p.rect.bottom-p.rect.top)};};
  CGPoint safeA=[self.gameView convertPoint:CGPointMake(CGRectGetMinX(safe)+6,[self utilityTop]+4) fromView:self];
  CGPoint safeB=[self.gameView convertPoint:CGPointMake(CGRectGetMaxX(safe)-6,CGRectGetMaxY(safe)-6) fromView:self];
  auto start=normalized(safeA),end=normalized(safeB);
  hud::setSidebarSafe({std::max(0.,start.x),std::max(.065,start.y),std::min(1.,end.x),std::min(1.,end.y)});
  auto tl=normalized(a),br=normalized(b);hud::setMapDestination({tl.x,tl.y,br.x,br.y});
}
// UIKit's default iPad pointer is a pale disc. The SDL game surface uses
// the Warcraft software cursor; native settings retain their normal pointer.
- (UIPointerRegion*)pointerInteraction:(UIPointerInteraction*)interaction regionForRequest:(UIPointerRegionRequest*)request defaultRegion:(UIPointerRegion*)region {
  return [UIPointerRegion regionWithRect:interaction.view.bounds identifier:@"rf.game.pointer"];
}
- (UIPointerStyle*)pointerInteraction:(UIPointerInteraction*)interaction styleForRegion:(UIPointerRegion*)region {
  static BOOL logged=NO;if(!logged){logged=YES;std::fprintf(stderr,"ios-pointer: UIKit hidden style requested view=%s\n",NSStringFromClass(interaction.view.class).UTF8String);}
  return [UIPointerStyle hiddenPointerStyle];
}
- (UIView*)hitTest:(CGPoint)point withEvent:(UIEvent*)event {
  UIView* hit=[super hitTest:point withEvent:event];
  if(hit==self&&(self.panel||self.editingLayout))return self; // modal/edit guard, no game commands
  return hit==self?nil:hit;
}
- (BOOL)gestureRecognizer:(UIGestureRecognizer*)g shouldReceiveTouch:(UITouch*)t {
  if([g isKindOfClass:RFJoystickGesture.class])return self.gameplayVisible&&!self.editingLayout&&!self.panel&&!self.collapsed;
  if(g==self.gameGesture)return acceptsSurfaceTouch(self.panel!=nil,self.editingLayout,self.collapsed,[t.view isDescendantOfView:self],self.window.rootViewController.presentedViewController!=nil);
  if([g isKindOfClass:UILongPressGestureRecognizer.class]&&g.view.superview==self.paletteScroll)return self.editingLayout&&!self.palette.hidden;
  if([g isKindOfClass:UILongPressGestureRecognizer.class])return self.gameplayVisible&&!self.editingLayout&&!self.panel&&!self.collapsed;
  return self.editingLayout;
}
- (void)sendKey:(SDL_Scancode)scan down:(BOOL)down {
  if(scan==SDL_SCANCODE_UNKNOWN)return;
  if(down){if(!_keys.press(scan))return;}else{if(!_keys.release(scan))return;}
  if(!SDL_GetWindowFromID(self.sdlID))return;
  SDL_Event e{};e.type=down?SDL_EVENT_KEY_DOWN:SDL_EVENT_KEY_UP;e.key.windowID=self.sdlID;e.key.scancode=scan;e.key.key=SDL_GetKeyFromScancode(scan,SDL_KMOD_NONE,false);e.key.down=down;
  if(_keys.held(SDL_SCANCODE_LCTRL))e.key.mod|=SDL_KMOD_LCTRL;if(_keys.held(SDL_SCANCODE_LSHIFT))e.key.mod|=SDL_KMOD_LSHIFT;if(_keys.held(SDL_SCANCODE_LALT))e.key.mod|=SDL_KMOD_LALT;SDL_PushEvent(&e);
}
- (RFPoint)windowPoint:(RFPoint)p {
  SDL_Window* w=SDL_GetWindowFromID(self.sdlID);int width=1,height=1;if(w)SDL_GetWindowSize(w,&width,&height);
  UIView* view=self.gameView;if(!view)return {};
  CGPoint local=[view convertPoint:CGPointMake(p.x,p.y) fromView:self];CGRect bounds=view.bounds;
  RFPoint n=normalize({local.x,local.y},{bounds.origin.x,bounds.origin.y,bounds.size.width,bounds.size.height});
  return {n.x*std::max(1,width-1),n.y*std::max(1,height-1)};
}
- (void)movePointer:(RFPoint)p {
  if(!SDL_GetWindowFromID(self.sdlID))return;RFPoint previous=_pointer;
  const RFPoint next=[self windowPoint:p];
  _pointer=next;
  if(_heldMouse.count(SDL_BUTTON_MIDDLE)){
    const double gain=[self.preferences[@"cameraDragSpeed"] doubleValue];
    if(gain!=1.){
      // Use successive unscaled samples so reversing at an edge responds immediately.
      int w=1,h=1;SDL_GetWindowSize(SDL_GetWindowFromID(self.sdlID),&w,&h);
      _pointer={std::clamp(previous.x+(next.x-_lastWindowPoint.x)*gain,0.,double(std::max(0,w-1))),
                std::clamp(previous.y+(next.y-_lastWindowPoint.y)*gain,0.,double(std::max(0,h-1)))};
    }
  }
  _lastWindowPoint=next;
  SDL_Event e{};e.type=SDL_EVENT_MOUSE_MOTION;e.motion.windowID=self.sdlID;e.motion.which=kNativeTouch;e.motion.x=_pointer.x;e.motion.y=_pointer.y;
  if(_heldMouse.count(SDL_BUTTON_MIDDLE)){e.motion.xrel=_pointer.x-previous.x;e.motion.yrel=_pointer.y-previous.y;}
  for(Uint8 b:_heldMouse)e.motion.state|=SDL_BUTTON_MASK(b);SDL_PushEvent(&e);
}
- (void)mouse:(int)button down:(BOOL)down tap:(BOOL)tap {
  if(!SDL_GetWindowFromID(self.sdlID))return;if(down){if(!_heldMouse.insert(button).second)return;}else if(!_heldMouse.erase(button))return;
  recomp::hle::PushNativeTouchButton(self.sdlID,button,down,tap,_pointer.x,_pointer.y);
}
- (std::optional<refrozen::ios::popup::Point>)displayPoint:(CGPoint)point {
  if(!self.gameplayVisible||self.panel||self.editingLayout||self.hidden||!self.window||UIApplication.sharedApplication.applicationState!=UIApplicationStateActive)return {};
  UIView* view=self.gameView;if(!view)return {};
  CGPoint local=[view convertPoint:point fromView:self];CGRect bounds=view.bounds;
  auto p=refrozen::ios::popup::Point{(local.x-bounds.origin.x)/bounds.size.width,(local.y-bounds.origin.y)/bounds.size.height};
  const auto presentation=recomp::gfx::LastPresentation();const auto r=presentation.rect;
  if(presentation.out_w<=0||presentation.out_h<=0||r.right<=r.left||r.bottom<=r.top)return {};
  p.x=(p.x*presentation.out_w-r.left)/(r.right-r.left);p.y=(p.y*presentation.out_h-r.top)/(r.bottom-r.top);
  return p;
}
- (std::optional<refrozen::ios::popup::Point>)sourcePoint:(CGPoint)point {
  auto p=[self displayPoint:point];return p?std::optional(hud::current().source(*p)):std::nullopt;
}
- (CGPoint)portraitPoint:(popup::Point)point {
  const auto p=recomp::gfx::LastPresentation();const auto r=p.rect;
  if(p.out_w<=0||p.out_h<=0||!self.gameView)return CGPointZero;
  CGRect b=self.gameView.bounds;
  CGPoint local=CGPointMake(b.origin.x+(r.left+point.x*(r.right-r.left))*b.size.width/p.out_w,
    b.origin.y+(r.top+point.y*(r.bottom-r.top))*b.size.height/p.out_h);
  return [self.gameView convertPoint:local toView:self];
}
- (std::optional<unsigned>)portraitAt:(CGPoint)point {
  auto p=[self displayPoint:point];if(!p||[self minimapAt:point])return {};
  return portraits::hit(portraits::current(),*p);
}
- (void)movePortrait:(unsigned)slot point:(CGPoint)point frame:(popup::Rect)frame save:(BOOL)save {
  auto p=[self displayPoint:point];if(!p||slot>=portraits::count)return;
  CGRect safe=CGRectInset([self safeRect],8,8);
  auto a=[self displayPoint:safe.origin],b=[self displayPoint:CGPointMake(CGRectGetMaxX(safe),CGRectGetMaxY(safe))];
  if(!a||!b)return;
  // Keep the whole native button below the resource strip and above console
  // compositing. This also keeps it usable when the bottom HUD is restored.
  popup::Rect area{std::max(0.,a->x),std::max(.065,a->y),std::min(1.,b->x),std::min(hud::consoleTop.load(),b->y)};
  const auto layout=hud::current();
  const auto placed=portraits::placeCenter(*p,frame,area,layout.sidebar?layout.sidebarBounds:layout.active?layout.mapDestination:popup::Rect{});
  if(!placed)return;
  const auto center=*placed;
  portraits::setTarget(slot,center);
  if(save){self.preferences[@"positions"][PortraitID(slot)]=@[@(center.x),@(center.y)];[self save];}
}
- (BOOL)minimapAt:(CGPoint)point {
  auto p=[self displayPoint:point];if(!p)return NO;
  const auto layout=hud::current();
  // The invisible original map is now terrain. Test the displayed rectangle
  // before its coordinates are mapped back to the original game minimap.
  return layout.active?hud::inside(layout.mapDestination,*p):popup::surfaceMinimap(*p);
}
- (std::optional<refrozen::ios::popup::State>)commandAt:(CGPoint)point {
  const auto layout=hud::current();auto display=[self displayPoint:point];
  if(layout.active&&(!display||!layout.onPanel(*display)))return std::nullopt;
  auto p=[self sourcePoint:point];return p?refrozen::ios::popup::surfaceCommand(*p):std::nullopt;
}
- (std::optional<refrozen::ios::popup::InventoryHit>)inventoryAt:(CGPoint)point {
  const auto layout=hud::current();auto display=[self displayPoint:point];
  if(layout.active&&(!display||!layout.onPanel(*display)))return std::nullopt;
  auto p=[self sourcePoint:point];return p?refrozen::ios::popup::surfaceInventory(*p):std::nullopt;
}
- (BOOL)singlePanAt:(CGPoint)point {
  auto display=[self displayPoint:point];
  if((display&&hud::current().onPanel(*display))||[self minimapAt:point])return NO;
  if(popup::teleportArmed())return YES;
  if(cameragestures::fingers(self.preferences)!=1)return NO;
  RFPoint n=normalize({point.x,point.y},{0,0,self.bounds.size.width,self.bounds.size.height});
  if(!self.gameplayVisible||self.commandMode||self.forceBoxSelection||n.y<.05||(n.y>.73&&!hud::current().sidebar&&![self.preferences[@"hideHUD"] boolValue]))return NO;
  auto read=[](uint32_t address,uint32_t& value){char expression[32];std::snprintf(expression,sizeof(expression),"[0x%x]",address);return recomp::g_proc&&recomp::EvalGuestExpr(expression,&value);};
  if(!normalSelectionMode(read))return NO;
  return YES;
}
- (void)cancelSelection:(BOOL)selectionOnly {
  const bool targeting=popup::teleportArmed();
  [self releaseInputs];self.commandMode=NO;self.forceBoxSelection=NO;
  if(self.gameplayVisible&&!targeting)recomp::hle::PushNativeCancel(self.sdlID,selectionOnly);
  [self setNeedsLayout];
}
- (void)outputs:(const std::vector<Output>&)outputs {
  // A completed tap arrives as a batch. Consume both edges together so a
  // successful teleport never leaks an ordinary selection/move into the game.
  if(popup::teleportArmed())for(const auto& e:outputs){
    if(e.kind!=Kind::Button||e.code!=SDL_BUTTON_LEFT||!e.down||!e.tap)continue;
    CGPoint point=CGPointMake(e.point.x,e.point.y);
    if([self minimapAt:point])break;
    auto source=[self sourcePoint:point];auto hero=popup::latestHero();
    if(source&&hero&&popup::contains(hero->world,*source)){
      popup::queueTeleport(self.sdlID,*source);
      self.teleportTargeting=popup::teleportArmed();[self setNeedsLayout];return;
    }
    popup::cancelTeleport();self.teleportTargeting=NO;[self setNeedsLayout];
  }
  for(const auto& e:outputs){
  if(e.kind==Kind::Button&&e.code==SDL_BUTTON_MIDDLE)SetCameraFollowManual(FollowManual::Pan,e.down);
  if(e.kind==Kind::Zoom||(e.kind==Kind::Button&&e.code==SDL_BUTTON_MIDDLE&&e.down))[self closeCommandPopup];
  if(e.kind==Kind::Cancel){[self cancelSelection:YES];continue;}
  if(e.kind==Kind::Move)[self movePointer:e.point];
  else if(e.kind==Kind::Button)[self mouse:e.code down:e.down tap:e.tap];
  else if(e.kind==Kind::Zoom&&SDL_GetWindowFromID(self.sdlID)){
    SDL_Event wheel{};wheel.type=SDL_EVENT_MOUSE_WHEEL;wheel.wheel.windowID=self.sdlID;wheel.wheel.which=kNativeTouch;wheel.wheel.y=e.code;wheel.wheel.direction=SDL_MOUSEWHEEL_NORMAL;wheel.wheel.mouse_x=_pointer.x;wheel.wheel.mouse_y=_pointer.y;SDL_PushEvent(&wheel);
  }
}}
- (void)chordEdges:(const std::vector<KeyEdge>&)edges {
  for(auto edge:edges)[self sendKey:static_cast<SDL_Scancode>(edge.code) down:edge.down];
  self.assigningGroup=_groupChord.armed();if(!self.assigningGroup)_assignmentButton=nil;[self setNeedsLayout];
}
- (void)actionTap:(RFActionButton*)button {
  [self actionDown:button];[self actionUp:button];
}
- (void)suspendHeroMovement {_heroMovement.suspend();popup::suspendHeroMovement();}
- (void)updateHeroMovement {
  RFJoystickButton* stick=(RFJoystickButton*)self.buttons[@"joystick"];
  BOOL allowed=!popup::teleportArmed()&&[self.preferences[@"heroMovement"] boolValue]&&self.gameplayVisible&&
    !self.hidden&&!self.editingLayout&&!self.panel&&!self.collapsed&&[self shortcutsVisible]&&!stick.hidden&&
    UIApplication.sharedApplication.applicationState==UIApplicationStateActive;
  auto hero=allowed?popup::latestHero():nullptr;
  BOOL available=hero!=nullptr;
  if(available!=self.heroJoystickAvailable){self.heroJoystickAvailable=available;[self setNeedsLayout];}
  if(!allowed){_heroMovement.cancel();_stickRouting=_stickHero=false;return;}
  if(!hero)return; // original Move/skill target mode may transiently hide the normal grid
  const auto now=SDL_GetTicks();auto intent=_heroMovement.poll(hero->state.selection,now);
  if(intent!=popup::HeroMovement::Intent::None&&popup::queueHeroMove(hero,self.sdlID,
     intent==popup::HeroMovement::Intent::Stop?popup::Point{}:_heroMovement.vector()))_heroMovement.accept(intent,now);
}
- (void)joystickChanged:(RFJoystickButton*)stick {
  if(self.editingLayout||self.panel||self.collapsed||self.hidden){SetCameraStick(0,0);_heroMovement.cancel();_stickRouting=_stickHero=false;return;}
  const bool deflected=hypot(stick.displacement.x,stick.displacement.y)>.22;
  auto hero=popup::latestHero();
  if(deflected&&!_stickRouting){_stickRouting=true;_stickHero=!popup::teleportArmed()&&[self.preferences[@"heroMovement"] boolValue]&&hero!=nullptr;
    if(_stickHero){_stickSelection=hero->state.selection;ResumeCameraFollow();}}
  if(_stickHero){
    SetCameraStick(0,0);
    _heroMovement.input({stick.displacement.x,stick.displacement.y},_stickSelection);
    [self updateHeroMovement];
  }else{
    if(deflected)[self closeCommandPopup];
    SetCameraStick(stick.displacement.x,stick.displacement.y);
  }
  if(!deflected){_stickRouting=false;_stickHero=false;}
}
- (void)longPressEdit:(UILongPressGestureRecognizer*)hold {
  if(hold.state!=UIGestureRecognizerStateBegan)return;
  [self startEdit];if([hold.view isKindOfClass:RFActionButton.class])self.editingActionID=((RFActionButton*)hold.view).actionID;
  UIImpactFeedbackGenerator* haptic=[[UIImpactFeedbackGenerator alloc]initWithStyle:UIImpactFeedbackStyleLight];[haptic impactOccurred];
}
- (void)actionDown:(RFActionButton*)button {
  [self suspendHeroMovement];
  if(self.editingLayout||self.panel||self.collapsed)return;const Action* a=ActionFor(button.actionID);if(!a)return;
  if([button.actionID isEqual:@"teleport"]){
    if(popup::teleportArmed()){popup::cancelTeleport();self.teleportTargeting=NO;}
    else{
      if(_groupChord.armed())[self chordEdges:_groupChord.cancel()];
      auto held=_heldMouse;for(auto b:held)[self mouse:b down:NO tap:NO];
      self.teleportTargeting=popup::armTeleport(self.sdlID);
      if(self.teleportTargeting){self.commandMode=NO;self.forceBoxSelection=NO;BeginCameraExploration();}
      else UIAccessibilityPostNotification(UIAccessibilityAnnouncementNotification,[self text:@"先选中一个己方英雄，传送仅限离线对局。"]);
    }
    [self setNeedsLayout];return;
  }
  if([button.actionID isEqual:@"escape"]){[self cancelSelection:NO];return;}
  popup::cancelTeleport();self.teleportTargeting=NO;
  if([button.actionID isEqual:@"chat"]){[self presentTextInput:YES];return;}
  if([button.actionID isEqual:@"follow"]){[self toggleCameraFollow];return;}
  if([button.actionID isEqual:@"select"]||[button.actionID isEqual:@"command"]){[self releaseInputs];self.commandMode=commandModeAfterAction(self.commandMode,a->ident,a->group);self.forceBoxSelection=[button.actionID isEqual:@"select"];[self setNeedsLayout];return;}
  if([button.actionID isEqual:@"townportal"]){
    if(_groupChord.armed())[self chordEdges:_groupChord.cancel()];
    if(popup::queueTownPortal(self.sdlID)){
      self.commandMode=NO;self.forceBoxSelection=NO;[self setNeedsLayout];
    }else{
      UINotificationFeedbackGenerator* feedback=[UINotificationFeedbackGenerator new];[feedback notificationOccurred:UINotificationFeedbackTypeWarning];
      UIAccessibilityPostNotification(UIAccessibilityAnnouncementNotification,[self text:@"选中携带回城卷轴的英雄，点击回城后再点友方主基地。"]);
    }
    return;
  }
  if([button.actionID isEqual:@"ctrl"]){[self chordEdges:_groupChord.toggle(SDL_SCANCODE_LCTRL)];return;}
  if([button.actionID isEqual:@"control"]){self.controlMode=!self.controlMode;[self sendKey:SDL_SCANCODE_LCTRL down:self.controlMode];[self setNeedsLayout];return;}
  if([button.actionID isEqual:@"health"]){self.healthMode=!self.healthMode;[self sendKey:SDL_SCANCODE_LALT down:self.healthMode];[self setNeedsLayout];return;}
  // An armed modifier belongs only to the next group-number gesture.
  if(a->group!=2&&_groupChord.armed())[self chordEdges:_groupChord.cancel()];
  if([button.actionID isEqual:@"shift"]){self.queueMode=!self.queueMode;[self sendKey:SDL_SCANCODE_LSHIFT down:self.queueMode];[self setNeedsLayout];return;}
  if([button.actionID isEqual:@"escape"]||[button.actionID isEqual:@"menu"])[self releaseInputs];
  SDL_Scancode scan=Scan([self binding:*a]);
  if(_buttonKeys.count(button.actionID))return;
  if(self.assigningGroup&&a->group==2){
    if(_assignmentButton)return;
    auto edges=_groupChord.begin(scan);if(!edges.empty())_assignmentButton=button.actionID;
    [self chordEdges:edges];return;
  }
  if(scan==SDL_SCANCODE_UNKNOWN)return;
  if(CustomKeyID(button.actionID)){
    const unsigned mask=[self.preferences[@"keyModifiers"][button.actionID] unsignedIntValue];
    const SDL_Scancode modifiers[]={SDL_SCANCODE_LCTRL,SDL_SCANCODE_LSHIFT,SDL_SCANCODE_LALT};
    for(unsigned i=0;i<3;++i)if(mask&(1u<<i)){
      _buttonModifiers[button.actionID].push_back(modifiers[i]);[self sendKey:modifiers[i] down:YES];
    }
  }
  _buttonKeys[button.actionID]=scan;[self sendKey:scan down:YES];
  // Menus and subsequent command/ability/item targets use a left tap.
  // Immediate-use actions still receive the same key down/up events.
  self.commandMode=([button.actionID isEqual:@"move"]||[button.actionID isEqual:@"build"])?NO:commandModeAfterAction(self.commandMode,a->ident,a->group);[self setNeedsLayout];
}
- (void)actionUp:(RFActionButton*)button {
  if([button.actionID isEqual:_assignmentButton]){[self chordEdges:_groupChord.finish()];return;}
  [self releaseActionKey:button.actionID];}
- (void)releaseActionKey:(NSString*)ident {
  auto it=_buttonKeys.find(ident);if(it!=_buttonKeys.end()){[self sendKey:it->second down:NO];_buttonKeys.erase(it);}
  auto chord=_buttonModifiers.find(ident);
  if(chord!=_buttonModifiers.end()){
    for(auto i=chord->second.rbegin();i!=chord->second.rend();++i)[self sendKey:*i down:NO];
    _buttonModifiers.erase(chord);
  }
}
- (void)closeCommandPopup {
  if(self.heroDock)[self setNeedsLayout];
  [self.heroDock removeFromSuperview];self.heroDock=nil;
  refrozen::ios::popup::dismiss();[self.commandPopup removeFromSuperview];self.commandPopup=nil;
}
- (void)updateControlGroups {
  const uint16_t mask=self.gameplayVisible?groups::current(SDL_GetTicks()):0;
  if(self.selectedGroups!=mask){self.selectedGroups=mask;[self setNeedsLayout];}
}
// Gameplay content stays below utility controls. Raising it to the front on
// each display tick fights layoutSubviews, which raises the utilities again;
// that sibling-order oscillation invalidates and redraws the entire overlay.
- (void)orderGameplayOverlay:(UIView*)view {
  if(view.superview!=self||self.gear.superview!=self)return;
  NSArray<UIView*>* siblings=self.subviews;
  if([siblings indexOfObjectIdenticalTo:view]>[siblings indexOfObjectIdenticalTo:self.gear])
    [self insertSubview:view belowSubview:self.gear];
}
- (void)updateCommandPopup {
  // One transition tick still clears commands, target hints and movement.
  // While invisible, leave the native gesture recognizer/lifecycle timer alive
  // without repeating display work. Re-enter this body on the first visible
  // tick, including after menu, settings or layout editing changes.
  const BOOL enabled=self.gameplayVisible&&!self.hidden&&!self.editingLayout&&!self.panel&&
    UIApplication.sharedApplication.applicationState==UIApplicationStateActive&&
    !self.window.rootViewController.presentedViewController;
  refrozen::ios::popup::setEnabled(enabled);
  if(!enabled&&_popupDisplaySuspended)return;
  _popupDisplaySuspended=!enabled;
  auto reserved=[self reservedControlRects];
  bool changed=reserved.size()!=_reservedControls.size();
  for(size_t i=0;!changed&&i<reserved.size();++i){const auto a=reserved[i],b=_reservedControls[i];changed=std::abs(a.x-b.x)>.25||std::abs(a.y-b.y)>.25||std::abs(a.w-b.w)>.25||std::abs(a.h-b.h)>.25;}
  if(changed){_reservedControls=std::move(reserved);[self setNeedsLayout];[self layoutIfNeeded];}
  [self updateControlGroups];
  if(std::abs(hud::mapAspect.load()-_lastMapAspect)>.0001)[self layoutMinimap];
  // Collapsing fixed shortcuts must not disable the selected unit command grid.
  [self updateInventoryActions:enabled];
  [self updateHeroMovement];
  const BOOL targeting=popup::teleportArmed();
  if(self.teleportTargeting!=targeting){self.teleportTargeting=targeting;[self setNeedsLayout];}
  // Hardware suppresses virtual UI only: direct finger inventory still works.
  BOOL smartSkillsVisible=!self.collapsed&&(!self.preferences[@"groups"][@"3"]||[self groupVisible:3]);
  auto selectedHero=enabled&&!targeting?popup::latestHero():nullptr;
  auto hero=[self shortcutsVisible]&&smartSkillsVisible?selectedHero:nullptr;
  if(hero&&!popup::heroSlots(hero->state).empty()){
    if(!self.heroDock){self.heroDock=[RFHeroSkillDock new];self.heroDock.sdlID=self.sdlID;__weak RFControls* owner=self;self.heroDock.beginSkill=^{[owner suspendHeroMovement];};[self addSubview:self.heroDock];[self setNeedsLayout];}
    self.heroDock.frame=self.bounds;self.heroDock.alpha=[self.preferences[@"opacity"] doubleValue];
    if(!_skillPositions){
      NSMutableArray<NSValue*>* positions=[NSMutableArray arrayWithCapacity:SkillLayoutIDs().count];
      for(NSString* ident in SkillLayoutIDs())[positions addObject:[NSValue valueWithCGRect:self.buttons[ident].frame]];
      _skillPositions=positions;
    }
    self.heroDock.holdForAutocast=skillgestures::holdForAutocast(self.preferences);
    self.heroDock.positions=_skillPositions;self.heroDock.english=[[self text:@"技能"] isEqual:@"Skills"];
    auto p=recomp::gfx::LastPresentation();
    if(p.out_w>0&&p.out_h>0&&self.gameView){
      auto point=[&](popup::Point source){auto display=hud::current().display(source);CGPoint local=CGPointMake((p.rect.left+display.x*(p.rect.right-p.rect.left))*self.gameView.bounds.size.width/p.out_w,(p.rect.top+display.y*(p.rect.bottom-p.rect.top))*self.gameView.bounds.size.height/p.out_h);return [self.gameView convertPoint:local toView:self];};
      CGPoint a=point({hero->world.left,hero->world.top}),b=point({hero->world.right,hero->world.bottom});
      [self.heroDock showSnapshot:hero safe:[self safeRect] world:CGRectMake(a.x,a.y,b.x-a.x,b.y-a.y) accent:[self accent] surface:[self surface]];
      NSArray* skillIDs=SkillLayoutIDs();
      for(NSUInteger i=0;i<self.heroDock.buttons.count;++i){RFHeroSkillButton* skill=self.heroDock.buttons[i];skill.hidden=i<skillIDs.count&&[self.preferences[@"hiddenIcons"][skillIDs[i]] boolValue];if(skill.hidden)[skill cancel];}
      [self orderGameplayOverlay:self.heroDock];
    }
  }else{if(self.heroDock)[self setNeedsLayout];[self.heroDock removeFromSuperview];self.heroDock=nil;}
  for(NSString* key in SkillLayoutIDs())if(hero)self.buttons[key].hidden=YES;
  const bool overhead=popup::overheadVisible([self.preferences[@"popupEnabled"] boolValue],
    [self.preferences[@"hideHUD"] boolValue],[self.preferences[@"popupWithHUD"] boolValue]);
  auto frame=enabled&&overhead&&!targeting&&[self shortcutsVisible]&&!selectedHero?refrozen::ios::popup::latest():nullptr;
  if(std::getenv("REFROZEN_POPUP_DIAGNOSTIC")){
    static unsigned lastState=~0u,reports=0;
    const unsigned state=(enabled?1:0)|(frame?2:0)|(self.gameplayVisible?4:0)|(self.hidden?8:0)|
      (self.collapsed?16:0)|(self.editingLayout?32:0)|(self.panel?64:0)|(GCKeyboard.coalescedKeyboard?128:0)|
      (unsigned(UIApplication.sharedApplication.applicationState)<<8)|
      (self.window.rootViewController.presentedViewController?1024:0);
    if(state!=lastState&&reports++<32){lastState=state;std::fprintf(stderr,"ios-command-overlay: state=%u enabled=%u snapshot=%u\n",state,enabled?1u:0u,frame?frame->id:0);}
  }
  const uint64_t now=uint64_t(NSProcessInfo.processInfo.systemUptime*1000);
  if(frame&&!_popupIdle.visible(frame->activation,now,[self.preferences[@"popupAutoHide"] boolValue],self.commandPopup.touching))frame=nullptr;
  if(!frame){[self.commandPopup removeFromSuperview];self.commandPopup=nil;return;}
  auto p=recomp::gfx::LastPresentation();if(p.out_w<=0||p.out_h<=0||!self.gameView)return;
  // Source normalized coordinates -> presentation rectangle -> UIKit. This
  // handles Retina density, black bars and the native view's origin separately.
  auto displayAnchor=hud::current().display(frame->anchor);
  CGPoint local=CGPointMake((p.rect.left+displayAnchor.x*(p.rect.right-p.rect.left))*self.gameView.bounds.size.width/p.out_w,
    (p.rect.top+displayAnchor.y*(p.rect.bottom-p.rect.top))*self.gameView.bounds.size.height/p.out_h);
  CGPoint anchor=[self.gameView convertPoint:local toView:self];
  CGRect safe=[self safeRect];safe.size.height=MIN(safe.size.height,self.bounds.size.height*.74-safe.origin.y);
  if(!self.commandPopup){self.commandPopup=[[RFCommandPopup alloc]init];self.commandPopup.sdlID=self.sdlID;__weak RFControls* weakSelf=self;self.commandPopup.close=^{[weakSelf closeCommandPopup];};self.commandPopup.activity=^{RFControls* owner=weakSelf;if(owner)owner->_popupIdle.interact(uint64_t(NSProcessInfo.processInfo.systemUptime*1000));};[self addSubview:self.commandPopup];}
  self.commandPopup.holdForAutocast=skillgestures::holdForAutocast(self.preferences);
  self.commandPopup.english=[[self text:@"技能"] isEqual:@"Skills"];
  safe.size.height=MAX(0,CGRectGetMaxY(safe)-MAX(safe.origin.y,[self utilityTop]));safe.origin.y=MAX(safe.origin.y,[self utilityTop]);
  [self.commandPopup showSnapshot:frame anchor:anchor safe:safe accent:[self accent] avoid:_reservedControls];
  RFApplyTouchChrome(self.commandPopup,[self race]);self.commandPopup.layer.borderWidth=0;
  [self orderGameplayOverlay:self.commandPopup];
}
#include "InventoryActionsPanel.inc"
- (void)releaseInputs {
  [self dismissInventoryActions];[self.inventoryTargetHint removeFromSuperview];self.inventoryTargetHint=nil;self.inventoryHintAction=0;
  popup::cancelTeleport();self.teleportTargeting=NO;
  [self.editPreview removeFromSuperview];self.editPreview=nil;self.palette.layer.borderWidth=2;
  SetCameraFollowAvailable(false);
  SetCameraFollowManual(FollowManual::Pan,false);
  refrozen::ios::popup::setEnabled(false);
  [self.heroDock removeFromSuperview];self.heroDock=nil;
  [self.commandPopup removeFromSuperview];self.commandPopup=nil;
  _heroMovement.cancel();_stickRouting=_stickHero=false;
  SetCameraStick(0,0);[(RFJoystickButton*)self.buttons[@"joystick"] resetStick];
  self.controlMode=NO;self.healthMode=NO;
  [self chordEdges:_groupChord.cancel()];
  self.gameGesture.enabled=NO;self.gameGesture.enabled=YES;
  while(!_buttonKeys.empty())[self releaseActionKey:_buttonKeys.begin()->first];
  auto mouse=_heldMouse;for(auto b:mouse)[self mouse:b down:NO tap:NO];auto keys=_keys.keys();for(int k:keys)while(_keys.held(k))[self sendKey:static_cast<SDL_Scancode>(k) down:NO];
  _buttonKeys.clear();self.assigningGroup=NO;self.queueMode=NO;[self setNeedsLayout];
}
- (void)resign:(NSNotification*)note {[self releaseInputs];_performanceStats.reset();_performanceTime=0;}
- (void)syncPortraits {
  for(unsigned i=0;i<portraits::count;++i){
    NSArray* value=self.preferences[@"positions"][PortraitID(i)];
    portraits::setTarget(i,value?std::optional(popup::Point{[value[0] doubleValue],[value[1] doubleValue]}):std::nullopt);
  }
}
- (void)save {[self syncPortraits];self.collapsed=[self.preferences[@"hideControls"] boolValue];recomp::hle::SetMouseInvertY([self.preferences[@"invertMouseY"] boolValue]);recomp::hle::SetMouseSpeed(cameragestures::speed(self.preferences,@"mousePointerSpeed"));hud::sidebarRequested.store([self.preferences[@"sidebarHUD"] boolValue]);hud::requested.store([self.preferences[@"hideHUD"] boolValue]||hud::sidebarRequested.load());[NSUserDefaults.standardUserDefaults setObject:self.preferences forKey:kPreferences];[self setNeedsLayout];}
- (void)toggleCollapse {if(self.editingLayout)return;[self releaseInputs];self.preferences[@"hideControls"]=@(!self.collapsed);[self save];[self.panel removeFromSuperview];self.panel=nil;self.editingLayout=NO;[self setNeedsLayout];}
- (void)toggleSettings {if(self.editingLayout)return;[self releaseInputs];if(self.panel){[self.panel removeFromSuperview];self.panel=nil;}else{self.editingLayout=NO;self.settingsPage=7;self.settingsOffsets[@7]=@0;[self buildSettings];}[self setNeedsLayout];}
- (void)finishEdit {[self releaseInputs];self.editingLayout=NO;[self.palette removeFromSuperview];self.palette=nil;[self save];[self setNeedsLayout];}
- (void)editVisibility:(UITapGestureRecognizer*)tap {
  if(!self.editingLayout||tap.state!=UIGestureRecognizerStateRecognized)return;
  RFActionButton* button=(RFActionButton*)tap.view;
  [self setControl:button.actionID visible:NO];
}
- (void)editDrag:(UIPanGestureRecognizer*)pan {
  if(!self.editingLayout)return;
  RFActionButton* b=(RFActionButton*)pan.view;
  UIView* target=[b.actionID isEqual:@"palette"]?self.palette:b;
  if(pan.state==UIGestureRecognizerStateBegan)
    objc_setAssociatedObject(pan,@selector(editDrag:),self.preferences[@"positions"][b.actionID]?:NSNull.null,OBJC_ASSOCIATION_RETAIN_NONATOMIC);
  if(pan.state==UIGestureRecognizerStateCancelled||pan.state==UIGestureRecognizerStateFailed){
    id previous=objc_getAssociatedObject(pan,@selector(editDrag:));
    if(previous&&previous!=NSNull.null)self.preferences[@"positions"][b.actionID]=previous;
    else [self.preferences[@"positions"] removeObjectForKey:b.actionID];
    self.palette.layer.borderWidth=2;[self setNeedsLayout];return;
  }
  CGRect r=[self safeRect];CGPoint translation=[pan translationInView:self];
  RFPoint p=b->layoutDrag.position({target.center.x,target.center.y},{translation.x,translation.y},pan.state==UIGestureRecognizerStateBegan);
  BOOL remove=HideableID(b.actionID)&&!self.palette.hidden&&CGRectContainsPoint(self.palette.frame,CGPointMake(p.x,p.y));
  self.palette.layer.borderWidth=remove?4:2;
  if(pan.state==UIGestureRecognizerStateEnded&&remove){
    [self setControl:b.actionID visible:NO];self.palette.layer.borderWidth=2;return;
  }
  RFPoint n=normalize({p.x,p.y},{r.origin.x,r.origin.y,r.size.width,r.size.height});
  if([self.preferences[@"left"] boolValue])n.x=1-n.x;
  self.preferences[@"positions"][b.actionID]=@[@(n.x),@(n.y)];[self setNeedsLayout];
  if(pan.state==UIGestureRecognizerStateEnded)[self save];
}
- (void)paletteDrag:(UILongPressGestureRecognizer*)pan {
  if(!self.editingLayout||self.palette.hidden)return;
  RFActionButton* source=(RFActionButton*)pan.view;
  if(!HideableID(source.actionID))return;
  CGPoint point=[pan locationInView:self];
  if(pan.state==UIGestureRecognizerStateBegan){
    [self.editPreview removeFromSuperview];
    RFActionButton* preview=[RFActionButton buttonWithType:UIButtonTypeCustom];preview.actionID=source.actionID;
    preview.accessibilityIdentifier=@"rf.touch.palette.preview";preview.userInteractionEnabled=NO;
    [self style:preview];preview.frame=CGRectMake(0,0,64,64);
    [preview setTitle:[source titleForState:UIControlStateNormal] forState:UIControlStateNormal];
    [self emblem:preview symbol:[self symbolFor:source.actionID]];
    self.editPreview=preview;[self addSubview:preview];
  }
  self.editPreview.center=point;[self bringSubviewToFront:self.editPreview];
  if(pan.state==UIGestureRecognizerStateEnded){
    CGRect safe=[self safeRect];
    if(!CGRectContainsPoint(self.palette.frame,point)&&CGRectContainsPoint(safe,point)){
      RFPoint n=normalize({point.x,point.y},{safe.origin.x,safe.origin.y,safe.size.width,safe.size.height});
      if([self.preferences[@"left"] boolValue])n.x=1-n.x;
      self.preferences[@"positions"][source.actionID]=@[@(n.x),@(n.y)];
      [self setControl:source.actionID visible:YES];self.editingActionID=source.actionID;
    }
  }
  if(pan.state==UIGestureRecognizerStateEnded||pan.state==UIGestureRecognizerStateCancelled||pan.state==UIGestureRecognizerStateFailed){
    [self.editPreview removeFromSuperview];self.editPreview=nil;
  }
}
- (UILabel*)label:(NSString*)text y:(CGFloat)y height:(CGFloat)height {
  UILabel* l=[[UILabel alloc]initWithFrame:CGRectMake(4,y,360,height)];l.text=[self text:text];l.textColor=RFSettingsText();l.font=[UIFont systemFontOfSize:17 weight:UIFontWeightMedium];l.numberOfLines=0;[self addSettingView:l];return l;
}
- (UIButton*)settingButton:(NSString*)text y:(CGFloat)y action:(SEL)selector {
  UIButton* b=[[RFSettingsButton alloc]init];[self styleSettingButton:b];b.frame=CGRectMake(4,y,360,44);[b setTitle:[self text:text] forState:UIControlStateNormal];[b addTarget:self action:selector forControlEvents:UIControlEventTouchUpInside];[self addSettingView:b];return b;
}
- (void)styleSettingButton:(UIButton*)button {
  [button setBackgroundImage:nil forState:UIControlStateNormal];
  if([button isKindOfClass:RFSettingsButton.class])((RFSettingsButton*)button).settingsRace=[self race];
  button.titleLabel.font=[UIFont systemFontOfSize:17 weight:UIFontWeightSemibold];
  button.titleLabel.numberOfLines=0;button.titleLabel.adjustsFontSizeToFitWidth=NO;
  button.contentEdgeInsets=UIEdgeInsetsMake(12,14,12,14);
  button.titleLabel.textAlignment=NSTextAlignmentCenter;
  for(NSNumber* state in @[@(UIControlStateNormal),@(UIControlStateSelected),@(UIControlStateHighlighted)])
    [button setTitleColor:RFSettingsText() forState:state.unsignedIntegerValue];
  [button setTitleColor:[RFSettingsText() colorWithAlphaComponent:.6] forState:UIControlStateDisabled];
}
- (void)selectSettingButton:(UIButton*)button {
  button.selected=YES;
}
- (void)toggleCameraFollow {
  // Publish intent separately from execution permission: settings suspend the
  // pump, and an empty selection waits for a target instead of disabling UI.
  SetCameraFollowAvailable(self.gameplayVisible&&!self.panel&&UIApplication.sharedApplication.applicationState==UIApplicationStateActive);
  if(!self.panel&&cameraFollowEnabled.load()&&cameraFollowExploring.load()){ResumeCameraFollow();[self setNeedsLayout];return;}
  self.preferences[@"cameraFollow"]=@(!cameraFollowEnabled.load());
  SetCameraFollowEnabled([self.preferences[@"cameraFollow"] boolValue]);[self save];
  if(self.panel){SetCameraFollowAvailable(false);[self buildSettings];}
  [self setNeedsLayout];
}
- (void)cameraFollowModeChanged:(UISegmentedControl*)sender {
  int mode=sender.selectedSegmentIndex==1?1:0;
  self.preferences[@"cameraFollowMode"]=@(mode);cameraFollowMode.store(mode?FollowMode::Buffered:FollowMode::Absolute);
  [self save];[self buildSettings];
}
- (void)cameraFollowBufferChanged:(UISlider*)sender {
  int ms=std::isfinite(sender.value)?int(std::clamp(sender.value,60.f,300.f)):120;
  self.preferences[@"cameraFollowBuffer"]=@(ms);cameraFollowHalfLifeMs.store(ms);[self save];
}
- (void)toggleEnhancedGroups:(RFSettingsToggle*)sender {
  NSUserDefaults* defaults=[NSUserDefaults standardUserDefaults];
  BOOL enabled=![defaults boolForKey:@"NukeWarEnhancedGroups"];
  [defaults setBool:enabled forKey:@"NukeWarEnhancedGroups"];
  sender.indicator.on=enabled;
  sender.accessibilityValue=enabled?@"1":@"0";
}
- (void)runtimeOption:(RFSettingsToggle*)sender {
  if(sender.tag<0||sender.tag>9)return;
  [self releaseInputs];NSArray* keys=@[@"showPerformance",@"hideControls",@"invertMouseY",@"showWithHardware",@"popupAutoHide",@"hideHUD",@"heroMovement",@"popupEnabled",@"popupWithHUD",@"sidebarHUD"];
  BOOL enabled=![self.preferences[keys[sender.tag]] boolValue];
  if(enabled&&sender.tag==5)self.preferences[@"sidebarHUD"]=@NO;
  if(enabled&&sender.tag==9)self.preferences[@"hideHUD"]=@NO;
  self.preferences[keys[sender.tag]]=@(enabled);sender.indicator.on=enabled;sender.accessibilityValue=enabled?@"1":@"0";[self save];
  std::fprintf(stderr,"ios-settings: %s=%d collapsed=%d\n",[keys[sender.tag] UTF8String],enabled,self.collapsed);
  _performanceStats.reset();_performanceTime=0;[self updatePerformance];
  if(sender.tag==5||sender.tag==9)[self buildSettings];
}
- (void)updatePerformance {
  BOOL enabled=[self.preferences[@"showPerformance"] boolValue]&&self.gameplayVisible&&!self.panel&&UIApplication.sharedApplication.applicationState==UIApplicationStateActive;
  UILabel* label=self.performanceLabel;
  if(label.superview!=self.window&&self.window)[self.window addSubview:label];
  label.hidden=!enabled;
  if(enabled&&self.window.subviews.lastObject!=label)[self.window bringSubviewToFront:label];
  if(!enabled){_performanceStats.reset();_performanceTime=0;return;}
  CGRect safe=[self safeRect];label.frame=CGRectMake(CGRectGetMinX(safe)+8,CGRectGetMinY(safe)+80,std::min(360.,double(safe.size.width)-16),28);
  double now=NSProcessInfo.processInfo.systemUptime;
  if(_performanceTime&&now-_performanceTime<1)return;
  _performanceTime=now;auto usage=ReadProcessUsage();
  auto sample=usage.cpuValid?_performanceStats.sample(now,recomp::hle::PresentedFrameCount(),usage.cpuSeconds,int(NSProcessInfo.processInfo.activeProcessorCount)):PerformanceSample{};
  if(!usage.cpuValid)_performanceStats.reset();
  NSMutableArray* values=[NSMutableArray array];
  auto visible=[&](NSString* key){id v=self.preferences[key];return !v||[v boolValue];};
  if(visible(@"metricFPS"))[values addObject:sample.valid?[NSString stringWithFormat:@"FPS %.1f",sample.fps]:@"FPS —"];
  if(visible(@"metricCPU"))[values addObject:sample.valid?[NSString stringWithFormat:@"CPU %.0f%%",sample.cpuPercent]:@"CPU —"];
  if(visible(@"metricRAM"))[values addObject:usage.memoryValid?[NSString stringWithFormat:@"RAM %.0f MiB",double(usage.footprint)/(1024*1024)]:@"RAM —"];
  label.text=[values componentsJoinedByString:@"   "];
  label.accessibilityValue=label.text;
  label.accessibilityHint=[self.preferences[@"language"] isEqual:@"en"]?@"CPU: app share of total device capacity; RAM: physical footprint":@"CPU：本应用占整机总处理能力；RAM：实际物理内存占用";
}
#include "GraphicsSettingsPanel.inc"
#include "SettingsPanel.inc"
#include "GameCheatPanel.inc"
#include "ControlsHelpPanel.inc"
// Native composition stays outside guest keyboard shortcuts. Only committed
// characters enter the game owner's message queue; Cancel closes chat unsent.
- (void)inputText {[self presentTextInput:NO];}
- (void)presentTextInput:(BOOL)chat {
  [self releaseInputs];[self.panel removeFromSuperview];self.panel=nil;
  UIViewController* controller=self.window.rootViewController;
  if(!controller||controller.presentedViewController||!SDL_GetWindowFromID(self.sdlID))return;
  if(chat){
    [self sendKey:SDL_SCANCODE_RETURN down:YES];[self sendKey:SDL_SCANCODE_RETURN down:NO];
  }
  BOOL chinese=![self.preferences[@"language"] isEqual:@"en"];
  UIAlertController* prompt=[UIAlertController alertControllerWithTitle:chat?(chinese?@"游戏输入框":@"Game chat"):(chinese?@"输入到游戏":@"Type into game") message:chat?(chinese?@"输入后点发送；取消不会发送文字。":@"Tap Send to enter text into game chat. Cancel sends nothing."):(chinese?@"先轻点游戏中的文字输入框，再使用此入口。确认后追加文字；不会自动按回车。":@"Focus the game's text field first. Confirm to append text; Return is not sent.") preferredStyle:UIAlertControllerStyleAlert];
  prompt.view.accessibilityIdentifier=chat?@"rf.touch.chat.prompt":@"rf.touch.text.prompt";
  [prompt addTextFieldWithConfigurationHandler:^(UITextField* field){
    field.accessibilityIdentifier=@"rf.touch.text.field";field.placeholder=chat?(chinese?@"聊天内容":@"Chat message"):(chinese?@"存档名或文字":@"Save name or text");
    [field addTarget:self action:@selector(validateTextInput:) forControlEvents:UIControlEventEditingChanged];
    field.autocorrectionType=UITextAutocorrectionTypeNo;field.autocapitalizationType=UITextAutocapitalizationTypeNone;
  }];
  __weak RFControls* weakSelf=self;
  [prompt addAction:[UIAlertAction actionWithTitle:chinese?@"取消":@"Cancel" style:UIAlertActionStyleCancel handler:^(__unused UIAlertAction* action){
    RFControls* owner=weakSelf;if(chat&&owner){[owner sendKey:SDL_SCANCODE_ESCAPE down:YES];[owner sendKey:SDL_SCANCODE_ESCAPE down:NO];}
  }]];
  __weak UITextField* textField=prompt.textFields.firstObject;
  [prompt addAction:[UIAlertAction actionWithTitle:chat?(chinese?@"发送":@"Send"):(chinese?@"输入":@"Insert") style:UIAlertActionStyleDefault handler:^(__unused UIAlertAction* action){
    RFControls* owner=weakSelf;if(!owner||!SDL_GetWindowFromID(owner.sdlID))return;
    NSData* data=chat?RFEncodeTouchChatText(textField.text,recomp::GuestAcp()):RFEncodeTouchText(textField.text,recomp::GuestAcp());
    if(!data)return; // Also revalidate at commit, independently of UI state.
    const auto* bytes=static_cast<const uint8_t*>(data.bytes);
    for(NSUInteger i=0;i<data.length;i++)if(!recomp::hle::PushNativeTextByte(owner.sdlID,bytes[i])){
      std::fprintf(stderr,"ios-text: event queue rejected byte %lu/%lu; do not replay automatically\n",(unsigned long)i,(unsigned long)data.length);
      if(chat){[owner sendKey:SDL_SCANCODE_ESCAPE down:YES];[owner sendKey:SDL_SCANCODE_ESCAPE down:NO];}return;
    }
    if(chat){[owner sendKey:SDL_SCANCODE_RETURN down:YES];[owner sendKey:SDL_SCANCODE_RETURN down:NO];}
  }]];
  if(!chat)[prompt addAction:[UIAlertAction actionWithTitle:chinese?@"退格一次":@"Backspace" style:UIAlertActionStyleDefault handler:^(__unused UIAlertAction* action){
    RFControls* owner=weakSelf;if(!owner||!SDL_GetWindowFromID(owner.sdlID))return;
    [owner backspaceText];
  }]];
  prompt.actions[1].enabled=NO;
  [controller presentViewController:prompt animated:YES completion:^{[prompt.textFields.firstObject becomeFirstResponder];}];[self setNeedsLayout];
}
- (void)backspaceText {
  // Match a physical Backspace; WM_CHAR(8) alone does not edit Warcraft fields.
  [self sendKey:SDL_SCANCODE_BACKSPACE down:YES];
  [self sendKey:SDL_SCANCODE_BACKSPACE down:NO];
}
- (void)validateTextInput:(UITextField*)field {
  UIViewController* presented=self.window.rootViewController.presentedViewController;
  if(![presented isKindOfClass:UIAlertController.class])return;
  UIAlertController* prompt=(UIAlertController*)presented;
  if(![prompt.textFields containsObject:field]||prompt.actions.count<2)return;
  BOOL chat=[prompt.view.accessibilityIdentifier isEqual:@"rf.touch.chat.prompt"];
  BOOL valid=(chat?RFEncodeTouchChatText(field.text,recomp::GuestAcp()):RFEncodeTouchText(field.text,recomp::GuestAcp()))!=nil;
  prompt.actions[1].enabled=valid;
  BOOL chinese=![self.preferences[@"language"] isEqual:@"en"];
  if(chat){
    prompt.message=valid?(chinese?@"输入后点发送；取消不会发送文字。":@"Tap Send to enter text into game chat. Cancel sends nothing."):(chinese?@"最多127字节（中文通常最多63字），不支持表情。":@"Up to 127 game-encoded bytes; emoji are unavailable.");return;
  }
  prompt.message=valid?(chinese?@"确认后追加文字；不会自动按回车。":@"Confirm to append text; Return is not sent."):(chinese?@"先轻点游戏文字框。请输入1–128个当前游戏编码支持的字符；不支持表情和控制字符。":@"Focus the game field first. Enter 1–128 characters supported by the game; no emoji or control characters.");
}
- (void)slider:(UISlider*)slider {
  NSArray* keys=@[@"scale",@"opacity",@"joystickScale"];
  if(slider.tag<1||slider.tag>(NSInteger)keys.count)return;
  self.preferences[keys[slider.tag-1]]=@(slider.value);[self save];[self setNeedsLayout];
}
- (void)leftHand:(UIButton*)sender {self.preferences[@"left"]=@(![self.preferences[@"left"] boolValue]);[self save];[self buildSettings];}
- (void)quickGroup:(UIButton*)sender {
  if(self.editingLayout)return;[self releaseInputs];BOOL show=![self groupVisible:(int)sender.tag];
  for(int group=2;group<=4;group++)self.preferences[@"groups"][@(group).stringValue]=@(show&&group==sender.tag);
  [self save];[self setNeedsLayout];
}
- (void)toggleTabVisibility:(RFSettingsToggle*)sender {
  if(sender.tag<0||sender.tag>=3)return;NSString* ident=@(tabActions[sender.tag].ident);
  BOOL visible=[self.preferences[@"hiddenIcons"][ident] boolValue];[self setControl:ident visible:visible];
  sender.indicator.on=visible;sender.accessibilityValue=visible?@"1":@"0";
}
- (void)toggleGroup:(UIButton*)sender {self.preferences[@"groups"][@(sender.tag).stringValue]=@(![self groupVisible:(int)sender.tag]);[self save];[self buildSettings];}
- (void)startEdit {[self releaseInputs];[self.panel removeFromSuperview];self.panel=nil;self.preferences[@"hideControls"]=@NO;[self save];self.editingLayout=YES;self.editingActionID=@"attack";[self buildPalette];[self setNeedsLayout];}
- (void)chooseEditButton {
  if(!self.editingLayout)return;
  if(!self.palette)[self buildPalette];else self.palette.hidden=!self.palette.hidden;
  [self setNeedsLayout];
}
- (void)setControl:(NSString*)ident visible:(BOOL)visible {
  if(TabActionFor(ident)){self.preferences[@"hiddenIcons"][ident]=@(!visible);[self save];return;}
  const Action* action=ActionFor(ident);if(!action)return;
  if(visible&&![self groupVisible:action->group]){
    // Adding one item from a disabled group must not expose its neighbors.
    for(const auto& a:actions)if(a.group==action->group)self.preferences[@"hiddenIcons"][@(a.ident)]=@YES;
    self.preferences[@"groups"][@(action->group).stringValue]=@YES;
  }
  self.preferences[@"hiddenIcons"][ident]=@(!visible);[self save];[self setNeedsLayout];
}
- (NSString*)symbolFor:(NSString*)ident {
  NSDictionary* symbols=@{@"follow":@"viewfinder",@"select":@"hand.point.up.left.fill",@"command":@"location.fill",@"attack":@"scope",@"stop":@"stop.fill",@"hold":@"shield.fill",@"patrol":@"arrow.triangle.2.circlepath",@"hero":@"crown.fill",@"base":@"house.fill",@"townportal":@"arrow.uturn.backward.circle.fill",@"teleport":@"sparkles",@"escape":@"xmark",@"menu":@"line.3.horizontal",@"ctrl":@"person.3.fill",@"shift":@"arrow.turn.down.right",@"control":@"control",@"move":@"figure.walk",@"build":@"hammer.fill",@"worker":@"person.fill.checkmark",@"hero2":@"crown.fill",@"hero3":@"crown.fill",@"subgroup":@"person.2.fill",@"townhall":@"building.2.fill",@"chat":@"bubble.left.fill",@"learn":@"plus.circle.fill",@"health":@"heart.fill",@"quests":@"scroll.fill",@"allies":@"person.2.wave.2.fill",@"joystick":@"move.3d",@"skillQ":@"bolt.fill",@"skillW":@"flame.fill",@"skillE":@"snowflake",@"skillR":@"sparkles"};
  if([ident isEqual:@"utility.group.2"])return @"person.3.fill";
  if([ident isEqual:@"utility.group.3"])return @"sparkles";
  if([ident isEqual:@"utility.group.4"])return @"bag.fill";
  if(CustomKeyID(ident))return @"keyboard";
  if([ident isEqual:@"group0"])return @"10.square.fill";
  if(symbols[ident])return symbols[ident];
  if([ident hasPrefix:@"group"])return [NSString stringWithFormat:@"%@.square.fill",[ident substringFromIndex:5]];
  return @"bag.fill";
}
- (void)buildPalette {
  [self.palette removeFromSuperview];self.palette=[[RFChromePanel alloc]init];self.palette.accessibilityIdentifier=@"rf.touch.palette";self.palette.layer.cornerRadius=12;self.palette.layer.borderWidth=2;
  RFActionButton* header=[RFActionButton buttonWithType:UIButtonTypeCustom];header.actionID=@"palette";header.tag=1;header.accessibilityIdentifier=@"rf.touch.palette.drag";header.titleLabel.font=[UIFont boldSystemFontOfSize:12];header.titleLabel.adjustsFontSizeToFitWidth=YES;
  UIPanGestureRecognizer* drag=[[UIPanGestureRecognizer alloc]initWithTarget:self action:@selector(editDrag:)];drag.delegate=self;[header addGestureRecognizer:drag];[self.palette addSubview:header];
  RFActionButton* close=[RFActionButton buttonWithType:UIButtonTypeCustom];close.actionID=@"utility.collapse";close.tag=2;close.accessibilityIdentifier=@"rf.touch.palette.close";[close setImage:[UIImage systemImageNamed:@"xmark"] forState:UIControlStateNormal];[close addTarget:self action:@selector(chooseEditButton) forControlEvents:UIControlEventTouchUpInside];[self.palette addSubview:close];
  self.paletteScroll=[[UIScrollView alloc]init];self.paletteScroll.accessibilityIdentifier=@"rf.touch.palette.scroll";[self.palette addSubview:self.paletteScroll];
  std::vector<Action> entries(std::begin(actions),std::end(actions));entries.insert(entries.end(),std::begin(tabActions),std::end(tabActions));
  for(const auto& a:entries){RFActionButton* b=[RFActionButton buttonWithType:UIButtonTypeCustom];b.actionID=@(a.ident);b.accessibilityIdentifier=[@"rf.touch.palette." stringByAppendingString:b.actionID];[self style:b];
    // A swipe fails this stationary hold and belongs to scrolling. Only a
    // recognized hold owns the icon until release (including outside the grid).
    UILongPressGestureRecognizer* drag=[[UILongPressGestureRecognizer alloc]initWithTarget:self action:@selector(paletteDrag:)];drag.minimumPressDuration=.35;drag.allowableMovement=10;drag.numberOfTouchesRequired=1;drag.cancelsTouchesInView=YES;drag.delegate=self;[b addGestureRecognizer:drag];
    [self.paletteScroll.panGestureRecognizer requireGestureRecognizerToFail:drag];
    [self.paletteScroll addSubview:b];}
  [self addSubview:self.palette];
}
- (void)layoutPalette:(CGRect)safe {
  if(!self.palette)return;self.palette.hidden=self.palette.hidden||!self.editingLayout;
  if(!self.editingLayout)return;
  // The centered lane avoids the default edge clusters, cancel and bottom row.
  CGFloat width=MIN(740.,MAX(300.,safe.size.width*.56)),height=MIN(340.,MAX(150.,safe.size.height*.46));
  width=MIN(width,safe.size.width);height=MIN(height,safe.size.height);
  [self placeView:self.palette ident:@"palette" defaultFrame:CGRectMake(CGRectGetMidX(safe)-width/2,CGRectGetMidY(safe)-height/2,width,height) safe:safe];
  self.palette.backgroundColor=UIColor.clearColor;RFApplyTouchChrome(self.palette,[self race]);self.palette.layer.borderColor=[self accent].CGColor;self.palette.layer.cornerRadius=12;
  UIButton* hint=[self.palette viewWithTag:1];hint.frame=CGRectMake(14,4,width-68,38);[hint setTitle:[self text:@"备选按键 · 拖动标题移动"] forState:UIControlStateNormal];[hint setTitleColor:[self accent] forState:UIControlStateNormal];
  UIButton* close=[self.palette viewWithTag:2];close.frame=CGRectMake(width-48,4,40,40);[close setImage:nil forState:UIControlStateNormal];[self emblem:close symbol:@"xmark"];
  UILabel* dropHint=[self.palette viewWithTag:3];if(!dropHint){dropHint=[UILabel new];dropHint.tag=3;dropHint.font=[UIFont systemFontOfSize:12 weight:UIFontWeightMedium];dropHint.textAlignment=NSTextAlignmentCenter;dropHint.adjustsFontSizeToFitWidth=YES;[self.palette addSubview:dropHint];}
  dropHint.text=[self text:@"上下滑动浏览 · 按住图标拖出添加"];dropHint.textColor=[self accent];dropHint.frame=CGRectMake(8,40,width-16,22);
  self.paletteScroll.frame=CGRectMake(8,66,width-16,height-74);
  int columns=MAX(3,(int)(self.paletteScroll.bounds.size.width/72.));CGFloat cell=self.paletteScroll.bounds.size.width/columns;
  int i=0;for(RFActionButton* b in self.paletteScroll.subviews){if(![b isKindOfClass:RFActionButton.class])continue;const Action* a=ActionFor(b.actionID);if(!a)a=TabActionFor(b.actionID);if(!a)continue;
    b.frame=CGRectMake((i%columns)*cell+7,(i/columns)*80+4,cell-14,68);i++;
    NSString* title=[self.buttons[b.actionID] titleForState:UIControlStateNormal]?:[self text:@(a->title)];[b setTitle:title forState:UIControlStateNormal];
    BOOL active=(TabActionFor(b.actionID)||[self groupVisible:a->group])&&![self.preferences[@"hiddenIcons"][b.actionID] boolValue];
    b.accessibilityValue=active?@"added":@"available";b.accessibilityLabel=[NSString stringWithFormat:@"%@ · %@",title,[self text:active?@"已添加":@"可添加"]];b.alpha=active?1:.65;
    [self emblem:b symbol:[self symbolFor:b.actionID]];b.layer.borderWidth=active?2:0;b.layer.borderColor=[self accent].CGColor;
    UILabel* badge=[b viewWithTag:2];if(!badge){badge=[[UILabel alloc]init];badge.tag=2;badge.font=[UIFont boldSystemFontOfSize:16];badge.userInteractionEnabled=NO;[b addSubview:badge];}badge.text=active?@"−":@"+";badge.textAlignment=NSTextAlignmentCenter;badge.layer.cornerRadius=7;badge.clipsToBounds=YES;badge.backgroundColor=[self surface];badge.layer.borderWidth=1;badge.layer.borderColor=[self accent].CGColor;badge.textColor=[self accent];badge.frame=CGRectMake(b.bounds.size.width-19,2,18,18);
  }
  self.paletteScroll.contentSize=CGSizeMake(self.paletteScroll.bounds.size.width,((i+columns-1)/columns)*80);
  // Keep the reserve tray accessible on narrow phones. These are editor-only
  // projections. Saved gameplay positions and drag-to-remove intent stay intact.
  if(!self.palette.hidden)for(UIView* control in self.subviews){
    if(![control isKindOfClass:UIButton.class]||control.hidden||!CGRectIntersectsRect(control.frame,self.palette.frame))continue;
    auto obstacles=_reservedControls;
    CGRect tray=self.palette.frame;obstacles.push_back({tray.origin.x,tray.origin.y,tray.size.width,tray.size.height});
    for(UIView* other in self.subviews)if(other!=control&&[other isKindOfClass:UIButton.class]&&!other.hidden){
      CGRect frame=other.frame;obstacles.push_back({frame.origin.x,frame.origin.y,frame.size.width,frame.size.height});
    }
    auto center=avoidReserved({control.center.x,control.center.y},{safe.origin.x,safe.origin.y,safe.size.width,safe.size.height},control.bounds.size.width,control.bounds.size.height,obstacles);
    if(center)control.center=CGPointMake(center->x,center->y);
    // On a short screen, the tray itself still exposes any shortcut that
    // has no free preview position. Closing the tray restores its preview.
    else if([control isKindOfClass:RFActionButton.class]&&HideableID(((RFActionButton*)control).actionID))control.hidden=YES;
  }
  [self bringSubviewToFront:self.palette];if(self.editPreview)[self bringSubviewToFront:self.editPreview];[self bringSubviewToFront:self.done];[self bringSubviewToFront:self.editPicker];
}
- (void)recommendedLayout {
  [self releaseInputs];[self.preferences[@"positions"] removeAllObjects];
  [self save];[self buildSettings];
}
- (void)resetSettings {[self releaseInputs];NSString* language=self.preferences[@"language"];self.preferences=[@{@"scale":@1,@"opacity":@1,@"left":@NO,@"positions":[NSMutableDictionary dictionary],@"bindings":[NSMutableDictionary dictionary],@"groups":[NSMutableDictionary dictionary],@"hiddenIcons":[NSMutableDictionary dictionary]} mutableCopy];if(language)self.preferences[@"language"]=language;[self validatePreferences];[self save];[self buildSettings];}
#include "CustomKeyPanel.inc"
- (void)bind:(UIButton*)sender {NSString* binding=[sender titleForState:UIControlStateNormal];if(Scan(binding)==SDL_SCANCODE_UNKNOWN)return;self.preferences[@"bindings"][sender.accessibilityValue]=binding;[self save];[self buildSettings];}
- (void)dealloc { [NSNotificationCenter.defaultCenter removeObserver:self]; }
@end
namespace {
NSMutableDictionary<NSNumber*,RFControls*>* overlays;
NSTimer* installTimer;
bool installed=false;
BOOL previousIdleTimerDisabled=NO;
id activeDisplayObserver=nil,inactiveDisplayObserver=nil;
void UpdateDisplayWake(){
  if(!NSThread.isMainThread)return;
  UIApplication* app=UIApplication.sharedApplication;
  bool awake=keepDisplayAwake(installed,app.applicationState==UIApplicationStateActive);
  static int lastLimit=-1;
  int limit=int([NSUserDefaults.standardUserDefaults integerForKey:@"NukeWar.TargetFPS"]);
  if(limit!=30&&limit!=60&&limit!=120)limit=thermalFrameLimit(long(NSProcessInfo.processInfo.thermalState));
  if(limit!=lastLimit){
    recomp::hle::SetPresentationMaxFPS(limit);lastLimit=limit;
    std::fprintf(stderr,"ios-display: thermal=%ld render-cap=%d policy=system\n",long(NSProcessInfo.processInfo.thermalState),limit);
  }
  // Sample without changing the user's brightness. UIKit screenshots do not
  // include backlight/thermal dimming, so retain both values for diagnosis.
  static DisplaySampleClock sampleClock; double now=NSProcessInfo.processInfo.systemUptime;
  if(sampleClock.take(now)){
    std::fprintf(stderr,"ios-display-sample: epoch_ms=%.3f uptime=%.3f active=%d idle=%d brightness=%.4f thermal=%ld low-power=%d\n",NSDate.date.timeIntervalSince1970*1000.,now,app.applicationState==UIApplicationStateActive,app.idleTimerDisabled,double(UIScreen.mainScreen.brightness),long(NSProcessInfo.processInfo.thermalState),NSProcessInfo.processInfo.lowPowerModeEnabled);
  }

  if(app.idleTimerDisabled!=awake){app.idleTimerDisabled=awake;std::fprintf(stderr,"ios-display: idle-disabled=%d active=%d brightness=%.3f\n",awake,app.applicationState==UIApplicationStateActive,double(UIScreen.mainScreen.brightness));}
}
// Guest hook supplies copied ACP bytes only; UIKit never dereferences guest fields.
void ShowGameText(uint64_t token,const std::string& value,size_t limit){
  const auto codepage=recomp::GuestAcp();
  CFStringEncoding cf=CFStringConvertWindowsCodepageToEncoding(codepage);
  NSString* initial=cf==kCFStringEncodingInvalidId?nil:[[NSString alloc]initWithBytes:value.data() length:value.size() encoding:CFStringConvertEncodingToNSStringEncoding(cf)];
  dispatch_async(dispatch_get_main_queue(),^{
    SDL_Window* sdl=SDL_GetKeyboardFocus();
    RFControls* owner=sdl?overlays[@(SDL_GetWindowID(sdl))]:nil;
    UIViewController* controller=owner.window.rootViewController;
    if(!initial||!owner||!controller||controller.presentedViewController||GCKeyboard.coalescedKeyboard){gameTextSession.cancel(token);return;}
    [owner releaseInputs];
    BOOL chinese=![owner.preferences[@"language"] isEqual:@"en"];
    UIAlertController* prompt=[UIAlertController alertControllerWithTitle:chinese?@"编辑文字":@"Edit text" message:chinese?@"确认后更新游戏中的输入内容。":@"Confirm to update the game field." preferredStyle:UIAlertControllerStyleAlert];
    [prompt addTextFieldWithConfigurationHandler:^(UITextField* field){
      field.text=initial;field.accessibilityIdentifier=@"rf.game.text.field";
      field.autocorrectionType=UITextAutocorrectionTypeNo;field.autocapitalizationType=UITextAutocapitalizationTypeNone;
      field.clearButtonMode=UITextFieldViewModeWhileEditing;
    }];
    [prompt addAction:[UIAlertAction actionWithTitle:chinese?@"取消":@"Cancel" style:UIAlertActionStyleCancel handler:^(__unused UIAlertAction* action){gameTextSession.cancel(token);}]];
    __weak UITextField* field=prompt.textFields.firstObject;
    [prompt addAction:[UIAlertAction actionWithTitle:chinese?@"确定":@"Done" style:UIAlertActionStyleDefault handler:^(__unused UIAlertAction* action){
      NSData* bytes=RFEncodeTouchText(field.text,codepage);
      std::string text;if(bytes)text.assign(static_cast<const char*>(bytes.bytes),bytes.length);
      if(!gameTextSession.submit(token,text))std::fprintf(stderr,"ios-text: rejected stale/invalid edit (limit=%zu)\n",limit);
    }]];
    __weak UIAlertAction* done=prompt.actions.lastObject;
    [prompt.textFields.firstObject addAction:[UIAction actionWithHandler:^(__unused UIAction* action){
      NSString* value=field.text;
      NSData* data=RFEncodeTouchText(value,codepage);
      NSCharacterSet* controls=NSCharacterSet.controlCharacterSet;
      done.enabled=data.length>0&&data.length<=limit&&[value rangeOfCharacterFromSet:controls].location==NSNotFound;
    }] forControlEvents:UIControlEventEditingChanged];
    done.enabled=initial.length>0;
    [controller presentViewController:prompt animated:YES completion:^{
      [prompt.textFields.firstObject becomeFirstResponder];[prompt.textFields.firstObject selectAll:nil];
    }];
  });
}
void Refresh(){
  if(!installed||!NSThread.isMainThread||!(SDL_WasInit(SDL_INIT_VIDEO)&SDL_INIT_VIDEO))return;
  UpdateDisplayWake();
  static recomp::gfx::Presentation previous{};auto presentation=recomp::gfx::LastPresentation();
  if(presentation.src_w!=previous.src_w||presentation.src_h!=previous.src_h||presentation.out_w!=previous.out_w||presentation.out_h!=previous.out_h){std::fprintf(stderr,"ios-display: presented source=%dx%d output=%dx%d rect=%d,%d,%d,%d\n",presentation.src_w,presentation.src_h,presentation.out_w,presentation.out_h,presentation.rect.left,presentation.rect.top,presentation.rect.right,presentation.rect.bottom);previous=presentation;}
  int count=0;SDL_Window** windows=SDL_GetWindows(&count);NSMutableSet* live=[NSMutableSet set];
  for(int i=0;i<count;i++){
    SDL_Window* sdl=windows[i];SDL_WindowID id=SDL_GetWindowID(sdl);NSNumber* key=@(id);[live addObject:key];
    UIWindow* window=(__bridge UIWindow*)SDL_GetPointerProperty(SDL_GetWindowProperties(sdl),SDL_PROP_WINDOW_UIKIT_WINDOW_POINTER,nullptr);if(!window)continue;
    RFControls* overlay=overlays[key];if(overlay&&overlay.superview!=window){[overlay releaseInputs];[overlay.gameGesture.view removeGestureRecognizer:overlay.gameGesture];[overlay removeFromSuperview];overlay=nil;[overlays removeObjectForKey:key];}
    if(!overlay){overlay=[[RFControls alloc]initWithWindow:sdl frame:window.bounds];[window addSubview:overlay];RFGameGesture* gesture=[[RFGameGesture alloc]initWithOwner:overlay];gesture.delegate=overlay;overlay.gameGesture=gesture;[window addGestureRecognizer:gesture];overlays[key]=overlay;}
    // Pinned TFT 1.26a CGameUI singleton: constructed at 6F2FECA3,
    // returned by 6F300710, cleared by 6F30077D / destructor 6F300481.
    // Read-only platform observation; no guest function call from UIKit.
    uint32_t gameUI=0,commandFrame=0,worldFrame=0;
    bool inMap=recomp::g_proc&&recomp::EvalGuestExpr("[0x6FAB4F80]",&gameUI)&&gameUI!=0;
    // The singleton is allocated during loading. Wait for its HUD frames,
    // assigned at 6F2FF553 and 6F2FF70A after constructor zero-initialization.
    if(inMap){char expression[48];std::snprintf(expression,sizeof(expression),"[0x%x+0x3c8]",gameUI);inMap=recomp::EvalGuestExpr(expression,&commandFrame)&&commandFrame!=0;std::snprintf(expression,sizeof(expression),"[0x%x+0x3fc]",gameUI);inMap=inMap&&recomp::EvalGuestExpr(expression,&worldFrame)&&worldFrame!=0;}
    if(inMap&&guestScoreScreenActive([](uint32_t address,uint32_t& value){
      char expression[32];
      std::snprintf(expression,sizeof(expression),"[0x%x]",address);
      return recomp::EvalGuestExpr(expression,&value);
    }))inMap=false;
    // Cinematics retain a fully constructed CGameUI/HUD but disable user
    // control through EnableUserControl. Hide the whole virtual layer and
    // suspend follow/held inputs; leave the native surface enabled for skip.
    if(inMap)inMap=guestUserControlEnabled(gameUI,[](uint32_t address,uint32_t& value){
      char expression[32];
      std::snprintf(expression,sizeof(expression),"[0x%x]",address);
      return recomp::EvalGuestExpr(expression,&value);
    });
    // The saved drag preference applies from the first map frame. The default
    // already box-selects; only the explicit Select button forces that mode.
    if(overlay.gameplayVisible!=inMap){[overlay releaseInputs];overlay.commandMode=NO;overlay.forceBoxSelection=NO;overlay.gameplayVisible=inMap;ResetCameraFollowSession();if(!inMap){[overlay.panel removeFromSuperview];overlay.panel=nil;overlay.editingLayout=NO;}std::fprintf(stderr,"ios-touch: game-ui=%08x controls=%s\n",gameUI,inMap?"map":"hidden");}
    int detected=inMap?localPlayerTheme([](uint32_t address,uint32_t& value){char expression[32];std::snprintf(expression,sizeof(expression),"[0x%x]",address);return recomp::EvalGuestExpr(expression,&value);}):-1;
    if(overlay.detectedRace!=detected){overlay.detectedRace=detected;[overlay setNeedsLayout];if(overlay.panel)[overlay buildSettings];std::fprintf(stderr,"ios-touch: player-race-theme=%d mode=%s\n",detected,[overlay automaticRace]?"auto":"manual");}
    int selected=inMap?localSelectionCount([](uint32_t address,uint32_t& value){char expression[32];std::snprintf(expression,sizeof(expression),"[0x%x]",address);return recomp::EvalGuestExpr(expression,&value);}):-1;
    if(overlay.selectedCount!=selected){overlay.selectedCount=selected;[overlay setNeedsLayout];std::fprintf(stderr,"ios-touch: selected-count=%d\n",selected);}
    if(selected>0)overlay.forceBoxSelection=NO;
    BOOL keyboard=GCKeyboard.coalescedKeyboard!=nil,mouse=GCMouse.mice.count>0;
    if(overlay.hardwareKeyboard!=keyboard||overlay.hardwareMouse!=mouse){[overlay releaseInputs];overlay.hardwareKeyboard=keyboard;overlay.hardwareMouse=mouse;std::fprintf(stderr,"ios-touch: hardware keyboard=%d mouse=%d\n",keyboard,mouse);}
    BOOL touchVisible=touchOverlayVisible(inMap,keyboard);
    if(overlay.hidden==touchVisible)[overlay releaseInputs];
    overlay.hidden=!touchVisible;
    SetCameraFollowAvailable(inMap&&!overlay.panel&&!overlay.editingLayout&&UIApplication.sharedApplication.applicationState==UIApplicationStateActive&&!window.rootViewController.presentedViewController);
    [overlay updateCheatStatus];
    overlay.gameGesture.enabled=touchSurfaceEnabled(keyboard);
    UIView* gameView=window.rootViewController.view;
    if(overlay.gameView!=gameView){
      if(overlay.gamePointerInteraction)[overlay.gamePointerInteraction.view removeInteraction:overlay.gamePointerInteraction];
      overlay.gameView=gameView;
      overlay.gamePointerInteraction=[[UIPointerInteraction alloc]initWithDelegate:overlay];
      [gameView addInteraction:overlay.gamePointerInteraction];
      [overlay setNeedsLayout];
    }
    // UIKit caches pointer styles. Refresh on mouse reconnect/focus changes,
    // including the SDL child surface that can win hit testing over its parent.
    if(mouse && UIApplication.sharedApplication.applicationState==UIApplicationStateActive){
      NSMutableArray<UIView*>* pending=[NSMutableArray arrayWithObject:gameView];
      while(pending.count){UIView* view=pending.lastObject;[pending removeLastObject];
        for(NSObject* interaction in view.interactions)if([interaction isKindOfClass:UIPointerInteraction.class])[(UIPointerInteraction*)interaction invalidate];
        [pending addObjectsFromArray:view.subviews];
      }
    }
    [overlay invalidateChangedLayout];
    NSArray<UIView*>* siblings=window.subviews;
    UIView* front=siblings.lastObject;
    if(front!=overlay&&(front!=overlay.performanceLabel||siblings.count<2||siblings[siblings.count-2]!=overlay)){
      [window bringSubviewToFront:overlay];
    }
    [overlay updatePerformance];
  }
  SDL_free(windows);
  for(NSNumber* key in [overlays.allKeys copy])if(![live containsObject:key]){RFControls* overlay=overlays[key];[overlay releaseInputs];[overlay.gameGesture.view removeGestureRecognizer:overlay.gameGesture];[overlay.performanceLabel removeFromSuperview];[overlay removeFromSuperview];[overlays removeObjectForKey:key];}
}
}
@interface RFPopupDisplayDriver:NSObject
- (void)tick:(CADisplayLink*)link;
@end
@implementation RFPopupDisplayDriver
- (void)tick:(CADisplayLink*)link {for(RFControls* overlay in overlays.allValues)[overlay updateCommandPopup];}
@end
static CADisplayLink* commandPopupTimer;
static RFPopupDisplayDriver* popupDisplayDriver;
void RFInstallTouchControls(){
    setenv("NUKEWAR_ENHANCED_GROUPS", [[NSUserDefaults standardUserDefaults] boolForKey:@"NukeWarEnhancedGroups"] ? "1" : "0", 1);
  if(!NSThread.isMainThread){dispatch_async(dispatch_get_main_queue(),^{RFInstallTouchControls();});return;}if(installed)return;previousIdleTimerDisabled=UIApplication.sharedApplication.idleTimerDisabled;installed=true;overlays=[NSMutableDictionary dictionary];gameTextPrompt.store(ShowGameText);
#if defined(REFROZEN_IOS)
  graphics::configure=+[](recomp::GameConfig& game,DisplaySize native){graphics::configureStartup(game,native,NSUserDefaults.standardUserDefaults);};
#endif
  hud::install();gameCheatPump.store(PumpGameCheats);cameraFollowPump.store(PumpCameraFollow);
  // Warcraft draws its own cursor. SDL's UIKit child view consults this
  // policy too; hiding only the outer view leaves its system disc visible.
  // Keep the existing SDL mouse event/coordinate path unchanged.
  recomp::SetSoftwareCursor(true);
  refrozen::ios::popup::install();
  activeDisplayObserver=[NSNotificationCenter.defaultCenter addObserverForName:UIApplicationDidBecomeActiveNotification object:nil queue:NSOperationQueue.mainQueue usingBlock:^(NSNotification*){UpdateDisplayWake();}];
  inactiveDisplayObserver=[NSNotificationCenter.defaultCenter addObserverForName:UIApplicationWillResignActiveNotification object:nil queue:NSOperationQueue.mainQueue usingBlock:^(NSNotification*){UIApplication.sharedApplication.idleTimerDisabled=NO;SetCameraFollowAvailable(false);}];
  UpdateDisplayWake();
  popupDisplayDriver=[RFPopupDisplayDriver new];commandPopupTimer=[CADisplayLink displayLinkWithTarget:popupDisplayDriver selector:@selector(tick:)];[commandPopupTimer addToRunLoop:NSRunLoop.mainRunLoop forMode:NSRunLoopCommonModes];
  installTimer=[NSTimer scheduledTimerWithTimeInterval:.5 repeats:YES block:^(NSTimer*){Refresh();}];[NSRunLoop.mainRunLoop addTimer:installTimer forMode:NSRunLoopCommonModes];Refresh();
}
void RFUninstallTouchControls(){
  if(!NSThread.isMainThread){dispatch_async(dispatch_get_main_queue(),^{RFUninstallTouchControls();});return;}installed=false;gameTextPrompt.store(nullptr);gameTextSession.reset();
  gameCheatPump.store(nullptr);ResetGameCheats();cameraFollowPump.store(nullptr);ResetCameraFollow();
  if(activeDisplayObserver)[NSNotificationCenter.defaultCenter removeObserver:activeDisplayObserver];activeDisplayObserver=nil;
  if(inactiveDisplayObserver)[NSNotificationCenter.defaultCenter removeObserver:inactiveDisplayObserver];inactiveDisplayObserver=nil;
  recomp::hle::SetPresentationMaxFPS(0);
  recomp::SetSoftwareCursor(false);
  UIApplication.sharedApplication.idleTimerDisabled=previousIdleTimerDisabled;
  [commandPopupTimer invalidate];commandPopupTimer=nil;popupDisplayDriver=nil;refrozen::ios::popup::setEnabled(false);
  [installTimer invalidate];installTimer=nil;
  for(RFControls* overlay in overlays.allValues){[overlay releaseInputs];[overlay.gameGesture.view removeGestureRecognizer:overlay.gameGesture];if(overlay.gamePointerInteraction)[overlay.gamePointerInteraction.view removeInteraction:overlay.gamePointerInteraction];[overlay.performanceLabel removeFromSuperview];[overlay removeFromSuperview];}[overlays removeAllObjects];
}
