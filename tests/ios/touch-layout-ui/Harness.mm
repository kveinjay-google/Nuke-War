// Executes the production UIKit overlay; SDL/guest boundaries are supplied by
// Stubs.cpp. No guest/game simulation is claimed by this layout-only harness.
#import "TouchControls.mm"
#include "GameCheats.h"
#ifdef RF_TEST_SETTINGS_PAGES
#import <AudioToolbox/AudioToolbox.h>
static std::vector<SystemSoundID> cheatSoundRequests;
// Inspect the public audio boundary without making the UI fixture audible.
extern "C" void AudioServicesPlaySystemSound(SystemSoundID sound){cheatSoundRequests.push_back(sound);}
#endif
#ifdef RF_POPUP_PRODUCTION_BRIDGE
#include "runtime/hle/native_command_event.h"
#endif
#ifdef RF_TEST_TEXT_INTERACTION
#import <objc/runtime.h>
// XCTest's synthesized typing exposes a simulator HID keyboard. Explicitly
// supply the no-hardware boundary for this editor-only fixture, just as SDL
// window/guest ownership is supplied by Stubs.cpp. Never used in the App.
static id FixtureNoHardwareKeyboard(id,SEL){return nil;}
#endif
#ifdef RF_TEST_HARDWARE_REFRESH
#import <objc/runtime.h>
static bool fixtureKeyboard=false,fixtureMouse=false;
static id FixtureKeyboard(id,SEL){static NSObject* keyboard=[NSObject new];return fixtureKeyboard?keyboard:nil;}
static NSArray* FixtureMice(id,SEL){static NSArray* mice=@[[NSObject new]];return fixtureMouse?mice:@[];}
static IMP fixtureLayout;
static unsigned fixtureLayoutCalls;
static void CountLayout(id view,SEL selector){
 ++fixtureLayoutCalls;
 reinterpret_cast<void(*)(id,SEL)>(fixtureLayout)(view,selector);
}
#endif
namespace layout_test {
extern std::shared_ptr<const refrozen::ios::popup::Snapshot> frame;
extern recomp::gfx::Presentation presentation;
extern bool enabled;
extern bool liveWindow;
extern std::vector<SDL_Event> keyEdges;
extern std::vector<SDL_Event> inputEvents;
extern bool teleportReady,teleportActive,teleportOK;
extern unsigned teleportArms,teleportTargets;extern popup::Point teleportPoint;
extern unsigned portalCalls;extern uint32_t portalWindow;extern bool portalOK;
extern unsigned motionCalls;extern popup::Point motionVector;
extern int queuedButton;extern unsigned queuedSlot,queueCalls;
extern std::shared_ptr<const refrozen::ios::popup::Snapshot> queuedFrame;
extern std::optional<popup::Point> queuedAim;
#ifdef RF_TEST_HARDWARE_REFRESH
extern void* refreshWindow;
extern bool refreshMap;
extern bool refreshUserControl;
#endif
#ifdef RF_POPUP_PRODUCTION_BRIDGE
void prepare();void inventory();void pick();void present();void dispatch();
void presentHero();
extern unsigned relocations;extern float relocatedX,relocatedY;
extern std::map<uint32_t,uint32_t> memory;
extern unsigned clicks;extern uint64_t now;extern int originalButton;
extern unsigned targetTaps;extern float targetX,targetY;
#endif
}
@interface TestPan:UIPanGestureRecognizer
@property(nonatomic) UIGestureRecognizerState simulatedState;
@property(nonatomic) CGPoint delta;
@property(nonatomic) CGPoint dropPoint;
@end
@implementation TestPan
- (UIGestureRecognizerState)state{return self.simulatedState;}
- (CGPoint)translationInView:(UIView*)view{return self.delta;}
- (CGPoint)locationInView:(UIView*)view{return self.dropPoint;}
@end
@interface TestCommandHold:UILongPressGestureRecognizer
@property(nonatomic) UIGestureRecognizerState simulatedState;
@end
@implementation TestCommandHold
- (UIGestureRecognizerState)state{return self.simulatedState;}
@end
@interface TestPaletteHold:TestCommandHold
@property(nonatomic) CGPoint dropPoint;
@end
@implementation TestPaletteHold
- (CGPoint)locationInView:(UIView*)view{return self.dropPoint;}
@end
@interface TestEditTap:UITapGestureRecognizer
@end
@implementation TestEditTap
- (UIGestureRecognizerState)state{return UIGestureRecognizerStateRecognized;}
@end
// UITouch delivery is doubled; production gesture methods and bridge execute.
@interface TestFinger:UITouch
@property(nonatomic) CGPoint point;
@property(nonatomic) NSTimeInterval time;
@end
@implementation TestFinger
- (CGPoint)locationInView:(UIView*)view{return self.point;}
- (NSTimeInterval)timestamp{return self.time;}
@end
@interface TestControls:RFControls
@property(nonatomic) unsigned gestureOutputs;
@property(nonatomic) unsigned fullLayoutCount;
@property(nonatomic) unsigned reservedProjectionCount;
@property(nonatomic) unsigned reservedQueryCount;
@property(nonatomic) unsigned inventoryRefreshCount;
@property(nonatomic) unsigned movementRefreshCount;
@property(nonatomic) BOOL countingReserved;
@property(nonatomic) BOOL useFixtureInsets;
@property(nonatomic) UIEdgeInsets fixtureInsets;
@end
static std::vector<Output> gestureTrace;
// Synthetic touches do not belong to UIKit's touch engine. Own only the state
// boundary so its next-loop automatic reset cannot cancel the synthetic hold.
@interface TestHeldGesture:RFGameGesture
@property(nonatomic) UIGestureRecognizerState fixtureState;
@end
@implementation TestHeldGesture
- (UIGestureRecognizerState)state {return self.fixtureState;}
- (void)setState:(UIGestureRecognizerState)state {self.fixtureState=state;}
@end
@implementation TestControls
- (std::vector<refrozen::ios::Rect>)reservedControlRects {
 ++self.reservedQueryCount;
 self.countingReserved=YES;auto result=[super reservedControlRects];self.countingReserved=NO;return result;
}
- (void)updateInventoryActions:(BOOL)enabled {++self.inventoryRefreshCount;[super updateInventoryActions:enabled];}
- (void)updateHeroMovement {++self.movementRefreshCount;[super updateHeroMovement];}
- (CGPoint)portraitPoint:(popup::Point)point {
 if(self.countingReserved)++self.reservedProjectionCount;
 return [super portraitPoint:point];
}
- (void)layoutSubviews {++self.fullLayoutCount;[super layoutSubviews];}
- (UIEdgeInsets)safeAreaInsets {return self.useFixtureInsets?self.fixtureInsets:[super safeAreaInsets];}
- (void)outputs:(const std::vector<Output>&)outputs {self.gestureOutputs+=outputs.size();gestureTrace.insert(gestureTrace.end(),outputs.begin(),outputs.end());[super outputs:outputs];}
@end
static void Check(BOOL ok,NSString* message){if(!ok)@throw [NSException exceptionWithName:@"LayoutFailure" reason:message userInfo:nil];}
static void CheckRoundArtwork(UIImage* image) {
 Check(image!=nil,@"round control has artwork");
 uint8_t pixels[32*32*4]{};CGColorSpaceRef cs=CGColorSpaceCreateDeviceRGB();
 CGContextRef c=CGBitmapContextCreate(pixels,32,32,8,128,cs,kCGImageAlphaPremultipliedLast);
 CGContextDrawImage(c,CGRectMake(0,0,32,32),image.CGImage);CGContextRelease(c);CGColorSpaceRelease(cs);
 for(unsigned i:{0u,31u,992u,1023u})Check(pixels[i*4+3]==0,@"round controls have transparent corners, not square frames");
 Check(pixels[(16*32+16)*4+3]>200,@"round control retains visible center");
}
// CoreGraphics rectangles are reconstructed from normalized double centers;
// allow a subpixel rounding error at an otherwise exact safe-area edge.
static BOOL Contains(CGRect outer,CGRect inner){return CGRectContainsRect(CGRectInset(outer,-.001,-.001),inner);}
static UIView* Find(UIView* root,NSString* ident){
 if([root.accessibilityIdentifier isEqual:ident])return root;
 for(UIView* child in root.subviews)if(UIView* found=Find(child,ident))return found;
 return nil;
}
static void CheckSettingsSurfaces(RFControls* controls){
 unsigned rows=0;
 for(UIView* view in controls.panelScroll.subviews)if([view isKindOfClass:UIButton.class]){
  UIButton* button=(UIButton*)view;++rows;
  Check([button backgroundImageForState:UIControlStateNormal]==nil,@"settings rows omit ornamental gameplay chrome");
  Check(button.layer.borderWidth<=1&&button.layer.shadowOpacity==0,@"settings rows use thin borders without heavy shadows");
  Check(button.layer.cornerRadius<=8,@"settings rows keep restrained corners");
 }
 Check(rows>=1,@"settings surface check includes options");
 Check(controls.settingsNavigation.subviews.count>=7,@"all settings categories have navigation");
 UIButton* tab=(UIButton*)Find(controls.panel,[NSString stringWithFormat:@"rf.touch.settings.tab.%ld",(long)controls.settingsPage]);
 Check(tab.selected&&CGColorEqualToColor([tab titleColorForState:UIControlStateSelected].CGColor,[controls accent].CGColor),@"selected settings tab retains race accent without thick border");
}
static void CheckPopupTargets(RFControls* controls,UIWindow* window){
 Check(controls.commandPopup.window==window&&controls.commandPopup.alpha>.99, @"popup not attached to visible window");
 Check(Contains(controls.bounds,controls.commandPopup.frame),@"popup outside visible overlay");
 Check(controls.commandPopup.chromeRace==[controls race],@"popup frame uses player racial material");
 unsigned count=0;
 for(UIButton* button in controls.commandPopup.subviews){
  if(button.hidden||button.tag<0)continue;
  CheckRoundArtwork([button imageForState:UIControlStateNormal]);
  Check(Contains(controls.commandPopup.bounds,button.frame),@"command cell fits painted panel");
  UILabel* name=(UILabel*)[button viewWithTag:9101];
  UILabel* costs=(UILabel*)[button viewWithTag:9102];
  Check(name.text.length>0&&costs.attributedText.length>0,@"command name and resource costs visible");
  Check(Contains(button.bounds,button.imageView.frame)&&Contains(button.bounds,name.frame)&&Contains(button.bounds,costs.frame),@"command artwork and labels stay inside cell");
  Check(CGRectGetMaxY(button.imageView.frame)<=name.frame.origin.y&&CGRectGetMaxY(name.frame)<=costs.frame.origin.y,@"command artwork title and cost do not overlap");
  CGSize measured=[costs sizeThatFits:costs.bounds.size];
  Check(measured.height<=costs.bounds.size.height+.5,@"two resource lines fit without clipping");
  CGPoint point=[button convertPoint:CGPointMake(CGRectGetMidX(button.bounds),CGRectGetMidY(button.bounds)) toView:window];
  Check([window hitTest:point withEvent:nil]==button,@"popup command blocked by another view");
  const auto before=layout_test::queueCalls;
  [button sendActionsForControlEvents:UIControlEventTouchDown];
  [button sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(layout_test::queueCalls==before+1&&layout_test::queuedSlot==unsigned(button.tag)&&layout_test::queuedFrame==layout_test::frame,@"popup original slot routing");
  [button sendActionsForControlEvents:UIControlEventTouchDown];
  [button sendActionsForControlEvents:UIControlEventTouchCancel];
  [button sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(layout_test::queueCalls==before+1,@"cancelled popup press must not dispatch");
  UILongPressGestureRecognizer* hold=nil;
  for(UIGestureRecognizer* g in button.gestureRecognizers)if([g isKindOfClass:UILongPressGestureRecognizer.class])hold=(UILongPressGestureRecognizer*)g;
  Check(hold&&fabs(hold.minimumPressDuration-.55)<.001, @"popup skill long press recognizer missing");
  TestCommandHold* event=[TestCommandHold new];[button addGestureRecognizer:event];event.simulatedState=UIGestureRecognizerStateBegan;
  [button sendActionsForControlEvents:UIControlEventTouchDown];[controls.commandPopup held:event];
  Check(layout_test::queueCalls==before+2&&layout_test::queuedButton==0, @"popup hold must inspect without a button");
  [button sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(layout_test::queueCalls==before+2, @"popup hold release must not dispatch left button");
  [controls.commandPopup held:event];Check(layout_test::queueCalls==before+2, @"popup hold dispatches once");
  [button removeGestureRecognizer:event];
  TestPan* swipe=[TestPan new];[button addGestureRecognizer:swipe];swipe.simulatedState=UIGestureRecognizerStateChanged;
  [button sendActionsForControlEvents:UIControlEventTouchDown];swipe.delta=CGPointMake(2,24);[controls.commandPopup dragged:swipe];
  Check(layout_test::queueCalls==before+3&&layout_test::queuedButton==3,@"popup downward swipe dispatches right once");
  [controls.commandPopup dragged:swipe];[button sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(layout_test::queueCalls==before+3,@"popup swipe consumes release");
  [button removeGestureRecognizer:swipe];
  ++count;
 }
 Check(count==layout_test::frame->state.count(),@"all occupied popup targets checked");
}
static void Drag(RFControls* controls,UIView* handle,CGPoint delta){
 TestPan* pan=[[TestPan alloc]init];[handle addGestureRecognizer:pan];pan.simulatedState=UIGestureRecognizerStateBegan;pan.delta=CGPointZero;[controls editDrag:pan];
 pan.simulatedState=UIGestureRecognizerStateChanged;pan.delta=delta;[controls editDrag:pan];[controls layoutIfNeeded];
 pan.simulatedState=UIGestureRecognizerStateEnded;[controls editDrag:pan];[controls layoutIfNeeded];[handle removeGestureRecognizer:pan];
}
static void Screen(UIView* view,NSString* name){
 UIGraphicsImageRenderer* renderer=[[UIGraphicsImageRenderer alloc]initWithSize:view.bounds.size];
 UIImage* image=[renderer imageWithActions:^(UIGraphicsImageRendererContext* ctx){[view drawViewHierarchyInRect:view.bounds afterScreenUpdates:YES];}];
 [UIImagePNGRepresentation(image) writeToFile:[NSHomeDirectory() stringByAppendingFormat:@"/Documents/%@.png",name] atomically:YES];
}
// Measure the opaque silhouette within a concentric disc to exclude faint
// atlas bleed and corner fragments. Pixel coordinates are relative to center.
static CGPoint ChromeCenter(UIImage* art, double radius){
 constexpr int side=128;
 uint8_t pixels[side*side*4]{};
 CGColorSpaceRef color=CGColorSpaceCreateDeviceRGB();
 CGContextRef ctx=CGBitmapContextCreate(pixels,side,side,8,side*4,color,kCGImageAlphaPremultipliedLast);
 CGContextDrawImage(ctx,CGRectMake(0,0,side,side),art.CGImage);
 CGContextRelease(ctx);CGColorSpaceRelease(color);
 double sx=0,sy=0;unsigned count=0;
 for(int y=0;y<side;++y)for(int x=0;x<side;++x){
  const double dx=x+.5-side/2,dy=y+.5-side/2;
  if(dx*dx+dy*dy<radius*radius&&pixels[(y*side+x)*4+3]>=220){sx+=dx;sy+=dy;++count;}
 }
 Check(count>4000,@"painted joystick component has a substantial silhouette");
 return CGPointMake(sx/count,sy/count);
}
// Expected order comes from the art brief, not from the implementation table.
static void CheckTouchArt(RFControls* controls){
 UIImage* chrome=[UIImage imageWithContentsOfFile:[NSBundle.mainBundle pathForResource:@"TouchChrome-v3" ofType:@"png" inDirectory:@"TouchArt"]];
 Check(chrome&&CGImageGetWidth(chrome.CGImage)==1086&&CGImageGetHeight(chrome.CGImage)==1448,@"inspected full-system chrome sheet packaged");
 for(int race=0;race<4;++race){
  const CGPoint base=ChromeCenter(RFTouchChromeArtwork(race,0),62);
  const CGPoint thumb=ChromeCenter(RFTouchChromeArtwork(race,1),54);
  Check(hypot(base.x,base.y)<.8,@"painted joystick well is centered in its control");
  Check(hypot(thumb.x,thumb.y)<.8,@"painted joystick thumb is centered in its control");
  RFJoystickButton* stick=[RFJoystickButton buttonWithType:UIButtonTypeCustom];stick.frame=CGRectMake(0,0,128,128);stick.artworkRace=race;stick.displacement=CGPointMake(.5,-.25);
  UIGraphicsImageRenderer* renderer=[[UIGraphicsImageRenderer alloc]initWithSize:stick.bounds.size];
  UIImage* actual=[renderer imageWithActions:^(UIGraphicsImageRendererContext*){[stick drawRect:stick.bounds];}];
  CheckRoundArtwork(actual);
  stick.displacement=CGPointZero;
  UIImage* neutral=[renderer imageWithActions:^(UIGraphicsImageRendererContext*){[stick drawRect:stick.bounds];}];
  CheckRoundArtwork(neutral);
  Check(![UIImagePNGRepresentation(actual) isEqual:UIImagePNGRepresentation(neutral)],@"circular joystick thumb moves independently of well");
 }
 NSArray* order=@[@"select",@"command",@"attack",@"stop",@"hold",@"patrol",@"follow",@"hero",@"base",@"escape",@"menu",@"ctrl",@"group1",@"skillQ",@"skillW",@"skillE",@"skillR",@"item7",@"shift",@"joystick",@"control",@"move",@"build",@"worker",@"subgroup",@"custom1",@"chat",@"learn",@"health",@"quests",@"allies",@"utility.settings",@"utility.collapse",@"utility.expand",@"utility.done",@"utility.picker"];
 NSMutableSet* paintings=[NSMutableSet new];
 for(NSInteger race=0;race<4;++race)for(NSUInteger i=0;i<order.count;++i){
  Check(RFTouchBadgeIndex(order[i])==NSInteger(i),@"art semantic order matches independent brief");
  UIImage* image=RFTouchBadgeArtwork(race,i,CGSizeMake(64,64));
  Check(image&&image.size.width==64&&image.size.height==64,@"all four racial sheets and 36 tiles packaged");
  Check(image==RFTouchBadgeArtwork(race,i,CGSizeMake(64,64)),@"warm artwork lookup uses bounded cache");
  [paintings addObject:UIImagePNGRepresentation(image)];
 }
 Check(paintings.count==144,@"every racial command painting has distinct pixels");
 // Compare attack against literal, inspected 209px cell coordinates in each
 // independently named source sheet: catches swapped themes and crop offsets.
 for(NSInteger race=0;race<4;++race){
  NSString* name=@[@"TouchBadgesHuman-v2",@"TouchBadgesOrc-v2",@"TouchBadgesNightElf-v2",@"TouchBadgesUndead-v2"][race];
  UIImage* sheet=[UIImage imageWithContentsOfFile:[NSBundle.mainBundle pathForResource:name ofType:@"png" inDirectory:@"TouchArt"]];
  CGImageRef crop=CGImageCreateWithImageInRect(sheet.CGImage,CGRectMake(418,0,209,209));UIImage* input=[UIImage imageWithCGImage:crop];CGImageRelease(crop);
  UIGraphicsImageRendererFormat* format=[UIGraphicsImageRendererFormat preferredFormat];format.scale=MIN(3.,MAX(1.,UIScreen.mainScreen.scale));
  UIImage* expected=[[[UIGraphicsImageRenderer alloc]initWithSize:CGSizeMake(64,64) format:format] imageWithActions:^(UIGraphicsImageRendererContext*){[input drawInRect:CGRectMake(0,0,64,64)];}];
  Check([UIImagePNGRepresentation(expected) isEqual:UIImagePNGRepresentation(RFTouchBadgeArtwork(race,2,CGSizeMake(64,64)))],@"racial theme and crop match inspected source attack tile");
 }

 for(const auto& a:actions)Check(RFTouchBadgeIndex(@(a.ident))>=0,@"every floating action has painted art");
 Check(RFTouchBadgeIndex(@"hero2")==7&&RFTouchBadgeIndex(@"townhall")==8&&RFTouchBadgeIndex(@"custom8")==25&&RFTouchBadgeIndex(@"group0")==12&&RFTouchBadgeIndex(@"item2")==17,@"alias actions preserve command imagery");
 Check(RFTouchBadgeArtwork(-1,0,CGSizeMake(64,64))==nil&&RFTouchBadgeArtwork(4,0,CGSizeMake(64,64))==nil&&RFTouchBadgeArtwork(0,36,CGSizeMake(64,64))==nil&&RFTouchBadgeArtwork(0,0,CGSizeMake(NAN,64))==nil&&RFTouchBadgeArtwork(0,0,CGSizeMake(4096,64))==nil&&RFTouchBadgeArtwork(0,0,CGSizeMake(0,64))==nil,@"art allocations reject invalid size race and index");
 NSInteger savedRace=controls.detectedRace;
 UIView* gallery=[[UIView alloc]initWithFrame:CGRectMake(0,0,1000,550)];gallery.backgroundColor=[UIColor colorWithRed:.055 green:.065 blue:.075 alpha:1];
 NSArray* ids=@[@"select",@"command",@"attack",@"hero",@"build",@"item7",@"escape",@"utility.settings"];
 NSArray* titles=@[[controls text:@"选择"],[controls text:@"命令"],[controls text:@"攻击"],[controls text:@"英雄"],[controls text:@"建造"],[controls text:@"物品"],[controls text:@"取消"],[controls text:@"设置"]];
 UILabel* heading=[[UILabel alloc]initWithFrame:CGRectMake(28,10,950,40)];heading.text=@"NUKE WAR  /  TOUCH BADGES";heading.textColor=UIColor.whiteColor;heading.font=[UIFont systemFontOfSize:22 weight:UIFontWeightSemibold];[gallery addSubview:heading];
 for(NSInteger race=0;race<4;++race){
  controls.detectedRace=race;controls.preferences[@"raceMode"]=@"auto";
  UILabel* name=[[UILabel alloc]initWithFrame:CGRectMake(28,80+race*112,160,24)];name.text=@[@"Human · 人类",@"Orc · 兽人",@"Night Elf · 暗夜",@"Undead · 亡灵"][race];name.font=[UIFont systemFontOfSize:17 weight:UIFontWeightMedium];name.textColor=[controls accent];[gallery addSubview:name];
  for(NSUInteger i=0;i<ids.count;++i){
   RFActionButton* button=[RFActionButton buttonWithType:UIButtonTypeCustom];button.actionID=ids[i];button.frame=CGRectMake(208+i*94,66+race*112,64,64);[button setTitle:titles[i] forState:UIControlStateNormal];[controls emblem:button symbol:[controls symbolFor:ids[i]]];[gallery addSubview:button];[button layoutIfNeeded];
   CheckRoundArtwork([button backgroundImageForState:UIControlStateNormal]);
   Check(button.paintedBadge&&CGRectGetMinY(button.titleLabel.frame)>=button.bounds.size.height*.76&&CGRectGetMaxY(button.titleLabel.frame)<=button.bounds.size.height,@"localized captions remain inside empty artwork shelf");
   Check(((UIImageView*)[button viewWithTag:9876]).image==nil,@"painted commands replace generic system glyphs");
  }
 }
 RFActionButton* wide=[RFActionButton buttonWithType:UIButtonTypeCustom];wide.actionID=@"utility.picker";wide.frame=CGRectMake(300,518,190,30);[wide setTitle:[controls text:@"备选按键"] forState:UIControlStateNormal];[controls emblem:wide symbol:@"square.grid.2x2.fill"];[wide layoutIfNeeded];
 Check(wide.paintedBadge&&wide.wideBadge&&CGRectGetMinX(wide.titleLabel.frame)>=wide.bounds.size.height,@"wide utility artwork stays beside caption");
 RFActionButton* fallback=[RFActionButton buttonWithType:UIButtonTypeCustom];fallback.actionID=@"unknown";fallback.frame=CGRectMake(0,0,64,64);[controls emblem:fallback symbol:@"questionmark"];
 Check(!fallback.paintedBadge&&((UIImageView*)[fallback viewWithTag:9876]).image!=nil&&[fallback backgroundImageForState:UIControlStateNormal]!=nil,@"unavailable artwork has visible native fallback");
 [gallery addSubview:wide];Screen(gallery,@"touch-artwork-gallery");
 Check(RFTouchChromeArtwork(-1,0)==nil&&RFTouchChromeArtwork(4,0)==nil&&RFTouchChromeArtwork(0,3)==nil,@"chrome rejects invalid race or component");
 UIView* system=[[UIView alloc]initWithFrame:CGRectMake(0,0,1200,1110)];system.backgroundColor=gallery.backgroundColor;
 UILabel* systemTitle=[[UILabel alloc]initWithFrame:CGRectMake(24,12,1150,42)];systemTitle.text=@"NUKE WAR  /  COMPLETE RACIAL TOUCH SYSTEM";systemTitle.font=[UIFont boldSystemFontOfSize:23];systemTitle.textColor=UIColor.whiteColor;[system addSubview:systemTitle];
 for(NSInteger race=0;race<4;++race){
  controls.detectedRace=race;
  UIImage* frame=RFTouchChromeArtwork(race,2);Check(frame==RFTouchChromeArtwork(race,2),@"chrome lookup reuses bounded component cache");
  Check(UIEdgeInsetsEqualToEdgeInsets(frame.capInsets,UIEdgeInsetsMake(16,16,16,16)),@"panel chrome preserves nine-slice corners");
  RFChromePanel* panel=[RFChromePanel new];RFApplyTouchChrome(panel,race);
  // Independent raster oracle: inspected 362px frame, fixed 96px corners at
  // 3x => 32pt, including a large panel where proportional scaling is wrong.
  for(NSValue* value in @[[NSValue valueWithCGSize:CGSizeMake(160,90)],[NSValue valueWithCGSize:CGSizeMake(780,650)]]){
   for(CGFloat scale : {1.,2.,3.}) { @autoreleasepool {
   panel.frame=(CGRect){CGPointZero,value.CGSizeValue};panel.contentScaleFactor=scale;[panel setNeedsDisplay];[panel layoutIfNeeded];[panel.layer displayIfNeeded];
   UIGraphicsImageRendererFormat* format=[UIGraphicsImageRendererFormat preferredFormat];format.scale=scale;
   UIGraphicsImageRenderer* raster=[[UIGraphicsImageRenderer alloc]initWithSize:panel.bounds.size format:format];
   UIImage* actual=[raster imageWithActions:^(UIGraphicsImageRendererContext* ctx){[panel.layer renderInContext:ctx.CGContext];}];
   UIImage* expected=[raster imageWithActions:^(UIGraphicsImageRendererContext*){
    CGFloat w=panel.bounds.size.width,h=panel.bounds.size.height;
    CGFloat src[]={0,96,266,362},dx[]={0,32,w-32,w},dy[]={0,32,h-32,h};
    for(int row=0;row<3;++row)for(int col=0;col<3;++col){
     CGImageRef slice=CGImageCreateWithImageInRect(chrome.CGImage,CGRectMake(724+src[col],race*362+src[row],src[col+1]-src[col],src[row+1]-src[row]));
     [[UIImage imageWithCGImage:slice] drawInRect:CGRectMake(dx[col],dy[row],dx[col+1]-dx[col],dy[row+1]-dy[row])];CGImageRelease(slice);
    }
   }];
   if(![UIImagePNGRepresentation(actual) isEqual:UIImagePNGRepresentation(expected)]){
    [UIImagePNGRepresentation(actual) writeToFile:[NSHomeDirectory() stringByAppendingPathComponent:@"Documents/panel-actual.png"] atomically:YES];
    [UIImagePNGRepresentation(expected) writeToFile:[NSHomeDirectory() stringByAppendingPathComponent:@"Documents/panel-expected.png"] atomically:YES];
   }
   Check([UIImagePNGRepresentation(actual) isEqual:UIImagePNGRepresentation(expected)],@"large panel raster keeps fixed size racial corners");
   }}
  }
  Check(panel.subviews.count==0&&panel.chromeRace==race&&panel.contentMode==UIViewContentModeRedraw,@"panel skin preserves command targets and stretch regions");
  CGFloat y=76+race*258;
  UILabel* label=[[UILabel alloc]initWithFrame:CGRectMake(24,y,760,26)];label.text=@[@"Human · 人类",@"Orc · 兽人",@"Night Elf · 暗夜",@"Undead · 亡灵"][race];label.font=[UIFont boldSystemFontOfSize:18];label.textColor=[controls accent];[system addSubview:label];
  for(int state=0;state<2;++state){RFJoystickButton* stick=[RFJoystickButton buttonWithType:UIButtonTypeCustom];stick.frame=CGRectMake(24+state*150,y+42,140,140);stick.artworkRace=race;stick.displacement=state?CGPointMake(.6,-.4):CGPointZero;[system addSubview:stick];[stick setNeedsDisplay];}
  NSArray* demo=@[@"attack",@"hero",@"escape",@"group1",@"skillQ",@"item7"];
  NSArray* names=@[[controls text:@"攻击"],[controls text:@"英雄"],[controls text:@"取消"],@"1",[controls text:@"技能"],[controls text:@"物品"]];
  for(int i=0;i<6;++i){RFActionButton* b=[RFActionButton buttonWithType:UIButtonTypeCustom];b.actionID=demo[i];b.frame=CGRectMake(340+(i%3)*78,y+34+(i/3)*80,68,68);[b setTitle:names[i] forState:UIControlStateNormal];[controls emblem:b symbol:[controls symbolFor:b.actionID]];if(i==0)b.highlighted=YES;if(i==3){b.layer.borderWidth=2;b.layer.borderColor=[controls accent].CGColor;}[system addSubview:b];}
  NSArray* util=@[@"utility.settings",@"utility.collapse",@"utility.picker",@"utility.minimap"];
  NSArray* utilNames=@[[controls text:@"设置"],[controls text:@"收起"],[controls text:@"备选按键"],[controls text:@"小地图 · 拖动移动"]];
  for(int i=0;i<4;++i){RFActionButton* b=[RFActionButton buttonWithType:UIButtonTypeCustom];b.actionID=util[i];b.frame=CGRectMake(592,y+34+i*42,190,36);[b setTitle:utilNames[i] forState:UIControlStateNormal];[controls emblem:b symbol:@"gearshape"];[system addSubview:b];}
  [controls startEdit];[controls layoutIfNeeded];
  RFJoystickButton* liveStick=(RFJoystickButton*)controls.buttons[@"joystick"];
  Check([controls.status.textColor isEqual:[controls accent]],@"editor status follows racial accent");
  Check([liveStick backgroundImageForState:UIControlStateNormal]==nil&&liveStick.layer.cornerRadius==liveStick.bounds.size.width/2,@"live joystick keeps round painted well without rectangular button chrome");
  for(NSNumber* heroMode in @[@NO,@YES]){
   controls.heroJoystickAvailable=heroMode.boolValue;
   [controls setNeedsLayout];[controls layoutIfNeeded];
   Check([liveStick titleForState:UIControlStateNormal].length==0,@"live joystick has no visible caption in either mode");
   Check([liveStick.accessibilityLabel isEqual:[controls text:heroMode.boolValue?@"英雄移动":@"镜头"]],@"joystick accessibility label describes current mode");
  }
  controls.heroJoystickAvailable=NO;[controls setNeedsLayout];[controls layoutIfNeeded];
  RFActionButton* reserveStick=nil;
  for(UIView* view in controls.paletteScroll.subviews){
   if([view isKindOfClass:RFActionButton.class]&&[((RFActionButton*)view).actionID isEqual:@"joystick"])reserveStick=(RFActionButton*)view;
  }
  Check([[reserveStick titleForState:UIControlStateNormal] isEqual:[controls text:@"摇杆"]],@"reserve palette retains a localized joystick name");
  Check([controls.palette isKindOfClass:RFChromePanel.class]&&((RFChromePanel*)controls.palette).chromeRace==race,@"actual editor palette uses racial panel chrome");
  Screen(controls,[NSString stringWithFormat:@"touch-system-race-%ld",(long)race]);
  UIGraphicsImageRenderer* renderer=[[UIGraphicsImageRenderer alloc]initWithSize:controls.palette.bounds.size];UIImage* preview=[renderer imageWithActions:^(UIGraphicsImageRendererContext* ctx){[controls.palette.layer renderInContext:ctx.CGContext];}];
  UIImageView* mini=[[UIImageView alloc]initWithImage:preview];mini.frame=CGRectMake(808,y+34,370,180);mini.contentMode=UIViewContentModeScaleAspectFit;[system addSubview:mini];[controls finishEdit];
  controls.settingsPage=0;[controls buildSettings];[controls layoutIfNeeded];
  UIButton* night=(UIButton*)Find(controls.panel,@"rf.touch.race.2");UIButton* dead=(UIButton*)Find(controls.panel,@"rf.touch.race.3");
  Check([[night titleForState:UIControlStateNormal] containsString:[controls text:@"暗夜精灵 · 月银翡翠"]]&&[[dead titleForState:UIControlStateNormal] containsString:[controls text:@"亡灵 · 幽绿骨甲"]],@"settings racial names match actual skin indices");
  Check([controls.panel isKindOfClass:RFChromePanel.class]&&((RFChromePanel*)controls.panel).chromeRace==race,@"settings panel uses matching racial material");
  CheckSettingsSurfaces(controls);
  Screen(controls,[NSString stringWithFormat:@"touch-settings-race-%ld",(long)race]);
  for(int page=1;page<7;++page){
   controls.settingsPage=page;[controls buildSettings];[controls layoutIfNeeded];CheckSettingsSurfaces(controls);
   if(page==1)Screen(controls,[NSString stringWithFormat:@"touch-options-race-%ld",(long)race]);
  }
  [controls.panel removeFromSuperview];controls.panel=nil;
 }
 Screen(system,@"touch-system-gallery");controls.detectedRace=savedRace;[controls setNeedsLayout];[controls layoutIfNeeded];
}
static std::shared_ptr<const refrozen::ios::popup::Snapshot> Fixture(NSString* kind){
 NSString* directory=[NSBundle.mainBundle pathForResource:@"PopupFixtures" ofType:nil];
 NSDictionary* record=[NSJSONSerialization JSONObjectWithData:[NSData dataWithContentsOfFile:[directory stringByAppendingPathComponent:[kind stringByAppendingString:@".json"]]] options:0 error:nil];
 Check(record!=nil,@"local guest fixture unavailable");
 auto f=std::make_shared<refrozen::ios::popup::Snapshot>();f->id=[kind isEqual:@"hall"]?1:[kind isEqual:@"worker"]?2:3;f->sourceWidth=[record[@"sourceWidth"] intValue];f->sourceHeight=[record[@"sourceHeight"] intValue];
 f->activation=f->id;f->state.valid=true;
 f->anchor={[record[@"roof"][0] doubleValue],[record[@"roof"][1] doubleValue]};
 f->left=[record[@"left"] intValue];f->top=[record[@"top"] intValue];f->width=[record[@"width"] intValue];f->height=[record[@"height"] intValue];
 Check(f->sourceWidth>0&&f->sourceHeight>0&&f->width>0&&f->height>0&&f->width*f->height<1024*1024&&[record[@"cells"] count]==12,@"guest grid geometry unavailable");auto pixels=std::make_shared<std::vector<uint8_t>>(f->width*f->height*4);f->bgra=pixels;
 UIImage* source=[UIImage imageWithContentsOfFile:[directory stringByAppendingPathComponent:[kind stringByAppendingString:@".png"]]];
 Check(source!=nil,@"real guest screenshot unavailable");
 CGImageRef crop=CGImageCreateWithImageInRect(source.CGImage,CGRectMake(f->left,f->top,f->width,f->height));
 CGColorSpaceRef space=CGColorSpaceCreateDeviceRGB();CGContextRef ctx=CGBitmapContextCreate(pixels->data(),f->width,f->height,8,f->width*4,space,CGBitmapInfo(kCGBitmapByteOrder32Little)|CGBitmapInfo(kCGImageAlphaNoneSkipFirst));
 CGContextDrawImage(ctx,CGRectMake(0,0,f->width,f->height),crop);CGContextRelease(ctx);CGColorSpaceRelease(space);CGImageRelease(crop);
 for(unsigned i=0;i<12;++i){NSArray* r=record[@"cells"][i];auto& cell=f->state.cells[i];cell.rect={[r[0] doubleValue],[r[1] doubleValue],[r[2] doubleValue],[r[3] doubleValue]};cell.visible=1;cell.words[10]=i+1;cell.command[0]=0x6F93C8A4;}
 for(unsigned i=0;i<12;++i){
  const bool english=[NSLocale.preferredLanguages.firstObject hasPrefix:@"en"];
  f->commands[i].name=english?"Summon Ancient of Wonders":"召唤奇迹古树";
  f->commands[i].costs={12345,6789,125,10};
 }
 if(NSArray* occupied=record[@"occupied"]){for(unsigned i=0;i<12;++i)if(![occupied containsObject:@(i)]){f->state.cells[i].visible=0;f->state.cells[i].words[10]=0;}}
 return f;
}
@interface App:UIResponder<UIApplicationDelegate>
@property(nonatomic,strong) UIWindow* window;
#ifdef RF_TEST_PALETTE_INTERACTION
@property(nonatomic,strong) RFControls* paletteFixture;
@property(nonatomic,strong) UILabel* paletteStatus;
@property(nonatomic,strong) NSTimer* paletteTimer;
#endif
#ifdef RF_TEST_TEXT_INTERACTION
@property(nonatomic,strong) NSString* fixtureText;
@property(nonatomic,strong) UILabel* fixtureStatus;
@property(nonatomic,strong) NSMutableArray* fixtureCommits;
@property(nonatomic,strong) NSMutableArray* fixtureEvents;
#endif
@end
@implementation App

#ifdef RF_TEST_PORTRAITS
- (void)runPortraits {
 NSMutableDictionary* result=[NSMutableDictionary dictionary];
 @try {
  [NSUserDefaults.standardUserDefaults removeObjectForKey:kPreferences];
  TestControls* c=[[TestControls alloc]initWithWindow:nullptr frame:self.window.bounds];
  c.gameView=self.window.rootViewController.view;[self.window addSubview:c];c.gameplayVisible=YES;
  c.preferences[@"hideControls"]=@YES;[c save];[c layoutIfNeeded];
  portraits::Snapshot sample;sample.ui=0x1000;sample.born=portraits::now();sample.frames[0]={0x2000,{.08,.2,.13,.27}};sample.frames[7]={0x3000,{.08,.4,.13,.47}};portraits::publish(sample);
  TestHeldGesture* g=[[TestHeldGesture alloc]initWithOwner:c];c.gameGesture=g;[self.window addGestureRecognizer:g];
  TestFinger* finger=[TestFinger new];finger.point=[c portraitPoint:portraits::center(sample.frames[0].rect)];
  Check([c portraitAt:finger.point]==0,@"UIKit hero hit independent of hidden shortcuts");
  Check([self.window hitTest:finger.point withEvent:nil]!=c,@"native portrait is on game touch surface");
  c.commandMode=YES;gestureTrace.clear();[g touchesBegan:[NSSet setWithObject:finger] withEvent:nil];[g touchesEnded:[NSSet setWithObject:finger] withEvent:nil];
  Check(gestureTrace.size()==3&&gestureTrace[1].code==SDL_BUTTON_LEFT,@"UIKit portrait tap remains left selection");
  [g reset];gestureTrace.clear();[g touchesBegan:[NSSet setWithObject:finger] withEvent:nil];
  dispatch_after(dispatch_time(DISPATCH_TIME_NOW,650*NSEC_PER_MSEC),dispatch_get_main_queue(),^{
   @try {
    auto fresh=sample;fresh.born=portraits::now();portraits::publish(fresh);
    finger.point=CGPointMake(finger.point.x+120,finger.point.y+50);[g touchesMoved:[NSSet setWithObject:finger] withEvent:nil];[g touchesEnded:[NSSet setWithObject:finger] withEvent:nil];
    NSArray* position=c.preferences[@"positions"][@"portrait.hero.0"];
    Check(gestureTrace.empty()&&position,@"UIKit actual hold timer drags without game click");
    auto expected=[c displayPoint:finger.point];Check(expected&&std::abs([position[0] doubleValue]-expected->x)<.0001,@"UIKit normalized portrait saved at drop");
    RFControls* restored=[[RFControls alloc]initWithWindow:nullptr frame:self.window.bounds];
    Check([restored.preferences[@"positions"][@"portrait.hero.0"] isEqual:position],@"UIKit saved position survives overlay recreation");
    c.preferences[@"hideHUD"]=@YES;[c save];
    hud::published=hud::layout({0,.04,1,1},{.01,.76,.18,.99},{.78,.16,.96,.40},1600,1200);
    [c movePortrait:0 point:[c portraitPoint:{.87,.28}] frame:fresh.frames[0].rect save:YES];
    auto relocated=portraits::savedTargets()[0];
    Check(relocated&&(relocated->x+.025<=.78||relocated->x-.025>=.96||relocated->y+.035<=.16||relocated->y-.035>=.40),@"UIKit portrait drop avoids detached minimap");
    finger.point=[c portraitPoint:portraits::center(fresh.frames[7].rect)];Check([c portraitAt:finger.point]==7,@"UIKit idle worker stays available with bottom HUD hidden");
    [g reset];gestureTrace.clear();[g touchesBegan:[NSSet setWithObject:finger] withEvent:nil];
    [g touchesCancelled:[NSSet setWithObject:finger] withEvent:nil];Check(gestureTrace.empty(),@"UIKit cancelled worker does not select");
    [c.preferences[@"positions"] removeAllObjects];[c save];Check(!portraits::savedTargets()[0],@"UIKit recommended positions restore original native targets");
    result[@"passed"]=@YES;result[@"production_portrait_gestures"]=@YES;result[@"physical_device_tested"]=@NO;result[@"game_runtime_tested"]=@NO;result[@"touch_delivery"]=@"synthetic UITouch, production UIKit recognizer and timer";
   }@catch(NSException* e){result[@"passed"]=@NO;result[@"failure"]=e.reason;}
   [self.window removeGestureRecognizer:g];c.gameGesture=nil;portraits::publish({});hud::published={};[self writeResult:result];
  });
 }@catch(NSException* e){result[@"passed"]=@NO;result[@"failure"]=e.reason;[self writeResult:result];}
}
#endif
- (void)writeResult:(NSDictionary*)result {
 NSData* json=[NSJSONSerialization dataWithJSONObject:result options:NSJSONWritingPrettyPrinted error:nil];
 [json writeToFile:[NSHomeDirectory() stringByAppendingString:@"/Documents/result.json"] atomically:YES];
}
#ifdef RF_TEST_PALETTE_INTERACTION
- (void)pollPaletteFixture {
 RFControls* c=self.paletteFixture;
 NSDictionary* status=@{@"offset":@(c.paletteScroll.contentOffset.y),
  @"preferences":c.preferences,@"preview":@(c.editPreview!=nil),
  @"selectHidden":@(c.buttons[@"select"].hidden),
  @"selectX":@(c.buttons[@"select"].center.x),@"selectY":@(c.buttons[@"select"].center.y)};
 self.paletteStatus.accessibilityValue=[[NSString alloc]initWithData:[NSJSONSerialization dataWithJSONObject:status options:NSJSONWritingSortedKeys error:nil] encoding:NSUTF8StringEncoding];
}
- (void)finishPaletteFixture {
 [self.paletteTimer invalidate];[self pollPaletteFixture];
 [self writeResult:@{@"passed":@YES,@"production_palette_gestures":@YES,
  @"game_runtime_tested":@NO,@"physical_device_tested":@NO}];
}
- (void)runPaletteInteraction {
 [NSUserDefaults.standardUserDefaults removeObjectForKey:kPreferences];
 RFControls* c=[[RFControls alloc]initWithWindow:nullptr frame:self.window.bounds];
 self.paletteFixture=c;[self.window addSubview:c];c.gameplayVisible=YES;
 c.preferences[@"language"]=[NSLocale.preferredLanguages.firstObject hasPrefix:@"zh"]?@"zh":@"en";
 [c setControl:@"select" visible:NO];[c startEdit];[c layoutIfNeeded];
 self.paletteStatus=[[UILabel alloc]initWithFrame:CGRectMake(140,80,300,30)];
 self.paletteStatus.text=@"Palette gesture fixture";self.paletteStatus.accessibilityIdentifier=@"rf.fixture.palette.status";
 [self.window addSubview:self.paletteStatus];
 UIButton* finish=[UIButton buttonWithType:UIButtonTypeSystem];finish.frame=CGRectMake(460,80,150,44);
 [finish setTitle:@"Finish fixture" forState:UIControlStateNormal];finish.accessibilityIdentifier=@"rf.fixture.palette.finish";
 [finish addTarget:self action:@selector(finishPaletteFixture) forControlEvents:UIControlEventTouchUpInside];[self.window addSubview:finish];
 [self pollPaletteFixture];self.paletteTimer=[NSTimer scheduledTimerWithTimeInterval:.05 target:self selector:@selector(pollPaletteFixture) userInfo:nil repeats:YES];
}
#endif
#ifdef RF_TEST_HARDWARE_REFRESH
- (void)runHardwareRefresh {
 NSMutableDictionary* result=[NSMutableDictionary dictionary];
 Method keyboard=class_getClassMethod(GCKeyboard.class,@selector(coalescedKeyboard));
 Method mice=class_getClassMethod(GCMouse.class,@selector(mice));
 IMP savedKeyboard=method_setImplementation(keyboard,reinterpret_cast<IMP>(FixtureKeyboard));
 IMP savedMice=method_setImplementation(mice,reinterpret_cast<IMP>(FixtureMice));
 Method layout=class_getInstanceMethod(RFControls.class,@selector(layoutSubviews));
 fixtureLayout=method_setImplementation(layout,reinterpret_cast<IMP>(CountLayout));
 @try {
  [NSUserDefaults.standardUserDefaults removeObjectForKey:kPreferences];
  installed=true;overlays=[NSMutableDictionary dictionary];
  layout_test::refreshWindow=(__bridge void*)self.window;layout_test::liveWindow=true;
  layout_test::refreshMap=true;layout_test::refreshUserControl=true;fixtureKeyboard=false;fixtureMouse=false;
  Refresh();RFControls* c=overlays[@1];[c layoutIfNeeded];
  c.preferences[@"language"]=[NSLocale.preferredLanguages.firstObject hasPrefix:@"zh"]?@"zh":@"en";
  Check(c&&c.gameplayVisible&&!c.hidden&&!c.gear.hidden&&c.gameGesture.enabled,@"refresh creates active map controls and gesture");
  const auto warmLayouts=fixtureLayoutCalls;
  for(unsigned i=0;i<12;++i){Refresh();[c layoutIfNeeded];}
  result[@"idle_refresh_layouts"]=@(fixtureLayoutCalls-warmLayouts);
  Check(fixtureLayoutCalls==warmLayouts,@"unchanged periodic refresh leaves control layout clean");
  layout_test::keyEdges.clear();[c sendKey:SDL_SCANCODE_LCTRL down:YES];
  layout_test::refreshUserControl=false;Refresh();[c layoutIfNeeded];
  Check(c.hidden&&!c.gameplayVisible&&c.gameGesture.enabled,@"cinematic hides shortcuts while retaining the skip gesture surface");
  Check(layout_test::keyEdges.size()==2&&layout_test::keyEdges[1].type==SDL_EVENT_KEY_UP,@"cinematic transition releases held input");
  layout_test::refreshUserControl=true;Refresh();[c layoutIfNeeded];
  Check(!c.hidden&&c.gameplayVisible&&!c.gear.hidden,@"user control restoration reactivates map shortcuts");
  const auto beforeProjection=fixtureLayoutCalls;
  const auto savedPresentation=layout_test::presentation;
  layout_test::presentation.rect.top+=layout_test::presentation.out_h/8;
  const CGFloat gearTop=CGRectGetMinY(c.gear.frame);
  Refresh();[c layoutIfNeeded];
  Check(fixtureLayoutCalls==beforeProjection+1&&CGRectGetMinY(c.gear.frame)>gearTop,@"presentation change moves settings below the upkeep strip");
  layout_test::presentation=savedPresentation;
  Refresh();[c layoutIfNeeded];
  for(unsigned mode: {1u,2u,3u,0u}){
   // A connection transition must release a held key before shortcuts vanish.
   layout_test::keyEdges.clear();[c sendKey:SDL_SCANCODE_LCTRL down:YES];
   fixtureKeyboard=mode&1;fixtureMouse=mode&2;
   Refresh();[c layoutIfNeeded];
   Check(c.hardwareKeyboard==fixtureKeyboard&&c.hardwareMouse==fixtureMouse,@"refresh observes both GameController connection boundaries");
   Check(!c.hidden&&!c.gear.hidden&&[c hitTest:c.gear.center withEvent:nil]==c.gear,@"refresh preserves hittable settings with hardware");
   Check(c.gameGesture.enabled,@"hardware preserves direct finger gesture surface");
   Check(layout_test::keyEdges.size()==2&&layout_test::keyEdges[1].type==SDL_EVENT_KEY_UP&&layout_test::keyEdges[1].key.scancode==SDL_SCANCODE_LCTRL,@"hardware transition releases held modifier exactly once");
   for(UIButton* button in c.buttons.allValues){
    if(mode)Check(button.hidden,@"refresh hides all virtual shortcuts with keyboard or mouse");
   }
   if(mode){
    Check(c.collapse.hidden,@"refresh hides collapse with hardware");
    c.preferences[@"showWithHardware"]=@YES;Refresh();[c layoutIfNeeded];
    Check(!c.buttons[@"chat"].hidden,@"refresh respects explicit show-with-hardware override");
    c.preferences[@"showWithHardware"]=@NO;Refresh();[c layoutIfNeeded];
    Check(c.buttons[@"chat"].hidden,@"refresh reapplies hardware default after override removed");
    Screen(self.window,@"hardware-connected");
   }else{
    Check(!c.buttons[@"chat"].hidden&&!c.collapse.hidden,@"disconnect restores default touch shortcuts");
    Screen(self.window,@"hardware-disconnected");
   }
  }
  layout_test::refreshMap=false;Refresh();[c layoutIfNeeded];
  Check(c.hidden&&!c.gameplayVisible,@"menu hides game shortcuts after hardware disconnect");
  result[@"passed"]=@YES;result[@"production_refresh"]=@YES;
  result[@"physical_device_tested"]=@NO;result[@"game_runtime_tested"]=@NO;
  result[@"connection_states"]=@[@"keyboard",@"mouse",@"both",@"none"];
 }@catch(NSException* e){result[@"passed"]=@NO;result[@"failure"]=e.reason?:e.name;}
 @finally {
  installed=false;layout_test::refreshWindow=nullptr;layout_test::liveWindow=false;
  for(RFControls* c in overlays.allValues){[c releaseInputs];[c.gameGesture.view removeGestureRecognizer:c.gameGesture];[c removeFromSuperview];}
  [overlays removeAllObjects];method_setImplementation(keyboard,savedKeyboard);method_setImplementation(mice,savedMice);method_setImplementation(layout,fixtureLayout);
 }
 [self writeResult:result];
}
#endif
#ifdef RF_TEST_TEXT_PROMPT
- (void)runTextPrompt {
 NSMutableDictionary* result=[NSMutableDictionary dictionary];
 TestControls* c=[[TestControls alloc]initWithWindow:reinterpret_cast<SDL_Window*>(1) frame:self.window.bounds];
 [self.window addSubview:c];c.preferences[@"language"]=[NSLocale.preferredLanguages.firstObject hasPrefix:@"zh"]?@"zh":@"en";
 overlays=[NSMutableDictionary dictionaryWithObject:c forKey:@1];layout_test::liveWindow=true;
 const auto token=gameTextSession.open(0x1234,"NukeHour",8);
 ShowGameText(token,"NukeHour",8);
 dispatch_after(dispatch_time(DISPATCH_TIME_NOW,NSEC_PER_SEC),dispatch_get_main_queue(),^{
  @try {
   UIAlertController* prompt=(UIAlertController*)self.window.rootViewController.presentedViewController;
   Check([prompt isKindOfClass:UIAlertController.class],@"production game text prompt presented");
   UITextField* field=prompt.textFields.firstObject;
   Check(field.isFirstResponder&&[field.text isEqual:@"NukeHour"],@"production text field focuses with original name");
   UIAlertAction* done=prompt.actions.lastObject;
   Check(done.enabled,@"valid original name enables Done");
   result[@"validation_observations"]=[NSMutableArray array];
   for(NSString* invalid in @[@"",@"123456789",@"😀"]){
    field.text=invalid;[field sendActionsForControlEvents:UIControlEventEditingChanged];
    [result[@"validation_observations"] addObject:@{@"assigned":invalid,@"field":field.text?:@"",@"done":@(done.enabled)}];
    Check(!done.enabled,[NSString stringWithFormat:@"production text prompt rejects invalid or oversized input: %@",invalid]);
   }
   // UITextField normalizes line breaks to spaces before EditingChanged.
   // The raw encoder rejects controls in its separate host regression.
   field.text=@"A\nB";[field sendActionsForControlEvents:UIControlEventEditingChanged];
   Check([field.text isEqual:@"A B"]&&done.enabled,@"single-line UIKit normalizes newline before validation");
   field.text=@"Hero";[field sendActionsForControlEvents:UIControlEventEditingChanged];
   Check(done.enabled&&field.isFirstResponder,@"production text prompt accepts valid edit and retains focus");
   Check(!gameTextSession.take(),@"editing text does not commit before Done");
   Screen(self.window,@"text-prompt");
   result[@"passed"]=@YES;result[@"production_native_text_prompt"]=@YES;
   result[@"focused_field"]=@YES;result[@"game_runtime_tested"]=@NO;
   result[@"software_keyboard_visibility_tested"]=@NO;
  }@catch(NSException* e){result[@"passed"]=@NO;result[@"failure"]=e.reason?:e.name;}
  gameTextSession.reset();layout_test::liveWindow=false;
  [self writeResult:result];
 });
}
#endif
#ifdef RF_TEST_TEXT_INTERACTION
- (void)recordFixtureEvent:(NSDictionary*)event {
 [self.fixtureEvents addObject:event];
 NSData* json=[NSJSONSerialization dataWithJSONObject:self.fixtureEvents options:NSJSONWritingPrettyPrinted error:nil];
 [json writeToFile:[NSHomeDirectory() stringByAppendingString:@"/Documents/text-events.json"] atomically:YES];
}
- (void)openFixtureText {
 [self recordFixtureEvent:@{@"kind":@"open",@"keyboard":@(GCKeyboard.coalescedKeyboard!=nil),
  @"presented":self.window.rootViewController.presentedViewController.description?:@"none",
  @"value":self.fixtureText}];
 const std::string value=self.fixtureText.UTF8String;
 ShowGameText(gameTextSession.open(0x1234,value,8),value,8);
 dispatch_async(dispatch_get_main_queue(),^{
  [self recordFixtureEvent:@{@"kind":@"after-dispatch",@"keyboard":@(GCKeyboard.coalescedKeyboard!=nil),
   @"presented":self.window.rootViewController.presentedViewController.description?:@"none",
   @"window":@(SDL_GetKeyboardFocus()!=nullptr)}];
 });
}
- (void)pollFixtureText {
 if(auto commit=gameTextSession.take()){
  NSString* before=[NSString stringWithUTF8String:commit->before.c_str()];
  NSString* after=[NSString stringWithUTF8String:commit->after.c_str()];
  [self.fixtureCommits addObject:@{@"field":@(commit->field),@"before":before,@"after":after}];
  [self recordFixtureEvent:@{@"kind":@"commit",@"before":before,@"after":after}];
  self.fixtureText=after;
  self.fixtureStatus.text=[NSString stringWithFormat:@"%lu:%@:%@",(unsigned long)self.fixtureCommits.count,before,after];
  if(self.fixtureCommits.count==3){
   BOOL ok=[self.fixtureCommits[0][@"after"] isEqual:@"NukeHour"]&&
    [self.fixtureCommits[1][@"after"] isEqual:@"Hero"]&&
    [self.fixtureCommits[2][@"before"] isEqual:@"Hero"]&&
    [self.fixtureCommits[2][@"after"] isEqual:@"Hero"];
   [self writeResult:@{@"passed":@(ok),@"commits":self.fixtureCommits,
    @"production_native_text_prompt":@YES,@"game_runtime_tested":@NO,
    @"physical_keyboard_presence_fixture":@YES}];
   return;
  }
 }
 dispatch_after(dispatch_time(DISPATCH_TIME_NOW,NSEC_PER_SEC/20),dispatch_get_main_queue(),^{[self pollFixtureText];});
}
#ifdef RF_TEST_CHAT_INTERACTION
- (void)pollChatEvents {
 std::string bytes,edges;NSMutableArray* records=[NSMutableArray array];
 for(const auto& event:layout_test::inputEvents){
  SDL_WindowID window=0;unsigned byte=0;
  if(recomp::hle::DecodeNativeTextByte(event,&window,&byte)){
   bytes+=char(byte);edges+=char(byte);[records addObject:@{@"byte":@(byte),@"window":@(window)}];
  }else if(event.type==SDL_EVENT_KEY_DOWN||event.type==SDL_EVENT_KEY_UP){
   edges+=event.key.scancode==SDL_SCANCODE_RETURN?"R":event.key.scancode==SDL_SCANCODE_ESCAPE?"E":"?";
   edges+=event.type==SDL_EVENT_KEY_DOWN?"+":"-";
   [records addObject:@{@"scan":@(event.key.scancode),@"down":@(event.type==SDL_EVENT_KEY_DOWN),@"window":@(event.key.windowID)}];
  }
 }
 self.fixtureStatus.text=[NSString stringWithFormat:@"%lu:%s",(unsigned long)records.count,bytes.c_str()];
#ifdef RF_TEST_CHAT_EDGE_CASES
 if(records.count>=9){
  const bool ok=edges=="R+R-E+E-R+R-AE+E-";
  [self writeResult:@{@"passed":@(ok),@"failure":ok?@"":@"chat rejected byte cancels without submit",
   @"events":records,@"production_chat_prompt":@YES,@"chat_guards":@YES,@"game_runtime_tested":@NO}];return;
 }
#else
 if(records.count>=16){
  [self recordFixtureEvent:@{@"edges":@(edges.c_str()),@"events":records}];
  [self writeResult:@{@"passed":@(edges=="R+R-E+E-R+R-NukeHourR+R-"),
   @"failure":edges=="R+R-E+E-R+R-NukeHourR+R-"?@"":@"chat ordered Return Escape bytes Return",
   @"production_chat_prompt":@YES,
   @"events":records,@"game_runtime_tested":@NO}];return;
 }
#endif
 dispatch_after(dispatch_time(DISPATCH_TIME_NOW,NSEC_PER_SEC/20),dispatch_get_main_queue(),^{[self pollChatEvents];});
}
- (void)runChatInteraction {
 method_setImplementation(class_getClassMethod(GCKeyboard.class,@selector(coalescedKeyboard)),reinterpret_cast<IMP>(FixtureNoHardwareKeyboard));
 [NSUserDefaults.standardUserDefaults removeObjectForKey:kPreferences];
 TestControls* c=[[TestControls alloc]initWithWindow:reinterpret_cast<SDL_Window*>(1) frame:self.window.bounds];
 [self.window addSubview:c];c.gameplayVisible=YES;
 c.preferences[@"language"]=[NSLocale.preferredLanguages.firstObject hasPrefix:@"zh"]?@"zh":@"en";
 overlays=[NSMutableDictionary dictionaryWithObject:c forKey:@1];layout_test::liveWindow=true;
 layout_test::inputEvents.clear();self.fixtureEvents=[NSMutableArray array];
 self.fixtureStatus=[[UILabel alloc]initWithFrame:CGRectMake(100,150,600,60)];
 self.fixtureStatus.accessibilityIdentifier=@"rf.fixture.text.status";self.fixtureStatus.text=@"0:";
 [self.window addSubview:self.fixtureStatus];[c layoutIfNeeded];
#ifdef RF_TEST_CHAT_EDGE_CASES
 @try {
  layout_test::liveWindow=false;[c presentTextInput:YES];
  Check(layout_test::inputEvents.empty()&&!self.window.rootViewController.presentedViewController,@"chat dead-window guard emits no Return");
  layout_test::liveWindow=true;
 }@catch(NSException* e){[self writeResult:@{@"passed":@NO,@"failure":e.reason}];return;}
 UIViewController* blocker=[UIViewController new];blocker.view.backgroundColor=UIColor.grayColor;
 [self.window.rootViewController presentViewController:blocker animated:NO completion:^{
  @try {
   [c presentTextInput:YES];
   Check(layout_test::inputEvents.empty()&&self.window.rootViewController.presentedViewController==blocker,@"chat modal guard emits no Return");
  }@catch(NSException* e){[self writeResult:@{@"passed":@NO,@"failure":e.reason}];return;}
  [blocker dismissViewControllerAnimated:NO completion:^{[self pollChatEvents];}];
 }];
#else
 [self pollChatEvents];
#endif
}
#endif
- (void)runTextInteraction {
 method_setImplementation(class_getClassMethod(GCKeyboard.class,@selector(coalescedKeyboard)),
  reinterpret_cast<IMP>(FixtureNoHardwareKeyboard));
 [NSUserDefaults.standardUserDefaults removeObjectForKey:kPreferences];
 TestControls* c=[[TestControls alloc]initWithWindow:reinterpret_cast<SDL_Window*>(1) frame:self.window.bounds];
 [self.window addSubview:c];c.preferences[@"language"]=[NSLocale.preferredLanguages.firstObject hasPrefix:@"zh"]?@"zh":@"en";
 overlays=[NSMutableDictionary dictionaryWithObject:c forKey:@1];layout_test::liveWindow=true;
 self.fixtureText=@"NukeHour";self.fixtureCommits=[NSMutableArray array];self.fixtureEvents=[NSMutableArray array];
 self.fixtureStatus=[[UILabel alloc]initWithFrame:CGRectMake(100,150,600,60)];
 self.fixtureStatus.accessibilityIdentifier=@"rf.fixture.text.status";
 self.fixtureStatus.text=@"0";[self.window addSubview:self.fixtureStatus];
 UIButton* reopen=[UIButton buttonWithType:UIButtonTypeSystem];reopen.frame=CGRectMake(100,220,250,60);
 [reopen setTitle:@"Reopen fixture editor" forState:UIControlStateNormal];reopen.accessibilityIdentifier=@"rf.fixture.text.reopen";
 [reopen addTarget:self action:@selector(openFixtureText) forControlEvents:UIControlEventTouchUpInside];
 [self.window addSubview:reopen];[self openFixtureText];[self pollFixtureText];
}
#endif
#ifdef RF_TEST_HERO_SKILLS
- (void)runHeroSkills {
 NSMutableDictionary* result=[NSMutableDictionary dictionary];
 @try {
  [NSUserDefaults.standardUserDefaults removeObjectForKey:kPreferences];
  TestControls* c=[[TestControls alloc]initWithWindow:nullptr frame:self.window.bounds];[self.window addSubview:c];
  c.gameView=self.window.rootViewController.view;c.gameplayVisible=YES;c.preferences[@"language"]=[NSLocale.preferredLanguages.firstObject hasPrefix:@"zh"]?@"zh":@"en";
  UIImage* solid=[[[UIGraphicsImageRenderer alloc]initWithSize:CGSizeMake(64,64)] imageWithActions:^(UIGraphicsImageRendererContext*){[UIColor.redColor setFill];UIRectFill(CGRectMake(0,0,64,64));}];
  UIImage* filled=RFCircularArtwork(solid,CGSizeMake(64,64),UIColor.greenColor,UIColor.blackColor,NO);
  uint8_t fillPixels[64*64*4]{};CGColorSpaceRef fillSpace=CGColorSpaceCreateDeviceRGB();CGContextRef fillContext=CGBitmapContextCreate(fillPixels,64,64,8,256,fillSpace,kCGImageAlphaPremultipliedLast);CGContextDrawImage(fillContext,CGRectMake(0,0,64,64),filled.CGImage);CGContextRelease(fillContext);CGColorSpaceRelease(fillSpace);
  Check(fillPixels[(32*64+6)*4]>200,@"spell art fills circular well without an inset square");
  auto hero=std::make_shared<popup::Snapshot>(*Fixture(@"worker"));hero->hero=true;hero->world={0,.06,1,.72};hero->heroOrigin=popup::Point{.5,.4};
  hero->state.selection.count=1;hero->state.selection.units[0]={0x7000,21,42};
  for(unsigned i=0;i<12;++i){hero->state.cells[i].visible=i>=8;hero->state.cells[i].words[10]=i+1;hero->state.cells[i].command[2]=852100+i;}
  layout_test::frame=hero;[c updateCommandPopup];[c layoutIfNeeded];[c updateCommandPopup];
  Check(c.heroDock&&!c.heroDock.hidden,@"single selected hero automatically exposes real ability dock");
  Check(!c.commandPopup,@"hero dock avoids duplicate overhead grid");
  Check(c.heroDock.buttons.count==4,@"hero dock retains four available original skill slots");
  // A stable display tick must not invalidate the entire control tree. Reordering
  // hero/utility siblings used to oscillate on every tick and layout callback.
  for(unsigned i=0;i<4;++i){[c updateCommandPopup];[c layoutIfNeeded];}
  const unsigned stableLayouts=c.fullLayoutCount;
  portraits::Snapshot protectedUI;protectedUI.ui=0x1000;protectedUI.born=portraits::now();
  protectedUI.frames[0]={0x2000,{.04,.14,.10,.22}};portraits::publish(protectedUI);
  [c updateCommandPopup];[c layoutIfNeeded];
  const unsigned stableProjections=c.reservedProjectionCount;
  const unsigned protectedLayouts=c.fullLayoutCount;
  for(unsigned i=0;i<120;++i){protectedUI.born=portraits::now();portraits::publish(protectedUI);[c updateCommandPopup];[c layoutIfNeeded];}
  result[@"stable_120_reserved_projections"]=@(c.reservedProjectionCount-stableProjections);
  Check(c.reservedProjectionCount==stableProjections,@"stable portrait geometry avoids repeated reserved projections");
  Check(c.fullLayoutCount==protectedLayouts,@"stable protected portraits do not relayout all controls");
  const auto oldPresentation=layout_test::presentation;const auto oldHUD=hud::current();
  const auto oldTop=hud::consoleTop.load();
  auto reserve=[&]{return [c reservedControlRects];};
  auto beforeReserve=reserve();unsigned beforeProjection=c.reservedProjectionCount;
  protectedUI.frames[0].rect.left+=.02;protectedUI.frames[0].rect.right+=.02;portraits::publish(protectedUI);
  auto movedReserve=reserve();
  Check(movedReserve[1].x>beforeReserve[1].x&&c.reservedProjectionCount>beforeProjection,@"relocated portrait invalidates reserved geometry");
  beforeProjection=c.reservedProjectionCount;++protectedUI.frames[0].object;portraits::publish(protectedUI);reserve();
  Check(c.reservedProjectionCount>beforeProjection,@"replaced portrait identity invalidates reserved geometry");
  beforeProjection=c.reservedProjectionCount;++protectedUI.ui;portraits::publish(protectedUI);reserve();
  Check(c.reservedProjectionCount>beforeProjection,@"new map UI invalidates reserved geometry");
  portraits::publish({});auto stalledReserve=reserve();beforeProjection=c.reservedProjectionCount;reserve();
  Check(stalledReserve[1].x==movedReserve[1].x&&c.reservedProjectionCount==beforeProjection,@"stalled portraits retain protection without repeated projections");
  hud::consoleTop.store(.62);auto lowerConsole=reserve();
  Check(lowerConsole.back().y<stalledReserve.back().y&&lowerConsole[1].x==stalledReserve[1].x,@"console boundary changes during a portrait stall");
  hud::consoleTop.store(oldTop);portraits::publish(protectedUI);beforeReserve=reserve();
  c.useFixtureInsets=YES;c.fixtureInsets=UIEdgeInsetsMake(0,24,0,0);auto insetReserve=reserve();
  Check(insetReserve[0].x==34,@"safe area invalidates reserved geometry");
  c.useFixtureInsets=NO;beforeReserve=reserve();
  layout_test::presentation.rect.top+=60;auto projectedReserve=reserve();
  Check(projectedReserve[1].y>beforeReserve[1].y,@"presentation invalidates reserved geometry");
  layout_test::presentation=oldPresentation;beforeReserve=reserve();
  layout_test::presentation.src_w*=2;auto wideReserve=reserve();
  Check(wideReserve.back().w<beforeReserve.back().w,@"source aspect invalidates native console reservation");
  layout_test::presentation=oldPresentation;beforeReserve=reserve();
  const auto oldTransform=c.gameView.transform;c.gameView.transform=CGAffineTransformTranslate(oldTransform,13,7);
  auto translatedReserve=reserve();
  Check(std::abs(translatedReserve[1].x-beforeReserve[1].x-13)<.01,@"game view transform invalidates reserved geometry");
  c.gameView.transform=oldTransform;beforeReserve=reserve();
  hud::published.active=true;hud::published.sidebar=false;auto hiddenReserve=reserve();
  Check(hiddenReserve.size()+1==beforeReserve.size(),@"hidden HUD removes native console reservation");
  hud::published.sidebar=true;hud::published.sidebarBounds={.8,.12,.98,.9};auto sidebarReserve=reserve();
  Check(sidebarReserve.size()==beforeReserve.size()&&sidebarReserve.back().w<beforeReserve.back().w,@"sidebar bounds invalidate reserved geometry");
  hud::published.sidebarBounds.left=.7;auto resizedSidebar=reserve();
  Check(resizedSidebar.back().w>sidebarReserve.back().w,@"sidebar resize invalidates reserved geometry");
  hud::published=oldHUD;c.gameplayVisible=NO;
  Check(reserve().size()==1,@"leaving game removes gameplay reservations");
  c.gameplayVisible=YES;portraits::publish(protectedUI);reserve();
  // Publishing no portrait clears this fixture for the remaining layout cases.
  protectedUI.frames={};protectedUI.born=portraits::now();portraits::publish(protectedUI);[c updateCommandPopup];[c layoutIfNeeded];
  const unsigned restoredLayouts=c.fullLayoutCount;
  for(unsigned i=0;i<120;++i){[c updateCommandPopup];[c layoutIfNeeded];}
  Check(c.fullLayoutCount==restoredLayouts&&restoredLayouts>=stableLayouts,@"stable hero ticks do not relayout all controls");
  Check([c.subviews indexOfObject:c.heroDock]<[c.subviews indexOfObject:c.gear],@"settings stay above live hero skills");

  c.preferences[@"popupWithHUD"]=@YES;c.preferences[@"popupAutoHide"]=@NO;
  layout_test::frame=Fixture(@"worker");
  for(unsigned i=0;i<4;++i){[c updateCommandPopup];[c layoutIfNeeded];}
  Check(c.commandPopup&&!c.commandPopup.hidden,@"worker grid available for stable layout test");
  const unsigned workerLayouts=c.fullLayoutCount;
  for(unsigned i=0;i<120;++i){[c updateCommandPopup];[c layoutIfNeeded];}
  Check(c.fullLayoutCount==workerLayouts,@"stable worker ticks do not relayout all controls");
  Check([c.subviews indexOfObject:c.commandPopup]<[c.subviews indexOfObject:c.gear],@"settings stay above worker commands");
  layout_test::frame=hero;[c updateCommandPopup];[c layoutIfNeeded];[c updateCommandPopup];
  // Independent saved sizes must not invalidate every display tick, nor let
  // an edit to a non-first button keep its old raster forever.
  RFHeroSkillDock* cacheDock=c.heroDock;
  NSArray* savedPositions=cacheDock.positions;
  NSMutableArray* sized=[savedPositions mutableCopy];
  for(NSUInteger i=0;i<sized.count;++i){CGRect r=[sized[i] CGRectValue];r.size=CGSizeMake(71+i,71+i);sized[i]=[NSValue valueWithCGRect:r];}
  cacheDock.positions=sized;
  auto showCached=[&]{[cacheDock showSnapshot:hero safe:[c safeRect] world:cacheDock.worldDisplay accent:c.accent surface:c.surface];};
  showCached();UIImage* cached=cacheDock.buttons[0].artwork;UIImage* secondArt=cacheDock.buttons[1].artwork;
  const auto refreshStart=CACurrentMediaTime();unsigned changedRasters=0;
  for(int tick=0;tick<120;++tick){UIImage* prior=cacheDock.buttons[0].artwork;showCached();changedRasters+=cacheDock.buttons[0].artwork!=prior;}
  result[@"hero_120_refresh_ms"]=@((CACurrentMediaTime()-refreshStart)*1000);
  result[@"hero_120_replaced_first_rasters"]=@(changedRasters);
  Check(cacheDock.buttons[0].artwork==cached&&cacheDock.buttons[1].artwork==secondArt,@"unchanged hero artwork reused across 120 display ticks");
  CGRect resized=[sized[1] CGRectValue];resized.size=CGSizeMake(84,84);sized[1]=[NSValue valueWithCGRect:resized];showCached();
  Check(cacheDock.buttons[0].artwork==cached&&cacheDock.buttons[1].artwork!=secondArt&&cacheDock.buttons[1].artwork.size.width==84,@"only resized hero button rerasterized");
  auto newer=std::make_shared<popup::Snapshot>(*hero);++newer->id;
  [cacheDock showSnapshot:newer safe:[c safeRect] world:cacheDock.worldDisplay accent:c.accent surface:c.surface];
  Check(cacheDock.buttons[0].artwork!=cached,@"fresh hero capture refreshes cooldown artwork");
  cached=cacheDock.buttons[0].artwork;
  [cacheDock showSnapshot:newer safe:[c safeRect] world:cacheDock.worldDisplay accent:UIColor.magentaColor surface:c.surface];
  Check(cacheDock.buttons[0].artwork!=cached,@"hero artwork refreshes on race theme change");
  cacheDock.positions=savedPositions;[c updateCommandPopup];
  RFJoystickButton* moveStick=(RFJoystickButton*)c.buttons[@"joystick"];
  Check(![c.preferences[@"heroMovement"] boolValue],@"camera stick remains default mode");
  moveStick.displacement=CGPointMake(1,0);[c joystickChanged:moveStick];
  Check(cameraStickSample.load()!=0,@"default mode still moves camera for hero");
  moveStick.displacement=CGPointZero;[c joystickChanged:moveStick];layout_test::frame=hero;[c updateCommandPopup];
  [c toggleSettings];c.settingsPage=5;[c buildSettings];[c layoutIfNeeded];
  RFSettingsToggle* heroOption=(RFSettingsToggle*)Find(c.panel,@"rf.touch.option.heroMovement");
  Check(heroOption&&!heroOption.indicator.on,@"hero movement toggle exists and defaults off");
  Check([heroOption.titleLabel.text isEqual:[c text:@"英雄摇杆移动"]],@"hero movement setting uses selected language");
  [heroOption sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check([c.preferences[@"heroMovement"] boolValue]&&heroOption.indicator.on,@"settings toggle enables optional hero movement");
  [c toggleSettings];layout_test::frame=hero;[c updateCommandPopup];
  auto moveCount=layout_test::motionCalls;moveStick.displacement=CGPointMake(1,0);[c joystickChanged:moveStick];[c updateCommandPopup];
  Check(cameraStickSample.load()==0&&layout_test::motionCalls==moveCount+1&&layout_test::motionVector.x==1,@"optional hero stick sends movement without camera pan");
  Check(c.heroDock!=nil,@"moving hero retains live skill dock");
  moveStick.displacement=CGPointZero;[c joystickChanged:moveStick];[c updateCommandPopup];
  Check(layout_test::motionCalls==moveCount+2&&layout_test::motionVector.x==0&&layout_test::motionVector.y==0,@"neutral hero stick requests original Stop");
  moveStick.displacement=CGPointMake(1,0);[c joystickChanged:moveStick];[c updateCommandPopup];
  auto spellCount=layout_test::motionCalls;
  TestFinger* aimFinger=[TestFinger new];aimFinger.point=CGPointMake(24,20);aimFinger.time=1;
  RFHeroSkillButton* aimed=c.heroDock.buttons.firstObject;[aimed touchesBegan:[NSSet setWithObject:aimFinger] withEvent:nil];
  moveStick.displacement=CGPointMake(0,1);[c joystickChanged:moveStick];[c updateCommandPopup];
  moveStick.displacement=CGPointZero;[c joystickChanged:moveStick];[c updateCommandPopup];
  Check(layout_test::motionCalls==spellCount,@"skill gesture preempts move and release Stop");
  [aimed touchesCancelled:[NSSet setWithObject:aimFinger] withEvent:nil];
  TestControls* restored=[[TestControls alloc]initWithWindow:nullptr frame:self.window.bounds];
  Check([restored.preferences[@"heroMovement"] boolValue],@"hero movement option persists across overlay creation");
  [c toggleSettings];c.settingsPage=5;[c buildSettings];heroOption=(RFSettingsToggle*)Find(c.panel,@"rf.touch.option.heroMovement");
  [heroOption sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(![c.preferences[@"heroMovement"] boolValue],@"settings toggle restores original camera mode");
  [c toggleSettings];layout_test::frame=hero;[c updateCommandPopup];
  for(NSValue* bounds in @[[NSValue valueWithCGRect:self.window.bounds],[NSValue valueWithCGRect:CGRectMake(0,0,844,390)]]){
   c.frame=bounds.CGRectValue;[c setNeedsLayout];[c layoutIfNeeded];[c updateCommandPopup];
  for(NSUInteger i=0;i<c.heroDock.buttons.count;++i){RFHeroSkillButton* skill=c.heroDock.buttons[i];
   Check(Contains([c safeRect],skill.frame),@"hero skills remain inside safe area");
   for(NSUInteger j=0;j<i;++j){RFHeroSkillButton* other=c.heroDock.buttons[j];
    Check(hypot(skill.center.x-other.center.x,skill.center.y-other.center.y)>=(skill.bounds.size.width+other.bounds.size.width)/2+1,@"default hero skill circles have a visible gap");}
  }
  }
  c.frame=self.window.bounds;[c setNeedsLayout];[c layoutIfNeeded];[c updateCommandPopup];
  RFHeroSkillButton* b=c.heroDock.buttons.firstObject;
  Check(b.bounds.size.width>=48&&b.bounds.size.width==b.bounds.size.height,@"hero skills circular reachable targets");
  CheckRoundArtwork(b.artwork);
  Check(c.buttons[@"skillQ"].hidden,@"hero dock replaces generic fixed hotkeys");
  TestFinger* finger=[TestFinger new];finger.point=CGPointMake(24,20);finger.time=1;
  auto before=layout_test::queueCalls;[b touchesBegan:[NSSet setWithObject:finger] withEvent:nil];[b touchesEnded:[NSSet setWithObject:finger] withEvent:nil];
  Check(layout_test::queueCalls==before+1&&layout_test::queuedSlot==8&&layout_test::queuedButton==1&&!layout_test::queuedAim,@"hero tap dispatches actual skill slot");
  before=layout_test::queueCalls;[b touchesBegan:[NSSet setWithObject:finger] withEvent:nil];finger.point=CGPointMake(66,20);[b touchesMoved:[NSSet setWithObject:finger] withEvent:nil];
  Check(!c.heroDock.aimView.hidden,@"skill drag displays casting stick and reticle");Screen(self.window,@"hero-aim");
  auto movedHero=std::make_shared<popup::Snapshot>(*hero);movedHero->id++;movedHero->heroOrigin=popup::Point{.4,.4};
  const auto oldReticle=c.heroDock.aimView.target;layout_test::frame=movedHero;[c updateCommandPopup];
  Check(c.heroDock.aimView.target.x<oldReticle.x-1,@"stationary held aim follows updated hero and camera");
  const auto shownTarget=c.heroDock.aimView.target;const auto shownWorld=c.heroDock.worldDisplay;
  [b touchesEnded:[NSSet setWithObject:finger] withEvent:nil];
  Check(layout_test::queueCalls==before+1&&layout_test::queuedAim&&layout_test::queuedAim->x>.5,@"aim release queues target toward finger deflection");
  Check(fabs((shownTarget.x-shownWorld.origin.x)/shownWorld.size.width-layout_test::queuedAim->x)<.001,@"released skill target matches visible reticle");
  Check(!b.exclusiveTouch,@"skill aiming allows concurrent camera and action controls");
  Check(c.heroDock.aimView.hidden,@"aim visuals released after cast");
  TestFinger* second=[TestFinger new];TestFinger* third=[TestFinger new];
  before=layout_test::queueCalls;finger.point=CGPointMake(24,20);[b touchesBegan:[NSSet setWithObject:finger] withEvent:nil];[b touchesBegan:[NSSet setWithObject:second] withEvent:nil];[b touchesEnded:[NSSet setWithObjects:finger,second,nil] withEvent:nil];
  Check(layout_test::queueCalls==before,@"second finger cancels ability without casting");
  [b touchesBegan:[NSSet setWithObject:finger] withEvent:nil];[b touchesBegan:[NSSet setWithObject:second] withEvent:nil];
  [b touchesEnded:[NSSet setWithObject:second] withEvent:nil];[b touchesBegan:[NSSet setWithObject:third] withEvent:nil];[b touchesEnded:[NSSet setWithObject:third] withEvent:nil];
  Check(layout_test::queueCalls==before,@"multitouch stays cancelled until every contact lifts");[b touchesEnded:[NSSet setWithObject:finger] withEvent:nil];
  [b touchesBegan:[NSSet setWithObject:finger] withEvent:nil];[b touchesCancelled:[NSSet setWithObject:finger] withEvent:nil];[b touchesEnded:[NSSet setWithObject:finger] withEvent:nil];Check(layout_test::queueCalls==before,@"system cancellation never casts");
  [b touchesBegan:[NSSet setWithObject:finger] withEvent:nil];auto other=std::make_shared<popup::Snapshot>(*hero);other->id++;other->state.selection.units[0].generation++;layout_test::frame=other;[c updateCommandPopup];finger.point=CGPointMake(66,20);[b touchesEnded:[NSSet setWithObject:finger] withEvent:nil];Check(layout_test::queueCalls==before,@"selection change invalidates pressed skill");
  layout_test::frame=hero;[c updateCommandPopup];b=c.heroDock.buttons.firstObject;finger.point=CGPointMake(24,20);[b touchesBegan:[NSSet setWithObject:finger] withEvent:nil];[b inspect];[b touchesEnded:[NSSet setWithObject:finger] withEvent:nil];Check(layout_test::queuedButton==0&&layout_test::queueCalls==before+1,@"long press inspects without casting");
  before=layout_test::queueCalls;finger.point=CGPointMake(24,b.bounds.size.height-3);[b touchesBegan:[NSSet setWithObject:finger] withEvent:nil];finger.point=CGPointMake(finger.point.x,finger.point.y+32);[b touchesMoved:[NSSet setWithObject:finger] withEvent:nil];[b touchesEnded:[NSSet setWithObject:finger] withEvent:nil];Check(layout_test::queueCalls==before+1&&layout_test::queuedButton==3,@"lower chevron downward gesture retains autocast");
  c.preferences[@"skillAutoGesture"]=@"hold";[c updateCommandPopup];b=c.heroDock.buttons.firstObject;
  before=layout_test::queueCalls;finger.point=CGPointMake(24,20);[b touchesBegan:[NSSet setWithObject:finger] withEvent:nil];
  [b inspect];finger.point=CGPointMake(66,20);[b touchesMoved:[NSSet setWithObject:finger] withEvent:nil];[b touchesEnded:[NSSet setWithObject:finger] withEvent:nil];
  Check(layout_test::queueCalls==before+1&&layout_test::queuedButton==3&&c.heroDock.aimView.hidden,@"swapped hero hold autocasts once without reticle or release cast");
  before=layout_test::queueCalls;finger.point=CGPointMake(24,b.bounds.size.height-3);[b touchesBegan:[NSSet setWithObject:finger] withEvent:nil];finger.point=CGPointMake(finger.point.x,finger.point.y+32);
  [b touchesMoved:[NSSet setWithObject:finger] withEvent:nil];[b inspect];[b touchesEnded:[NSSet setWithObject:finger] withEvent:nil];
  Check(layout_test::queueCalls==before+1&&layout_test::queuedButton==0,@"swapped hero chevron inspects once");
  before=layout_test::queueCalls;finger.point=CGPointMake(24,b.bounds.size.height-3);[b touchesBegan:[NSSet setWithObject:finger] withEvent:nil];finger.point=CGPointMake(finger.point.x,finger.point.y+32);[b touchesEnded:[NSSet setWithObject:finger] withEvent:nil];
  Check(layout_test::queueCalls==before+1&&layout_test::queuedButton==0,@"final touch position recognizes downward inspection");
  before=layout_test::queueCalls;finger.point=CGPointMake(24,20);[b touchesBegan:[NSSet setWithObject:finger] withEvent:nil];finger.point=CGPointMake(finger.point.x,finger.point.y+32);[b touchesMoved:[NSSet setWithObject:finger] withEvent:nil];[b touchesEnded:[NSSet setWithObject:finger] withEvent:nil];
  Check(layout_test::queueCalls==before+1&&layout_test::queuedButton==1&&layout_test::queuedAim,@"swapped mapping preserves downward painting aim");
  c.preferences[@"skillAutoGesture"]=@"swipe";[c updateCommandPopup];
  for(NSInteger race=0;race<4;++race){c.detectedRace=race;c.preferences[@"race"]=@(race);[c setNeedsLayout];[c layoutIfNeeded];[c updateCommandPopup];CheckRoundArtwork(c.heroDock.buttons.firstObject.artwork);CheckRoundArtwork([c.buttons[@"attack"] backgroundImageForState:UIControlStateNormal]);}
  auto manyHero=std::make_shared<popup::Snapshot>(*hero);manyHero->id+=2;
  for(unsigned i=0;i<12;++i)manyHero->state.cells[i].visible=1;
  layout_test::frame=manyHero;c.frame=CGRectMake(0,0,844,390);[c setNeedsLayout];[c layoutIfNeeded];[c updateCommandPopup];[c layoutIfNeeded];[c updateCommandPopup];
  Check(c.buttons[@"skill5"]&&c.buttons[@"skill12"],@"all twelve hero skill positions participate in layout editor");
  Check(c.heroDock.buttons.count==12,@"extended hero command pages retain every ability");
  for(NSUInteger i=0;i<12;++i){RFHeroSkillButton* skill=c.heroDock.buttons[i];
   Check(Contains([c safeRect],skill.frame),@"extended hero skill circles remain inside phone safe area");
   for(NSUInteger j=0;j<i;++j){RFHeroSkillButton* other=c.heroDock.buttons[j];
    Check(hypot(skill.center.x-other.center.x,skill.center.y-other.center.y)>=(skill.bounds.size.width+other.bounds.size.width)/2+1,@"extended hero skill circles do not overlap");}
  }
  c.preferences[@"positions"][@"skill5"]=@[@.5,@.5];c.preferences[@"hiddenIcons"][@"skill12"]=@YES;[c validatePreferences];[c setNeedsLayout];[c layoutIfNeeded];[c updateCommandPopup];
  Check(c.heroDock.buttons.lastObject.hidden,@"extra hero skills respect individual saved hiding");
  b=c.heroDock.buttons.firstObject;finger.point=CGPointMake(24,20);[b touchesBegan:[NSSet setWithObject:finger] withEvent:nil];finger.point=CGPointMake(64,20);[b touchesMoved:[NSSet setWithObject:finger] withEvent:nil];[c updateCommandPopup];
  Check(!c.heroDock.aimView.hidden,@"hidden neighbor cannot erase active skill reticle");[b touchesCancelled:[NSSet setWithObject:finger] withEvent:nil];
  Check(![[c.buttons[@"skill5"] titleForState:UIControlStateNormal] containsString:@"null"],@"extra skill editor labels have valid localized ordinals");
  Check(fabs(c.heroDock.buttons[4].center.x-CGRectGetMidX([c safeRect]))<1&&fabs(c.heroDock.buttons[4].center.y-CGRectGetMidY([c safeRect]))<1,@"extra hero skill position survives validation and reaches dock");
  [c.preferences[@"positions"] removeObjectForKey:@"skill5"];[c.preferences[@"hiddenIcons"] removeObjectForKey:@"skill12"];
  layout_test::frame=hero;c.frame=self.window.bounds;[c setNeedsLayout];[c layoutIfNeeded];[c updateCommandPopup];
  Screen(self.window,@"hero-skills");
  c.preferences[@"opacity"]=@.55;[c updateCommandPopup];
  Check(fabs(c.heroDock.alpha-.55)<.001,@"hero dock respects saved button opacity");
  c.preferences[@"hiddenIcons"][@"skillQ"]=@YES;[c updateCommandPopup];
  Check(c.heroDock.buttons.firstObject.hidden,@"hidden skill preference applies to automatic hero dock");
  [c.preferences[@"hiddenIcons"] removeObjectForKey:@"skillQ"];
  c.collapsed=YES;[c updateCommandPopup];Check(!c.heroDock,@"hide all controls also hides automatic hero dock");
  c.collapsed=NO;c.preferences[@"groups"][@"3"]=@NO;[c updateCommandPopup];
  Check(!c.heroDock,@"explicit disabled skill group hides automatic hero dock");
  [c.preferences[@"groups"] removeObjectForKey:@"3"];[c updateCommandPopup];
  Check(c.heroDock!=nil,@"default smart hero dock returns without changing saved preferences");
  c.panel=[UIView new];[c updateCommandPopup];Check(!c.heroDock,@"settings suspends skill dock");c.panel=nil;
  [c updateCommandPopup];c.hardwareKeyboard=YES;[c updateCommandPopup];Check(!c.heroDock,@"keyboard suppresses touch skill dock");c.hardwareKeyboard=NO;
  layout_test::frame.reset();[c updateCommandPopup];Check(!c.heroDock,@"empty or nonhero selection hides skill dock");
  c.frame=CGRectMake(0,0,874,402);c.useFixtureInsets=YES;c.fixtureInsets=UIEdgeInsetsMake(0,62,20,62);[c startEdit];[c setNeedsLayout];[c layoutIfNeeded];
  Check(!CGRectIntersectsRect(c.buttons[@"follow"].frame,c.palette.frame),@"notched phone follow control clears centered palette");
  Check(!CGRectIntersectsRect(c.buttons[@"control"].frame,c.palette.frame),@"notched phone sticky Ctrl clears centered palette");
  result[@"passed"]=@YES;result[@"hero_ui_fixture"]=@YES;result[@"physical_gameplay"]=@NO;
 }@catch(NSException* e){result[@"passed"]=@NO;result[@"failure"]=e.reason;}
 [self writeResult:result];
}
#endif
#ifdef RF_TEST_INVENTORY
#include "InventoryTests.inc"
#endif
#ifdef RF_TEST_SETTINGS_PAGES
#include "SettingsPagesTests.inc"
#endif
#ifdef RF_TEST_MENU_CONTROLS
#include "MenuControlsTests.inc"
#endif
#ifdef RF_TEST_DISPLAY_REFRESH
#include "DisplayRefreshTests.inc"
#endif
- (BOOL)application:(UIApplication*)application didFinishLaunchingWithOptions:(NSDictionary*)options {
 self.window=[[UIWindow alloc]initWithFrame:UIScreen.mainScreen.bounds];UIViewController* vc=[UIViewController new];vc.view.backgroundColor=[UIColor colorWithRed:.13 green:.19 blue:.17 alpha:1];self.window.rootViewController=vc;[self.window makeKeyAndVisible];
 dispatch_after(dispatch_time(DISPATCH_TIME_NOW,NSEC_PER_SEC),dispatch_get_main_queue(),^{[self run];});return YES;
}
- (void)run {
#ifdef RF_TEST_DISPLAY_REFRESH
 [self runDisplayRefresh];return;
#endif
#ifdef RF_TEST_INVENTORY
 [self runInventory];return;
#endif
#ifdef RF_TEST_SETTINGS_PAGES
 [self runSettingsPages];return;
#endif
#ifdef RF_TEST_MENU_CONTROLS
 [self runMenuControls];return;
#endif
#ifdef RF_TEST_HERO_SKILLS
 [self runHeroSkills];return;
#endif
#ifdef RF_TEST_PORTRAITS
 [self runPortraits];return;
#endif
#ifdef RF_TEST_PALETTE_INTERACTION
 [self runPaletteInteraction];return;
#endif
#ifdef RF_TEST_HARDWARE_REFRESH
 [self runHardwareRefresh];return;
#endif
#ifdef RF_TEST_CHAT_INTERACTION
 [self runChatInteraction];return;
#endif
#ifdef RF_TEST_TEXT_INTERACTION
 [self runTextInteraction];return;
#endif
#ifdef RF_TEST_TEXT_PROMPT
 [self runTextPrompt];return;
#endif
 NSMutableDictionary* result=[NSMutableDictionary dictionary];
 @try{
  Check([RFCommandName("|cffffcc00Build Farm (F)|r") isEqual:@"Build Farm"],@"command title removes colors and hotkey captions");
  Check([RFCommandName("召唤奇迹古树（A）") isEqual:@"召唤奇迹古树"],@"Chinese command title remains localized");
  popup::CommandInfo freeCommand;for(auto& cost:freeCommand.costs)cost=0;
  Check([[RFCommandCosts(freeCommand,YES) string] isEqual:@"No cost"]&&[[RFCommandCosts(freeCommand,NO) string] isEqual:@"无消耗"],@"zero cost command has bilingual caption");
  Check([[RFCommandCosts(popup::CommandInfo{},YES) string] isEqual:@"—"],@"unavailable cost never displayed as free");
  [NSUserDefaults.standardUserDefaults removeObjectForKey:kPreferences];
  TestControls* c=[[TestControls alloc]initWithWindow:nullptr frame:self.window.bounds];[self.window addSubview:c];c.gameplayVisible=YES;c.preferences[@"language"]=[NSLocale.preferredLanguages.firstObject hasPrefix:@"zh"]?@"zh":@"en";[c startEdit];[c layoutIfNeeded];
  // The art brief calls for original painted commands, not system glyphs.
  RFActionButton* artAttack=[RFActionButton buttonWithType:UIButtonTypeCustom];artAttack.actionID=@"attack";artAttack.frame=CGRectMake(0,0,64,64);
  [c emblem:artAttack symbol:[c symbolFor:@"attack"]];
  Check(((UIImageView*)[artAttack viewWithTag:9876]).image==nil,@"painted commands replace generic system glyphs");
  CheckTouchArt(c);result[@"painted_touch_artwork"]=@YES;
  // Exercise the actual settings controls and rendered stick geometry.
  [c finishEdit];c.settingsPage=0;[c buildSettings];[c layoutIfNeeded];
  UISlider* stickSize=(UISlider*)Find(c.panel,@"rf.touch.joystickScale");
  UISlider* buttonSize=(UISlider*)Find(c.panel,@"rf.touch.scale");
  Check(stickSize&&buttonSize&&stickSize.minimumValue==.5&&stickSize.maximumValue==2,@"independent joystick size setting available");
  double savedStick=[c.preferences[@"joystickScale"] doubleValue],savedScale=[c.preferences[@"scale"] doubleValue];
  CGFloat attackWidth=c.buttons[@"attack"].bounds.size.width;
  stickSize.value=1.5;[stickSize sendActionsForControlEvents:UIControlEventValueChanged];[c layoutIfNeeded];
  double base=[c safeRect].size.height<420?44:52;
  Check(fabs(c.buttons[@"joystick"].bounds.size.width-base*2.05*1.5)<.01&&c.buttons[@"attack"].bounds.size.width==attackWidth,@"joystick slider resizes actual stick independently");
  CGFloat stickWidth=c.buttons[@"joystick"].bounds.size.width;
  buttonSize.value=.75;[buttonSize sendActionsForControlEvents:UIControlEventValueChanged];[c layoutIfNeeded];
  Check(c.buttons[@"joystick"].bounds.size.width==stickWidth,@"button size leaves actual joystick unchanged");
  UIButton* layoutEdit=(UIButton*)Find(c.panel,@"rf.touch.edit");
  UIButton* language=(UIButton*)Find(c.panel,@"rf.touch.language.zh");
  Check(!CGRectIntersectsRect(stickSize.frame,layoutEdit.frame)&&!CGRectIntersectsRect(layoutEdit.frame,language.frame),@"joystick settings retain spacing");
  c.preferences[@"joystickScale"]=@(savedStick);c.preferences[@"scale"]=@(savedScale);[c save];
  [c.panel removeFromSuperview];c.panel=nil;[c setNeedsLayout];[c layoutIfNeeded];
  result[@"independent_joystick_size"]=@YES;
  RFActionButton* recall=c.buttons[@"townportal"];
  Check(recall&&!recall.hidden&&RFTouchBadgeIndex(@"townportal")==8,@"recall button visible with racial home artwork");
  Check([recall.currentTitle isEqual:[c text:@"回城"]]&&[[c text:@"回城"] isEqual:([c.preferences[@"language"] isEqual:@"zh"]?@"回城":@"Recall")],@"recall localized touch label");
  c.commandMode=YES;c.forceBoxSelection=YES;
#ifdef RF_POPUP_PRODUCTION_BRIDGE
  layout_test::prepare();layout_test::inventory();layout_test::memory[0x32028]=0x73747770;
  popup::setEnabled(true);layout_test::present();auto recallClicks=layout_test::clicks;
  c.sdlID=1;[recall sendActionsForControlEvents:UIControlEventTouchUpInside];layout_test::dispatch();
  Check(layout_test::clicks==recallClicks+1&&layout_test::originalButton==1,@"recall touch uses production inventory queue");
  popup::setEnabled(false);
#else
  auto recallCalls=layout_test::portalCalls;c.sdlID=1;
  [recall sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(layout_test::portalCalls==recallCalls+1&&layout_test::portalWindow==1,@"recall touch reaches queued item use");
  layout_test::portalOK=false;c.commandMode=YES;c.forceBoxSelection=YES;
  [recall sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(c.commandMode&&c.forceBoxSelection,@"refused recall preserves input mode");
  layout_test::portalOK=true;[recall sendActionsForControlEvents:UIControlEventTouchUpInside];
#endif
  Check(!c.commandMode&&!c.forceBoxSelection,@"recall touch waits for original left target");
  result[@"town_portal"]=@YES;
#ifndef RF_POPUP_PRODUCTION_BRIDGE
  RFActionButton* teleportButton=c.buttons[@"teleport"];
  Check(teleportButton&&!teleportButton.hidden&&RFTouchBadgeIndex(@"teleport")==16,@"teleport is a separate editable racial button");
  Check([teleportButton.currentTitle isEqual:[c text:@"传送"]]&&[[c text:@"传送"] isEqual:([c.preferences[@"language"] isEqual:@"zh"]?@"传送":@"Teleport")],@"teleport bilingual label");
  const auto telePrevious=layout_test::frame;auto teleHero=std::make_shared<popup::Snapshot>();teleHero->hero=true;teleHero->world={0,.05,1,.74};layout_test::frame=teleHero;
  c.gameView=self.window.rootViewController.view;layout_test::liveWindow=true;
  layout_test::teleportReady=true;layout_test::teleportOK=true;layout_test::enabled=true;c.sdlID=1;
  auto arms=layout_test::teleportArms;
  [teleportButton sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(layout_test::teleportActive&&layout_test::teleportArms==arms+1&&!c.commandMode&&!c.forceBoxSelection,@"teleport touch arms without an ordinary command");
  [c layoutIfNeeded];Check(teleportButton.layer.borderWidth==2&&c.status.text.length>0,@"teleport targeting visible feedback");
  // An isolated displayed minimap uses the production HUD coordinate mapping.
  const auto oldHUD=hud::current();hud::Layout teleHUD;teleHUD.active=true;
  teleHUD.minimap={0,.75,.2,1};teleHUD.mapDestination={.7,.12,.9,.32};{std::lock_guard lock(hud::mutex);hud::published=teleHUD;}
  CGPoint map=[c portraitPoint:{.8,.2}];size_t edges=layout_test::inputEvents.size();
  [c outputs:{{Kind::Move,{map.x,map.y}},{Kind::Button,{map.x,map.y},SDL_BUTTON_LEFT,true,true},{Kind::Button,{map.x,map.y},SDL_BUTTON_LEFT,false,true}}];
  Check(layout_test::teleportActive&&layout_test::inputEvents.size()>edges,@"teleport permits minimap browsing without consuming arm");
  CGPoint terrain=[c portraitPoint:{.5,.4}];edges=layout_test::inputEvents.size();auto targets=layout_test::teleportTargets;
  [c outputs:{{Kind::Move,{terrain.x,terrain.y}},{Kind::Button,{terrain.x,terrain.y},SDL_BUTTON_LEFT,true,true},{Kind::Button,{terrain.x,terrain.y},SDL_BUTTON_LEFT,false,true}}];
  Check(!layout_test::teleportActive&&layout_test::teleportTargets==targets+1&&layout_test::inputEvents.size()==edges&&fabs(layout_test::teleportPoint.x-.5)<1e-6,@"teleport consumes both terrain tap edges exactly once");
  [teleportButton sendActionsForControlEvents:UIControlEventTouchUpInside];
  [c outputs:{{Kind::Move,{terrain.x,terrain.y}},{Kind::Button,{terrain.x,terrain.y},SDL_BUTTON_MIDDLE,true},{Kind::Button,{terrain.x,terrain.y},SDL_BUTTON_MIDDLE,false}}];
  Check(layout_test::teleportActive,@"teleport preserves camera drag");
  [c.buttons[@"escape"] sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(!layout_test::teleportActive,@"teleport cancel exits targeting");
  [teleportButton sendActionsForControlEvents:UIControlEventTouchUpInside];[c releaseInputs];
  Check(!layout_test::teleportActive,@"teleport lifecycle releases targeting");
  [teleportButton sendActionsForControlEvents:UIControlEventTouchUpInside];
  [c.buttons[@"attack"] sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(!layout_test::teleportActive,@"new command cancels teleport");
  {std::lock_guard lock(hud::mutex);hud::published=oldHUD;}layout_test::teleportReady=false;
  [teleportButton sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(!layout_test::teleportActive,@"teleport refuses unavailable selection");
  layout_test::frame=telePrevious;layout_test::liveWindow=false;result[@"teleport_touch"]=@YES;
#else
  popup::setEnabled(false);layout_test::inventory();
  layout_test::memory[0x7030]=0x48616d67;layout_test::memory[0x7058]=0;layout_test::memory[0x705c]=0;
  layout_test::memory[0x6F931934+0x180]=0x6F2A5D50;
  gameCheats.reset();gameCheats.observe(0x1000,0x3000,1,CheatAvailability::Ready);
  popup::setEnabled(true);layout_test::presentHero();
  c.gameView=self.window.rootViewController.view;c.sdlID=1;layout_test::liveWindow=true;
  Check(bool(popup::latestHero()),@"teleport UIKit production hero available");
  [c.buttons[@"teleport"] sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(popup::teleportArmed(),@"teleport UIKit reaches production arming");
  const auto previousHUD=hud::current();hud::Layout teleportHUD;teleportHUD.active=true;
  teleportHUD.minimap={0,.75,.2,1};teleportHUD.mapDestination={.7,.12,.9,.32};
  {std::lock_guard lock(hud::mutex);hud::published=teleportHUD;}
  CGPoint map=[c portraitPoint:{.8,.2}];size_t mapEdges=layout_test::inputEvents.size();
  [c outputs:{{Kind::Move,{map.x,map.y}},{Kind::Button,{map.x,map.y},SDL_BUTTON_LEFT,true,true},{Kind::Button,{map.x,map.y},SDL_BUTTON_LEFT,false,true}}];
  Check(popup::teleportArmed()&&layout_test::inputEvents.size()>mapEdges,@"teleport UIKit minimap preserves browsing and arm");
  CGPoint terrain=[c portraitPoint:{.5,.4}];size_t edges=layout_test::inputEvents.size();
  unsigned relocations=layout_test::relocations;
  [c outputs:{{Kind::Move,{terrain.x,terrain.y}},{Kind::Button,{terrain.x,terrain.y},SDL_BUTTON_LEFT,true,true},{Kind::Button,{terrain.x,terrain.y},SDL_BUTTON_LEFT,false,true}}];
  Check(!popup::teleportArmed()&&layout_test::inputEvents.size()==edges+1&&
    layout_test::inputEvents.back().type==recomp::hle::NativeCommandType(),@"teleport UIKit posts only owner command");
  layout_test::dispatch();
  Check(layout_test::relocations==relocations+1&&layout_test::relocatedX==1234&&layout_test::relocatedY==-567,@"teleport UIKit production owner relocates once");
  layout_test::dispatch();Check(layout_test::relocations==relocations+1,@"teleport UIKit production ticket consumed");
  [c.buttons[@"teleport"] sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(popup::teleportArmed(),@"teleport UIKit rearm after execution");
  [c.buttons[@"teleport"] sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(!popup::teleportArmed(),@"teleport UIKit second button tap cancels targeting");
  [c.buttons[@"teleport"] sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(popup::teleportArmed(),@"teleport UIKit rearm before release");
  [c releaseInputs];Check(!popup::teleportArmed(),@"teleport UIKit release cancels targeting");
  {std::lock_guard lock(hud::mutex);hud::published=previousHUD;}
  popup::setEnabled(false);gameCheats.reset();layout_test::liveWindow=false;
  result[@"teleport_production_bridge"]=@YES;
#endif


  // With the console detached, the world extends to the original bottom anchors.
  const auto recommendedHUD=hud::current();
  {std::lock_guard lock(hud::mutex);hud::published.active=true;}
  [c finishEdit];[c setNeedsLayout];[c layoutIfNeeded];
  const auto stickFrame=c.buttons[@"joystick"].frame;
  Check(c.buttons[@"attack"].bounds.size.width>c.buttons[@"stop"].bounds.size.width&&c.buttons[@"attack"].center.y>c.buttons[@"stop"].center.y,@"primary attack larger and below secondary command arc");
  Check(CGRectGetMidX(stickFrame)<c.bounds.size.width*.25&&CGRectGetMidY(stickFrame)>c.bounds.size.height*.65,@"recommended left thumb navigation");
  RFActionButton* pressed=c.buttons[@"attack"];pressed.highlighted=YES;
  Check(pressed.transform.a<1&&pressed.transform.a>.9,@"press feedback scales gently");pressed.highlighted=NO;
  Check(CGAffineTransformIsIdentity(pressed.transform),@"press feedback restores idle geometry");
  c.preferences[@"positions"][@"attack"]=@[@.45,@.5];c.preferences[@"bindings"][@"attack"]=@"M";[c save];[c layoutIfNeeded];
  const auto customAttack=c.buttons[@"attack"].center;
  Check(fabs(customAttack.x-CGRectGetMidX([c safeRect]))<c.bounds.size.width*.1,@"saved custom layout overrides recommendation");
  c.settingsPage=0;[c toggleSettings];[c layoutIfNeeded];
  UIButton* recommended=(UIButton*)Find(c.panel,@"rf.touch.recommended");
  Check(recommended!=nil,@"recommended layout has explicit settings entry");
  [recommended sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check([c.preferences[@"positions"] count]==0&&[c.preferences[@"bindings"][@"attack"] isEqual:@"M"],@"recommendation resets positions only on explicit action");
  [c toggleSettings];[c.preferences[@"bindings"] removeObjectForKey:@"attack"];[c save];[c layoutIfNeeded];
  const CGRect originalBounds=c.bounds;
  for(CGSize size:{CGSizeMake(844,390),CGSizeMake(1194,834)}){
   c.bounds=(CGRect){CGPointZero,size};[c setNeedsLayout];[c layoutIfNeeded];
   NSArray* visible=@[@"joystick",@"select",@"command",@"hero",@"base",@"follow",@"chat",@"menu",@"escape",@"shift",@"attack",@"stop",@"hold",@"patrol",@"ctrl",@"group1",@"group2",@"group3",@"group4",@"group5"];
   for(NSUInteger i=0;i<visible.count;++i){auto a=c.buttons[visible[i]].frame;Check(Contains(c.bounds,a),@"recommended controls remain inside phone and tablet");
    for(NSUInteger j=i+1;j<visible.count;++j)Check(!CGRectIntersectsRect(CGRectInset(a,1,1),CGRectInset(c.buttons[visible[j]].frame,1,1)),@"recommended basic and command controls do not overlap");
   }
  }
  c.bounds=originalBounds;[c setNeedsLayout];[c layoutIfNeeded];
  result[@"recommended_layout_and_feedback"]=@YES;
  {std::lock_guard lock(hud::mutex);hud::published=recommendedHUD;}
  // Protected original UI applies to defaults, saved layouts and live drags.
  const auto savedPortraits=portraits::current();
  UIView* savedGameView=c.gameView;c.gameView=self.window.rootViewController.view;
  portraits::Snapshot protectedUI;protectedUI.ui=0x1000;protectedUI.born=portraits::now();
  protectedUI.frames[0]={0x2000,{.01,.17,.065,.24}};
  protectedUI.frames[7]={0x3000,{.01,.69,.065,.76}};
  portraits::publish(protectedUI);
  auto checkProtected=[&](UIView* button){
   Check(button.frame.size.width>0,@"protected controls retain legal touch targets");
   for(auto rect:[c reservedControlRects])Check(!CGRectIntersectsRect(button.frame,CGRectMake(rect.x-9.99,rect.y-9.99,rect.w+19.98,rect.h+19.98)),@"all floating controls clear original toolbar and portraits");
  };
  [c startEdit];[c layoutIfNeeded];
  for(NSString* ident in @[@"attack",@"joystick",@"skillQ",@"menu",@"utility.settings",@"utility.collapse",@"palette"]){
   UIView* button=[ident isEqual:@"palette"]?c.palette:[ident isEqual:@"utility.settings"]?c.gear:[ident isEqual:@"utility.collapse"]?c.collapse:c.buttons[ident];
   c.preferences[@"positions"][ident]=@[@0,@0];[c setNeedsLayout];[c layoutIfNeeded];checkProtected(button);
   UIView* handle=[ident isEqual:@"palette"]?Find(c.palette,@"rf.touch.palette.drag"):button;
   for(auto slot:{0u,7u}){
    CGPoint target=[c portraitPoint:portraits::center(protectedUI.frames[slot].rect)];
    Drag(c,handle,CGPointMake(target.x-button.center.x,target.y-button.center.y));checkProtected(button);
   }
   CGPoint clock=[c portraitPoint:{.5,.055}];
   Drag(c,handle,CGPointMake(clock.x-button.center.x,clock.y-button.center.y));checkProtected(button);
   const auto before=button.frame;
   [c save];[c validatePreferences];[c setNeedsLayout];[c layoutIfNeeded];
   Check(CGRectEqualToRect(before,button.frame),@"protected custom positions restore consistently");
   [c.preferences[@"positions"] removeObjectForKey:ident];
  }
  const auto protectedPresentation=layout_test::presentation;
  layout_test::presentation={800,600,800,600,{0,0,800,600}};
  [c setNeedsLayout];[c layoutIfNeeded];
  CGPoint consoleTop=[c portraitPoint:{0,.71}],consoleBottom=[c portraitPoint:{1,1}];
  CGRect console=CGRectMake(consoleTop.x,consoleTop.y,consoleBottom.x-consoleTop.x,consoleBottom.y-consoleTop.y);
  for(NSString* ident in @[@"joystick",@"attack",@"stop",@"ctrl"]){
   UIView* button=c.buttons[ident];
   Check(!CGRectIsEmpty(button.frame)&&!CGRectIntersectsRect(button.frame,console),@"default shortcut clears the docked console");
  }
  Check(!CGRectIntersectsRect(c.buttons[@"attack"].frame,c.buttons[@"stop"].frame),@"docked command buttons keep separate rows");
  const BOOL protectedPaletteHidden=c.palette.hidden;
  c.palette.hidden=YES;
  c.preferences[@"positions"][@"joystick"]=@[@.24,@.45];
  c.preferences[@"positions"][@"command"]=@[@.24,@.45];
  [c setNeedsLayout];[c layoutIfNeeded];
  Check(!c.buttons[@"joystick"].hidden&&!CGRectIsEmpty(c.buttons[@"joystick"].frame)&&
        !CGRectIntersectsRect(c.buttons[@"joystick"].frame,c.buttons[@"command"].frame),@"joystick has a separate touch target from shortcuts");
  [c.preferences[@"positions"] removeObjectForKey:@"joystick"];
  [c.preferences[@"positions"] removeObjectForKey:@"command"];
  c.palette.hidden=protectedPaletteHidden;
  [c setNeedsLayout];[c layoutIfNeeded];
  UIView* attack=c.buttons[@"attack"];
  Drag(c,attack,CGPointMake(CGRectGetMidX(console)-attack.center.x,CGRectGetMidY(console)-attack.center.y));
  Check(!CGRectIntersectsRect(attack.frame,console),@"live drag clears the docked console");
  c.preferences[@"positions"][@"attack"]=@[@.5,@.95];
  [c setNeedsLayout];[c layoutIfNeeded];
  Check(!CGRectIntersectsRect(c.buttons[@"attack"].frame,console),@"saved shortcut clears the docked console");
  {
   std::lock_guard lock(hud::mutex);hud::published.active=true;
  }
  portraits::Snapshot stalled;portraits::publish(stalled);
  [c setNeedsLayout];[c layoutIfNeeded];
  Check(CGRectIntersectsRect(c.buttons[@"attack"].frame,console),@"detached HUD releases the console footprint during a guest stall");
  {
   std::lock_guard lock(hud::mutex);hud::published.active=false;
  }
  [c.preferences[@"positions"] removeObjectForKey:@"attack"];
  layout_test::presentation=protectedPresentation;
  [c finishEdit];protectedUI.frames={};portraits::publish(protectedUI);[c setNeedsLayout];[c layoutIfNeeded];portraits::publish(savedPortraits);c.gameView=savedGameView;
  result[@"protected_original_ui"]=@YES;

  // GameController connection policy is independently exercised for each device.
  [c finishEdit];[c layoutIfNeeded];
  Check(!c.buttons[@"chat"].hidden,@"input button visible in default basic group");
  c.gameView=self.window.rootViewController.view;
  c.settingsPage=6;[c toggleSettings];[c layoutIfNeeded];
  RFSettingsToggle* hudToggle=(RFSettingsToggle*)Find(c.panel,@"rf.touch.option.hideHUD");
  Check(hudToggle!=nil,@"hide entire HUD toggle reachable");
  Check([[hudToggle titleForState:UIControlStateNormal] isEqual:[c text:@"隐藏下方HUD"]],@"HUD toggle is localized");
  [hudToggle sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(hud::requested.load()&&[c.preferences[@"hideHUD"] boolValue],@"HUD toggle requests compositor and saves state");
  [c toggleSettings];[c layoutIfNeeded];
  hud::mapAspect.store(2.);[c layoutMinimap];
  auto wideDest=hud::destination;
  Check(fabs(wideDest.width()*c.gameView.bounds.size.width/(wideDest.height()*c.gameView.bounds.size.height)-2.)<.01,@"UIKit wide map frame fits content aspect");
  hud::mapAspect.store(.5);[c layoutMinimap];
  auto tallDest=hud::destination;
  Check(fabs(tallDest.width()*c.gameView.bounds.size.width/(tallDest.height()*c.gameView.bounds.size.height)-.5)<.01,@"UIKit tall map frame fits content aspect");
  hud::mapAspect.store(1.);[c layoutMinimap];
  auto initialMap=c.minimapHandle.frame;
  Check(!c.minimapHandle.hidden&&CGRectGetMidX(initialMap)>c.bounds.size.width*.65&&initialMap.origin.y>=CGRectGetMaxY(c.gear.frame)+8,@"detached minimap defaults upper right below utilities");
  TestPan* mapPan=[TestPan new];[c.minimapHandle addGestureRecognizer:mapPan];
  mapPan.simulatedState=UIGestureRecognizerStateBegan;mapPan.delta=CGPointZero;[c dragMinimap:mapPan];
  mapPan.simulatedState=UIGestureRecognizerStateChanged;mapPan.delta=CGPointMake(-210,90);[c dragMinimap:mapPan];
  Check(std::abs(c.minimapHandle.frame.origin.x-initialMap.origin.x+210)<1&&std::abs(c.minimapHandle.frame.origin.y-initialMap.origin.y-90)<1,@"detached minimap follows drag");
  Check([c.preferences[@"positions"][@"utility.minimap"] count]==2,@"minimap custom position saves");
  auto savedMap=c.minimapHandle.frame;
  [c validatePreferences];[c setNeedsLayout];[c layoutIfNeeded];
  Check(CGRectEqualToRect(savedMap,c.minimapHandle.frame),@"minimap position survives validation");
  CGRect detachedMap=CGRectMake(savedMap.origin.x,CGRectGetMaxY(savedMap)+4,savedMap.size.width,savedMap.size.width);
  hud::published=hud::layout({0,.04,1,.74},{.01,.76,.18,.99},hud::destination,1600,1200);
  auto mapSource=[c sourcePoint:CGPointMake(CGRectGetMidX(detachedMap),CGRectGetMidY(detachedMap))];
  result[@"minimap_center_diagnostic"]=@{@"source":@[@(mapSource?mapSource->x:-1),@(mapSource?mapSource->y:-1)],@"handle":NSStringFromCGRect(savedMap),@"detached":NSStringFromCGRect(detachedMap),@"gameView":NSStringFromCGRect(c.gameView.frame),@"destination":@[@(hud::destination.left),@(hud::destination.top),@(hud::destination.right),@(hud::destination.bottom)]};
  Check(mapSource&&std::abs(mapSource->x-.095)<.002&&std::abs(mapSource->y-.875)<.002,@"moved UIKit minimap tap maps original center");
  c.preferences[@"left"]=@YES;[c save];[c layoutIfNeeded];
  const auto leftMap=c.minimapHandle.frame;
  mapPan.simulatedState=UIGestureRecognizerStateBegan;mapPan.delta=CGPointZero;[c dragMinimap:mapPan];
  mapPan.simulatedState=UIGestureRecognizerStateChanged;mapPan.delta=CGPointMake(40,-20);[c dragMinimap:mapPan];
  Check(std::abs(c.minimapHandle.frame.origin.x-leftMap.origin.x-40)<1&&std::abs(c.minimapHandle.frame.origin.y-leftMap.origin.y+20)<1,@"left-handed minimap follows physical drag");
  c.preferences[@"left"]=@NO;[c save];[c layoutIfNeeded];
  mapPan.delta=CGPointMake(5000,5000);[c dragMinimap:mapPan];
  Check(CGRectGetMaxY(c.minimapHandle.frame)+4+c.minimapHandle.bounds.size.width<=CGRectGetMaxY([c safeRect])+.01,@"entire dragged minimap stays onscreen");
  c.preferences[@"hideHUD"]=@NO;[c save];[c layoutIfNeeded];hud::published={};
  Check(c.minimapHandle.hidden&&!hud::requested.load(),@"restoring HUD removes detached handle");
  [c.preferences[@"positions"] removeObjectForKey:@"utility.minimap"];
  c.gameplayVisible=NO;c.preferences[@"hideHUD"]=@YES;[c save];[c layoutIfNeeded];
  Check(c.minimapHandle.hidden,@"detached minimap absent in game menus");
  c.gameplayVisible=YES;c.preferences[@"hideHUD"]=@NO;[c save];[c layoutIfNeeded];
  result[@"hud_settings_and_minimap_layout"]=@YES;

#ifdef RF_POPUP_PRODUCTION_BRIDGE
  layout_test::liveWindow=true;layout_test::keyEdges.clear();
  const SDL_Scancode groupScans[]={SDL_SCANCODE_6,SDL_SCANCODE_7,SDL_SCANCODE_8,SDL_SCANCODE_9,SDL_SCANCODE_0};
  NSArray* extraGroups=@[@"group6",@"group7",@"group8",@"group9",@"group0"];
  for(unsigned i=0;i<5;++i){
   RFActionButton* number=c.buttons[extraGroups[i]];Check(number!=nil,@"extended control group button exists");
   Check(number.hidden,@"new group starts hidden without clutter");
   [c setControl:extraGroups[i] visible:YES];[c layoutIfNeeded];Check(!number.hidden,@"extra group can be added from palette");
   layout_test::keyEdges.clear();[c actionTap:c.buttons[@"ctrl"]];[c actionTap:number];
   Check(layout_test::keyEdges.size()==4&&layout_test::keyEdges[0].key.scancode==SDL_SCANCODE_LCTRL&&layout_test::keyEdges[0].key.down&&layout_test::keyEdges[1].key.scancode==groupScans[i]&&layout_test::keyEdges[1].key.down&&layout_test::keyEdges[2].key.scancode==groupScans[i]&&!layout_test::keyEdges[2].key.down&&layout_test::keyEdges[3].key.scancode==SDL_SCANCODE_LCTRL&&!layout_test::keyEdges[3].key.down,@"all ten groups retain original Ctrl assignment order");
   [c setControl:extraGroups[i] visible:NO];
  }
  RFActionButton* custom=c.buttons[@"custom1"];Check(custom!=nil&&custom.hidden,@"custom controls begin in reserve");
  c.preferences[@"bindings"][@"custom1"]=@"L";c.preferences[@"keyModifiers"][@"custom1"]=@3;[c validatePreferences];
  [c setControl:@"custom1" visible:YES];[c layoutIfNeeded];Check(!custom.hidden,@"custom slot can be added independently");
  layout_test::keyEdges.clear();[c actionTap:custom];
  const SDL_Scancode chordScans[]={SDL_SCANCODE_LCTRL,SDL_SCANCODE_LSHIFT,SDL_SCANCODE_L,SDL_SCANCODE_L,SDL_SCANCODE_LSHIFT,SDL_SCANCODE_LCTRL};
  Check(layout_test::keyEdges.size()==6,@"custom chord emits exactly six edges");
  for(unsigned i=0;i<6;++i)Check(layout_test::keyEdges[i].key.scancode==chordScans[i]&&layout_test::keyEdges[i].key.down==(i<3),@"custom modifiers enclose primary in reverse release order");
  Check((layout_test::keyEdges[2].key.mod&(SDL_KMOD_LCTRL|SDL_KMOD_LSHIFT))==(SDL_KMOD_LCTRL|SDL_KMOD_LSHIFT),@"custom primary carries both modifier flags");
  layout_test::keyEdges.clear();[c actionTap:c.buttons[@"control"]];[c actionTap:custom];
  Check(layout_test::keyEdges.size()==5&&c.controlMode,@"custom chord preserves independent sticky Ctrl owner");
  [c releaseInputs];Check(layout_test::keyEdges.size()==6&&layout_test::keyEdges.back().key.scancode==SDL_SCANCODE_LCTRL&&!layout_test::keyEdges.back().key.down,@"lifecycle releases last independent modifier owner");
  layout_test::keyEdges.clear();[c actionDown:custom];[c releaseInputs];[c actionUp:custom];
  Check(layout_test::keyEdges.size()==6,@"lifecycle cancels custom chord exactly once");
  for(unsigned i=0;i<6;++i)Check(layout_test::keyEdges[i].key.scancode==chordScans[i]&&layout_test::keyEdges[i].key.down==(i<3),@"lifecycle releases custom primary before modifiers");
  layout_test::keyEdges.clear();[c actionDown:custom];[c actionDown:custom];[c actionUp:custom];
  Check(layout_test::keyEdges.size()==6,@"duplicate custom down cannot latch modifiers");
  c.preferences[@"bindings"][@"custom2"]=@"L";c.preferences[@"keyModifiers"][@"custom2"]=@4;
  layout_test::keyEdges.clear();[c actionDown:custom];[c actionDown:c.buttons[@"custom2"]];[c actionUp:custom];
  Check(layout_test::keyEdges.size()==6&&layout_test::keyEdges.back().key.scancode==SDL_SCANCODE_LCTRL,@"overlapping custom chords retain shared primary");
  [c actionUp:c.buttons[@"custom2"]];Check(layout_test::keyEdges.size()==8&&layout_test::keyEdges[6].key.scancode==SDL_SCANCODE_L&&!layout_test::keyEdges[6].key.down&&layout_test::keyEdges[7].key.scancode==SDL_SCANCODE_LALT&&!layout_test::keyEdges[7].key.down,@"last custom owner releases shared primary before Alt");
  c.settingsPage=0;[c toggleSettings];[c layoutIfNeeded];
  UIButton* helpTab=(UIButton*)Find(c.panel,@"rf.touch.settings.tab.4");
  Check(helpTab!=nil,@"controls help tab reachable");
  BOOL helpEnglish=[c.preferences[@"language"] isEqual:@"en"];
  Check([[helpTab titleForState:UIControlStateNormal] isEqual:helpEnglish?@"Controls Help":@"操作帮助"],@"controls help tab localized");
  layout_test::keyEdges.clear();unsigned helpClicks=layout_test::queueCalls;
  [helpTab sendActionsForControlEvents:UIControlEventTouchUpInside];[c layoutIfNeeded];
  Check(c.settingsPage==4,@"controls help tab opens its own page");
  Check(Find(c.panel,@"rf.touch.text")!=nil,@"text input tool remains reachable in controls help");
  UILabel* skillCopy=(UILabel*)Find(c.panel,@"rf.touch.help.body.skills");
  Check(skillCopy!=nil,@"controls help topics complete");
  NSString* gestureHelp=[c.preferences[@"skillAutoGesture"] isEqual:@"hold"]
    ?(helpEnglish?@"Hold to toggle auto-cast / auto-repair; swipe down to inspect details.":@"长按切换自动施法／自动修理，下拉查看详情。")
    :(helpEnglish?@"Swipe down to toggle auto-cast / auto-repair; hold to inspect details.":@"下拉切换自动施法／自动修理，长按查看详情。");
  Check([skillCopy.text containsString:gestureHelp],@"controls help distinguishes swipe and inspection");
  CGRect helpBounds=c.bounds;
  for(NSValue* geometry in @[[NSValue valueWithCGRect:CGRectMake(0,0,1024,768)],[NSValue valueWithCGRect:CGRectMake(0,0,852,393)]]){
   c.frame=geometry.CGRectValue;[c setNeedsLayout];[c layoutIfNeeded];CGFloat last=0;
   for(NSString* topic in @[@"selection",@"commands",@"camera",@"follow",@"cancel",@"skills",@"inventory",@"groups",@"layout",@"text",@"hardware",@"graphics",@"session"]){
    UILabel* heading=(UILabel*)Find(c.panel,[@"rf.touch.help.title." stringByAppendingString:topic]);
    UILabel* body=(UILabel*)Find(c.panel,[@"rf.touch.help.body." stringByAppendingString:topic]);
    Check(heading&&body&&body.text.length>40,@"controls help topics complete");
    Check(CGRectGetMinY(heading.frame)>=last&&CGRectGetMinY(body.frame)>=CGRectGetMaxY(heading.frame),@"controls help sections do not overlap");
    CGSize needed=[body sizeThatFits:CGSizeMake(body.bounds.size.width,CGFLOAT_MAX)];
    Check(needed.height<=body.bounds.size.height+1&&CGRectGetMaxX(body.frame)<=c.panelScroll.bounds.size.width,@"controls help text fits actual width");
    last=CGRectGetMaxY(body.frame)+16;
   }
   UILabel* tail=(UILabel*)Find(c.panel,@"rf.touch.help.body.session");
   [c.panelScroll scrollRectToVisible:tail.frame animated:NO];
   Check(CGRectGetMaxY(tail.frame)<=CGRectGetMaxY(c.panelScroll.bounds)+1,@"controls help final topic reachable by scrolling");
  }
  c.frame=helpBounds;[c setNeedsLayout];[c layoutIfNeeded];[c.panelScroll setContentOffset:CGPointZero];
  Screen(self.window,@"controls-help");
  Check(layout_test::keyEdges.empty()&&layout_test::queueCalls==helpClicks,@"reading controls help emits no game input");
  [c toggleSettings];result[@"controls_help"]=@YES;
  c.settingsPage=2;[c toggleSettings];
  UIButton* customBinding=(UIButton*)Find(c.panel,@"rf.touch.binding.custom1");
  Check(customBinding!=nil,@"custom key editor reachable from settings");
  [customBinding sendActionsForControlEvents:UIControlEventTouchUpInside];[c layoutIfNeeded];
  UIButton* ctrlToggle=(UIButton*)Find(c.panel,@"rf.touch.key.modifier.Ctrl");
  UIButton* shiftToggle=(UIButton*)Find(c.panel,@"rf.touch.key.modifier.Shift");
  UIButton* altToggle=(UIButton*)Find(c.panel,@"rf.touch.key.modifier.Alt");
  Check(ctrlToggle.selected&&shiftToggle.selected&&!altToggle.selected,@"key editor restores all modifier states");
  [altToggle sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check([c.preferences[@"keyModifiers"][@"custom1"] intValue]==7,@"modifier editor saves the configured chord");
  for(NSString* name in @[@"L",@"I",@"F12",@"INSERT",@"DELETE",@"UP",@"NUM0",@"NUM+"])
   Check(Find(c.panel,[@"rf.touch.key." stringByAppendingString:name])!=nil,@"extended key selectable in production editor");
  UIButton* choose=(UIButton*)Find(c.panel,@"rf.touch.key.INSERT");
  [choose sendActionsForControlEvents:UIControlEventTouchUpInside];[c toggleSettings];[c layoutIfNeeded];
  Check([[custom titleForState:UIControlStateNormal] isEqual:@"⌃⇧⌥ Ins"]&&[custom.accessibilityLabel isEqual:@"Ctrl+Shift+Alt+INSERT"],@"custom floating label identifies saved chord");
  Check([[c symbolFor:@"custom1"] isEqual:@"keyboard"],@"custom controls have keyboard emblem");
  Screen(self.window,@"custom-controls");
  [c save];RFControls* restored=[[RFControls alloc]initWithWindow:nullptr frame:self.window.bounds];
  Check([restored.preferences[@"bindings"][@"custom1"] isEqual:@"INSERT"]&&[restored.preferences[@"keyModifiers"][@"custom1"] intValue]==7&&! [restored.preferences[@"hiddenIcons"][@"custom1"] boolValue],@"custom binding modifiers and visibility restored");
  [c setControl:@"custom1" visible:NO];result[@"expanded_keyboard_controls"]=@YES;
  const SDL_Scancode itemScans[]={SDL_SCANCODE_KP_7,SDL_SCANCODE_KP_8,SDL_SCANCODE_KP_4,SDL_SCANCODE_KP_5,SDL_SCANCODE_KP_1,SDL_SCANCODE_KP_2};
  NSArray* itemIDs=@[@"item7",@"item8",@"item4",@"item5",@"item1",@"item2"];
  for(unsigned i=0;i<6;++i){
   layout_test::keyEdges.clear();UIButton* itemButton=c.buttons[itemIDs[i]];
   [itemButton sendActionsForControlEvents:UIControlEventTouchDown];[itemButton sendActionsForControlEvents:UIControlEventTouchUpInside];
   Check(layout_test::keyEdges.size()==2&&layout_test::keyEdges[0].key.scancode==itemScans[i]&&layout_test::keyEdges[0].key.down&&layout_test::keyEdges[1].key.scancode==itemScans[i]&&!layout_test::keyEdges[1].key.down,@"six item-use buttons send original keypad press and release");
  }
  layout_test::liveWindow=false;
#endif
  for(int device=0;device<2;++device){
    c.hardwareKeyboard=device==0;c.hardwareMouse=device==1;[c setNeedsLayout];[c layoutIfNeeded];
    Check(!c.hidden&&!c.gear.hidden,@"hardware connection preserves settings gear");
    for(UIButton* b in c.buttons.allValues)Check(b.hidden,@"hardware connection hides every shortcut");
    for(UIButton* b in c.groupTabs)Check(b.hidden,@"hardware connection hides group tabs");
    Check(c.collapse.hidden,@"hardware connection hides collapse control");
    c.preferences[@"showWithHardware"]=@YES;[c setNeedsLayout];[c layoutIfNeeded];
    Check(!c.buttons[@"chat"].hidden,@"explicit hardware override restores input button");
    c.preferences[@"showWithHardware"]=@NO;
  }
  c.hardwareKeyboard=NO;c.hardwareMouse=NO;[c startEdit];[c layoutIfNeeded];
  CGRect safe=[c safeRect];
  result[@"utility_diagnostic"]=@{@"frame":NSStringFromCGRect(c.frame),@"bounds":NSStringFromCGRect(c.bounds),@"game":NSStringFromCGRect(c.gameView.frame),@"gear":NSStringFromCGRect(c.gear.frame),@"top":@([c utilityTop])};
  // UIKit's CGRect origin differs by ~4e-15 after conversion on phone.
  // Allow one thousandth of a point, retaining the 12-point spacing contract.
  Check(CGRectGetMinY(c.gear.frame)+.001>=c.bounds.size.height*.04+12,@"settings leaves breathing room below upkeep bar");
  c.preferences[@"positions"][@"utility.settings"]=@[@.94,@0];
  [c setNeedsLayout];[c layoutIfNeeded];
  Check(CGRectGetMinY(c.gear.frame)+.001>=c.bounds.size.height*.04+12,@"saved settings position cannot overlap top bar");
  [c.preferences[@"positions"] removeObjectForKey:@"utility.settings"];
  c.gameView=self.window.rootViewController.view;
  const auto originalHUD=layout_test::presentation;
  layout_test::presentation={800,600,1600,1600,{0,200,1600,1400}};
  [c setNeedsLayout];[c layoutIfNeeded];
  Check(CGRectGetMinY(c.gear.frame)>=(200.+1200*.04)*c.gameView.bounds.size.height/1600+12,@"settings respects letterboxed upkeep position");
  layout_test::presentation=originalHUD;[c setNeedsLayout];[c layoutIfNeeded];
  c.preferences[@"showPerformance"]=@YES;[c updatePerformance];
  Check(c.performanceLabel.superview==self.window&&!c.performanceLabel.hidden&&c.performanceLabel.text.length>0,@"enabled telemetry attached and populated");
  UIView* obstruction=[[UIView alloc]initWithFrame:self.window.bounds];obstruction.backgroundColor=UIColor.blackColor;[self.window addSubview:obstruction];
  [c updatePerformance];Check(self.window.subviews.lastObject==c.performanceLabel,@"telemetry restores front layer after SDL window reorder");[obstruction removeFromSuperview];
  c.hidden=YES;[c updatePerformance];Check(!c.performanceLabel.hidden,@"telemetry survives keyboard or hidden touch controls");c.hidden=NO;
  c.preferences[@"showPerformance"]=@NO;[c updatePerformance];Check(c.performanceLabel.hidden,@"disabled telemetry hidden");

  Check(fabs(c.palette.center.x-CGRectGetMidX(safe))<1&&fabs(c.palette.center.y-CGRectGetMidY(safe))<1,@"palette defaults to center");
  for(UIView* v in c.subviews)if([v isKindOfClass:UIButton.class]&&!v.hidden){
   if(CGRectIntersectsRect(c.palette.frame,v.frame))result[@"palette_collision"]=@{@"control":v.accessibilityIdentifier?:@"",@"frame":NSStringFromCGRect(v.frame),@"palette":NSStringFromCGRect(c.palette.frame)};
   Check(!CGRectIntersectsRect(c.palette.frame,v.frame),@"centered palette overlaps default control");}
  // Subsequent editor gestures use the expanded world; the docked fixture
  // above separately checks its smaller legal area and preview projection.
  const auto editorHUD=hud::current();
  {std::lock_guard lock(hud::mutex);hud::published.active=true;}
  [c setNeedsLayout];[c layoutIfNeeded];
  Check(c.palette.bounds.size.width>=MIN(700.,safe.size.width*.55)&&c.palette.bounds.size.height>=MIN(330.,safe.size.height*.45),@"palette expands with screen size");
  RFActionButton* reserve=(RFActionButton*)Find(c.palette,@"rf.touch.palette.skillQ");
  UILongPressGestureRecognizer* paletteHold=nil;
  for(UIGestureRecognizer* g in reserve.gestureRecognizers){
   Check(![g isKindOfClass:UIPanGestureRecognizer.class],@"reserve icons never claim immediate pan");
   if([g isKindOfClass:UILongPressGestureRecognizer.class]&&g.delegate==c)paletteHold=(UILongPressGestureRecognizer*)g;
  }
  Check(paletteHold&&fabs(paletteHold.minimumPressDuration-.35)<.001,@"reserve drag requires stationary hold before scrolling can become adding");
  Check(fabs(paletteHold.allowableMovement-10)<.001,@"reserve swipe movement fails unrecognized hold");
  Check([reserve actionsForTarget:c forControlEvent:UIControlEventTouchUpInside].count==0,@"reserve tap has no add action");
  Check(paletteHold.cancelsTouchesInView&&paletteHold.numberOfTouchesRequired==1,@"reserve hold owns one finger and cancels button taps");
  Check([c gestureRecognizer:paletteHold shouldReceiveTouch:[TestFinger new]],@"layout editor accepts palette hold");
  c.editingLayout=NO;Check(![c gestureRecognizer:paletteHold shouldReceiveTouch:[TestFinger new]],@"palette hold rejected outside layout editor");c.editingLayout=YES;
  NSDictionary* tapBefore=[c.preferences[@"hiddenIcons"] copy];
  [reserve sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check([tapBefore isEqual:c.preferences[@"hiddenIcons"]]&&![c groupVisible:3],@"palette tap cannot add or remove controls");
  auto dragReserve=[&](CGPoint drop,UIGestureRecognizerState finish){
    TestPaletteHold* pan=[TestPaletteHold new];[reserve addGestureRecognizer:pan];pan.dropPoint=[reserve convertPoint:CGPointMake(30,30) toView:c];pan.simulatedState=UIGestureRecognizerStateBegan;[c performSelector:@selector(paletteDrag:) withObject:pan];
    pan.dropPoint=drop;pan.simulatedState=UIGestureRecognizerStateChanged;[c performSelector:@selector(paletteDrag:) withObject:pan];
    Check(Find(c,@"rf.touch.palette.preview")!=nil,@"palette drag has visible unclipped preview");
    pan.simulatedState=finish;[c performSelector:@selector(paletteDrag:) withObject:pan];[c layoutIfNeeded];[reserve removeGestureRecognizer:pan];
    Check(Find(c,@"rf.touch.palette.preview")==nil,@"palette drag cleans preview");
  };
  NSDictionary* untouched=[c.preferences[@"positions"] copy];
  CGPoint drop=CGPointMake(CGRectGetMinX(safe)+90,CGRectGetMinY(safe)+95);
  dragReserve(drop,UIGestureRecognizerStateCancelled);
  Check([untouched isEqual:c.preferences[@"positions"]]&&[c.preferences[@"hiddenIcons"][@"skillQ"] boolValue]==NO&&! [c groupVisible:3],@"cancelled palette drag leaves settings intact");
  dragReserve(c.palette.center,UIGestureRecognizerStateEnded);
  Check(![c groupVisible:3],@"drop inside palette does not add icon");
  dragReserve(CGPointMake(-50,-50),UIGestureRecognizerStateEnded);
  Check(![c groupVisible:3],@"outside safe area does not add icon");
  c.preferences[@"left"]=@YES;
  dragReserve(drop,UIGestureRecognizerStateEnded);
  Check(!c.buttons[@"skillQ"].hidden&&hypot(c.buttons[@"skillQ"].center.x-drop.x,c.buttons[@"skillQ"].center.y-drop.y)<1,@"reserve drag adds at physical drop point with left hand layout");
  Check(c.buttons[@"skillW"].hidden,@"adding reserve icon keeps group neighbors hidden");
  Check(hypot(c.buttons[@"skillQ"].center.x-drop.x,c.buttons[@"skillQ"].center.y-drop.y)<1,@"added icon keeps drop location");
  Drag(c,c.buttons[@"skillQ"],CGPointMake(c.palette.center.x-drop.x,c.palette.center.y-drop.y));
  Check(c.buttons[@"skillQ"].hidden,@"screen icon dropped in palette becomes hidden");
  [c setControl:@"skillQ" visible:YES];[c layoutIfNeeded];
  NSArray* prior=[c.preferences[@"positions"][@"skillQ"] copy];
  TestPan* cancelled=[TestPan new];[c.buttons[@"skillQ"] addGestureRecognizer:cancelled];
  cancelled.simulatedState=UIGestureRecognizerStateBegan;[c editDrag:cancelled];
  cancelled.delta=CGPointMake(55,40);cancelled.simulatedState=UIGestureRecognizerStateChanged;[c editDrag:cancelled];[c layoutIfNeeded];
  cancelled.simulatedState=UIGestureRecognizerStateCancelled;[c editDrag:cancelled];[c layoutIfNeeded];
  Check([prior isEqual:c.preferences[@"positions"][@"skillQ"]]&&!c.buttons[@"skillQ"].hidden,@"cancelled screen drag restores position and visibility");
  [c.buttons[@"skillQ"] removeGestureRecognizer:cancelled];[c setControl:@"skillQ" visible:NO];
  NSDictionary* stored=[NSUserDefaults.standardUserDefaults dictionaryForKey:kPreferences];
  Check([stored[@"hiddenIcons"][@"skillQ"] boolValue]&&stored[@"positions"][@"skillQ"]!=nil,@"drag changes persist immediately");
  c.preferences[@"left"]=@NO;[c setControl:@"skillQ" visible:NO];[c setNeedsLayout];[c layoutIfNeeded];
  Screen(self.window,@"centered");
  // Test free placement separately from tray avoidance and drop-to-remove.
  // With all65 actions exposed, a short drag towards the tray can be illegal.
  c.palette.hidden=YES;
  NSUInteger actionsMoved=0;
  for(RFActionButton* b in c.buttons.allValues){[c setControl:b.actionID visible:YES];[c layoutIfNeeded];CGPoint before=b.center;
    Drag(c,b,CGPointMake(before.x>CGRectGetMidX(safe)?-18:18,before.y>CGRectGetMidY(safe)?-18:18));
    Check(hypot(b.center.x-before.x,b.center.y-before.y)>10,@"action did not move");Check(Contains(safe,b.frame),@"action outside safe area");++actionsMoved;}
  NSArray* utilities=[@[c.gear,c.collapse,c.done,c.editPicker] arrayByAddingObjectsFromArray:c.groupTabs];
  for(RFActionButton* b in utilities){BOOL hasPan=NO,hasHold=NO;for(UIGestureRecognizer* g in b.gestureRecognizers){hasPan|=[g isKindOfClass:UIPanGestureRecognizer.class]&&g.delegate==c;hasHold|=[g isKindOfClass:UILongPressGestureRecognizer.class]&&g.delegate==c;}Check(hasPan&&hasHold,@"utility gesture recognizers missing");CGPoint before=b.center;Drag(c,b,CGPointMake(-40,70));Check(hypot(b.center.x-before.x,b.center.y-before.y)>10,@"utility did not move");Check(Contains(safe,b.frame),@"utility outside safe area");Check(c.editingLayout,@"utility drag left editor");}
  c.palette.hidden=NO;[c setNeedsLayout];[c layoutIfNeeded];
  auto* header=[c.palette viewWithTag:1];CGPoint before=c.palette.center;Drag(c,header,CGPointMake(120,-45));Check(fabs(c.palette.center.x-before.x-120)<1&&fabs(c.palette.center.y-before.y+45)<1,@"palette drag displacement");
  NSDictionary* positions=[c.preferences[@"positions"] copy];CGRect gear=c.gear.frame,palette=c.palette.frame;
  [c chooseEditButton];Check(c.palette.hidden,@"palette cannot close");[c chooseEditButton];Check(!c.palette.hidden,@"palette cannot reopen");
  [c finishEdit];[c removeFromSuperview];c=[[TestControls alloc]initWithWindow:nullptr frame:self.window.bounds];[self.window addSubview:c];c.gameplayVisible=YES;[c startEdit];[c layoutIfNeeded];
  utilities=[@[c.gear,c.collapse,c.done,c.editPicker] arrayByAddingObjectsFromArray:c.groupTabs];
  Check([positions isEqual:c.preferences[@"positions"]],@"positions did not survive recreation");Check(CGRectEqualToRect(gear,c.gear.frame)&&CGRectEqualToRect(palette,c.palette.frame),@"restored frames differ");
  Drag(c,c.gear,CGPointMake(10000,-10000));Drag(c,[c.palette viewWithTag:1],CGPointMake(-10000,10000));Check(Contains([c safeRect],c.gear.frame)&&Contains([c safeRect],c.palette.frame),@"extreme drag overflow");
  for(NSValue* size in @[[NSValue valueWithCGSize:CGSizeMake(844,390)],[NSValue valueWithCGSize:CGSizeMake(1180,820)],[NSValue valueWithCGSize:CGSizeMake(820,1180)]]){c.frame=(CGRect){CGPointZero,size.CGSizeValue};[c setNeedsLayout];[c layoutIfNeeded];for(UIView* v in [utilities arrayByAddingObjectsFromArray:c.buttons.allValues])Check(Contains([c safeRect],v.frame),@"resized control outside safe area");Check(Contains([c safeRect],c.palette.frame),@"resized palette outside safe area");Check(c.palette.bounds.size.width>=MIN(700.,[c safeRect].size.width*.55)&&c.palette.bounds.size.height>=MIN(330.,[c safeRect].size.height*.45),@"resized palette remains generous on phone and tablet");}
  c.frame=self.window.bounds;[c setNeedsLayout];[c layoutIfNeeded];Screen(self.window,@"moved");
  [c finishEdit];[c removeFromSuperview];[NSUserDefaults.standardUserDefaults removeObjectForKey:kPreferences];
  c=[[TestControls alloc]initWithWindow:nullptr frame:self.window.bounds];[self.window addSubview:c];c.gameplayVisible=YES;[c layoutIfNeeded];c.gameView=self.window.rootViewController.view;
  {std::lock_guard lock(hud::mutex);hud::published=editorHUD;}
  using namespace refrozen::ios;
  ResetCameraFollow();c.selectedCount=0;
  c.settingsPage=5;[c toggleSettings];
  auto* pending=(RFSettingsToggle*)Find(c.panel,@"rf.touch.option.cameraFollow");
  Check(pending&&pending.enabled,@"follow setting can arm before selection");
  [pending sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(cameraFollowEnabled.load()&&!cameraFollowAvailable.load(),@"follow setting waits for selection while suspended");
  Check([NSUserDefaults.standardUserDefaults dictionaryForKey:kPreferences][@"cameraFollow"]!=nil&&[[NSUserDefaults.standardUserDefaults dictionaryForKey:kPreferences][@"cameraFollow"] boolValue],@"follow intent saves immediately without a selection");
  pending=(RFSettingsToggle*)Find(c.panel,@"rf.touch.option.cameraFollow");
  Check(pending.indicator.on,@"rebuilt follow setting retains enabled indicator");
  [c layoutIfNeeded];[pending layoutIfNeeded];
  Check([pending hitTest:pending.indicator.center withEvent:nil]==pending,@"follow switch indicator forwards touch to its row");
  BeginCameraExploration();
  [pending sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(!cameraFollowEnabled.load()&&![c.preferences[@"cameraFollow"] boolValue],@"settings can disable follow during exploration");
  [c toggleSettings];
  [c actionDown:c.buttons[@"follow"]];Check(cameraFollowEnabled.load(),@"follow shortcut can arm before selection");
  BeginCameraExploration();[c actionDown:c.buttons[@"follow"]];
  Check(cameraFollowEnabled.load()&&!cameraFollowExploring.load(),@"follow shortcut resumes exploration without disabling intent");
  [c actionDown:c.buttons[@"follow"]];
  c.selectedCount=1;[c actionDown:c.buttons[@"follow"]];[c layoutIfNeeded];
  Check(cameraFollowEnabled.load()&&[c.buttons[@"follow"].accessibilityValue isEqual:@"1"],@"follow action arms and shows active state");
  [c actionDown:c.buttons[@"follow"]];Check(!cameraFollowEnabled.load(),@"follow action toggles off");
  c.settingsPage=5;[c toggleSettings];
  auto* follow=(RFSettingsToggle*)Find(c.panel,@"rf.touch.option.cameraFollow");
  Check(follow&&follow.enabled,@"follow setting available for selected unit");
  for(UIView* child in c.panelScroll.subviews)if([child isKindOfClass:UILabel.class]){
    Check(((UILabel*)child).text.length<55,@"controls settings contains controls without instruction paragraphs");
  }
  Check(!Find(c.panel,@"rf.touch.skill.help"),@"skill instructions live only in controls help");
  [follow sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(cameraFollowEnabled.load()&&!cameraFollowAvailable.load(),@"settings arms follow while pump suspended");
  auto* modes=(UISegmentedControl*)Find(c.panel,@"rf.touch.cameraFollow.mode");
  Check(modes&&modes.numberOfSegments==2&&modes.selectedSegmentIndex==0,@"both follow modes present with absolute default");
  modes.selectedSegmentIndex=1;[modes sendActionsForControlEvents:UIControlEventValueChanged];
  auto* buffer=(UISlider*)Find(c.panel,@"rf.touch.cameraFollow.buffer");
  Check(buffer&&buffer.enabled&&cameraFollowMode.load()==FollowMode::Buffered,@"buffered setting enables strength");
  buffer.value=240;[buffer sendActionsForControlEvents:UIControlEventValueChanged];
  Check(cameraFollowHalfLifeMs.load()==240,@"buffer strength routed to bridge");
  [c.panelScroll setContentOffset:CGPointZero];Screen(self.window,@"follow-settings");
  [c toggleSettings];[c removeFromSuperview];ResetCameraFollow();
  c=[[TestControls alloc]initWithWindow:nullptr frame:self.window.bounds];[self.window addSubview:c];c.gameplayVisible=YES;c.gameView=self.window.rootViewController.view;
  Check(cameraFollowEnabled.load()&&[c.preferences[@"cameraFollow"] boolValue],@"follow intent restores after process state reset");
  Check([c.preferences[@"cameraFollowMode"] intValue]==1&&[c.preferences[@"cameraFollowBuffer"] intValue]==240,@"follow preferences survive recreation");
  c.settingsPage=5;[c toggleSettings];modes=(UISegmentedControl*)Find(c.panel,@"rf.touch.cameraFollow.mode");
  modes.selectedSegmentIndex=0;[modes sendActionsForControlEvents:UIControlEventValueChanged];
  buffer=(UISlider*)Find(c.panel,@"rf.touch.cameraFollow.buffer");Check(!buffer.enabled&&cameraFollowMode.load()==FollowMode::Absolute,@"absolute disables unused strength");
  [c resetSettings];Check(!cameraFollowEnabled.load()&&![c.preferences[@"cameraFollow"] boolValue]&&cameraFollowMode.load()==FollowMode::Absolute&&cameraFollowHalfLifeMs.load()==120,@"reset restores follow defaults");
  [c toggleSettings];ResetCameraFollow();[c layoutIfNeeded];
  result[@"follow_controls_and_persistence"]=@YES;
  c.preferences[@"popupWithHUD"]=@YES;
#ifdef RF_POPUP_PRODUCTION_BRIDGE
  layout_test::prepare();
  for(unsigned i=0;i<10;++i){layout_test::memory[0x5020+i*20]=0;layout_test::memory[0x5024+i*20]=0;}
  layout_test::memory[0x5048]=0x6100;layout_test::memory[0x504c]=1; // Original group 3.
  layout_test::memory[0x6108]=0x7000;layout_test::memory[0x6104]=0xffffffff;
  [c updateCommandPopup];layout_test::present();[c updateCommandPopup];[c layoutIfNeeded];
  [c.preferences removeObjectForKey:@"language"];[c setNeedsLayout];[c layoutIfNeeded];
  BOOL groupEnglish=![NSLocale.preferredLanguages.firstObject hasPrefix:@"zh"];
  UILabel* badge=[c valueForKey:@"groupBadge"];
  Check(badge&&!badge.hidden&&[badge.text isEqual:groupEnglish?@"Group 3":@"编队 3"],@"owner group membership reaches localized badge");
  Check([c.buttons[@"group3"].accessibilityValue isEqual:groupEnglish?@"Selected group":@"当前编队"],@"selected group accessibility follows system language");
  Check(c.buttons[@"group3"].layer.borderWidth==2&&c.buttons[@"group2"].layer.borderWidth==0,@"only matched group button highlights");
  Check(!badge.userInteractionEnabled&&CGRectGetMinY(badge.frame)>CGRectGetMaxY(c.status.frame)&&CGRectContainsRect([c safeRect],badge.frame),@"group badge clears top bar and passes touches");
  for(NSString* lang in @[@"en",@"zh"]){c.preferences[@"language"]=lang;[c setNeedsLayout];[c layoutIfNeeded];
   Check([badge.text isEqual:[lang isEqual:@"en"]?@"Group 3":@"编队 3"],@"explicit group language override");}
  [c.preferences removeObjectForKey:@"language"];[c setNeedsLayout];[c layoutIfNeeded];
  Screen(c,@"control-group");
  Check([c hitTest:badge.center withEvent:nil]==nil,@"group label cannot intercept surface commands");
  NSInteger badgeRace=c.detectedRace;NSString* badgeMode=c.preferences[@"raceMode"];c.preferences[@"raceMode"]=@"auto";
  for(NSInteger race=0;race<4;++race){c.detectedRace=race;[c setNeedsLayout];[c layoutIfNeeded];Check(CGColorEqualToColor(badge.textColor.CGColor,[c accent].CGColor),@"group badge follows all four racial accents");}
  c.detectedRace=badgeRace;c.preferences[@"raceMode"]=badgeMode;
  layout_test::memory[0x50d8]=1;layout_test::memory[0x50d4]=0x6100; // Group10 shares these members.
  layout_test::present();[c updateCommandPopup];[c layoutIfNeeded];
  Check([badge.text isEqual:groupEnglish?@"Group 3 · 10":@"编队 3 · 10"],@"identical groups show every matching number");
  layout_test::memory[0x50d8]=0;layout_test::memory[0x50d4]=0;
  layout_test::now+=751;[c updateCommandPopup];[c layoutIfNeeded];Check(badge.hidden,@"stopped presentation expires visible badge");
  layout_test::present();[c updateCommandPopup];[c layoutIfNeeded];
  [c toggleSettings];[c layoutIfNeeded];Check(badge.hidden,@"group badge hidden by settings");[c toggleSettings];[c layoutIfNeeded];
  [c startEdit];[c layoutIfNeeded];Check(badge.hidden,@"group badge hidden during layout editing");[c finishEdit];[c layoutIfNeeded];

  c.preferences[@"bindings"][@"group3"]=@"4";[c setNeedsLayout];[c layoutIfNeeded];
  Check(c.buttons[@"group3"].layer.borderWidth==0,@"remapped group button follows its actual key");
  [c.preferences[@"bindings"] removeObjectForKey:@"group3"];
  c.hardwareKeyboard=YES;[c setNeedsLayout];[c layoutIfNeeded];
  Check(!badge.hidden&&c.buttons[@"group3"].hidden,@"group information survives keyboard shortcut hiding");c.hardwareKeyboard=NO;
  c.gameplayVisible=NO;[c updateCommandPopup];[c layoutIfNeeded];Check(badge.hidden,@"group badge absent from menus");c.gameplayVisible=YES;
  layout_test::memory[0x504c]=0;layout_test::memory[0x5048]=0;
  layout_test::present();[c updateCommandPopup];[c layoutIfNeeded];Check(badge.hidden&&c.buttons[@"group3"].layer.borderWidth==0,@"group reassignment clears badge and highlight");
  result[@"control_group_identity"]=@YES;
  layout_test::pick();layout_test::present();[c updateCommandPopup];
  if(c.bounds.size.height<420){
   // With roof y=.4, a 402pt phone offers only160.8pt above the model.
   // Twelve labelled cells need236pt plus the roof gap and toolbar clearance. Suppression is
   // correct. Move the synthetic camera, just as a player pans the real map,
   // before asserting the twelve-command bridge below. Never change fitting.
   auto crowded=refrozen::ios::popup::latest();
   Check(crowded&&fabs(crowded->anchor.y-.4)<.001&&c.commandPopup.hidden,@"phone roof without headroom suppresses popup");
   layout_test::memory[0x10164]=std::bit_cast<uint32_t>(-8.4f); // camera translation creates headroom for labelled grid
   layout_test::pick();layout_test::present();[c updateCommandPopup];
   result[@"phone_popup_headroom"]=@YES;
  }
  auto captured=refrozen::ios::popup::latest();
  result[@"production_popup_geometry"]=@{@"hasSnapshot":@(bool(captured)),@"anchorY":@(captured?captured->anchor.y:0),@"safe":NSStringFromCGRect([c safeRect]),@"frame":NSStringFromCGRect(c.commandPopup.frame),@"hidden":@(c.commandPopup.hidden)};
  Check(c.commandPopup&&!c.commandPopup.hidden,@"production capture reaches UIKit");
  NSInteger originalRace=c.detectedRace;NSString* originalMode=c.preferences[@"raceMode"];
  c.preferences[@"raceMode"]=@"auto";
  for(NSInteger race=0;race<4;++race){c.detectedRace=race;[c updateCommandPopup];
   Check(c.commandPopup.chromeRace==race&&c.commandPopup.subviews.count==14,@"popup frame uses player racial material");
  }
  c.detectedRace=originalRace;c.preferences[@"raceMode"]=originalMode;[c updateCommandPopup];
  // Real UIKit handlers -> production enable/capture/lease implementation.
  // Only guest memory, GPU copy, clock and original wndproc are boundaries.
  UIButton* command=(UIButton*)c.commandPopup.subviews.firstObject;
  [command sendActionsForControlEvents:UIControlEventTouchDown];[command sendActionsForControlEvents:UIControlEventTouchUpInside];
  const auto clicks=layout_test::clicks;
  [c toggleSettings];[c updateCommandPopup];layout_test::present();
  Check(c.panel&&!c.commandPopup&&!refrozen::ios::popup::latest(),@"settings suppresses production commands");
  [c toggleSettings];[c updateCommandPopup];layout_test::present();[c updateCommandPopup];
  Check(!c.panel&&c.commandPopup&&!c.commandPopup.hidden,@"settings close restores production popup without repick");
  layout_test::dispatch();Check(layout_test::clicks==clicks,@"settings invalidates pending production click");
  [c toggleCollapse];[c layoutIfNeeded];[c updateCommandPopup];layout_test::present();[c updateCommandPopup];
  Check(c.collapsed&&c.commandPopup&&!c.commandPopup.hidden,@"collapse handler restores production popup without repick");
  [c startEdit];[c updateCommandPopup];layout_test::present();Check(!c.commandPopup,@"editor suppresses production popup");
  [c finishEdit];[c updateCommandPopup];layout_test::present();[c updateCommandPopup];
  Check(c.commandPopup&&!c.commandPopup.hidden,@"finish editor restores production popup without repick");
  [c toggleSettings];[c updateCommandPopup];layout_test::memory[0x7010]++;
  [c toggleSettings];[c updateCommandPopup];layout_test::present();[c updateCommandPopup];
  Check(!c.commandPopup,@"changed production selection cannot revive popup");
  layout_test::memory[0x7010]--;layout_test::pick();layout_test::present();[c updateCommandPopup];
  Check(c.commandPopup&&!c.commandPopup.hidden,@"fresh pick restores production popup");
  command=(UIButton*)c.commandPopup.subviews.firstObject;
  [command sendActionsForControlEvents:UIControlEventTouchDown];[command sendActionsForControlEvents:UIControlEventTouchUpInside];layout_test::dispatch();
  Check(layout_test::clicks==clicks+1,@"restored production popup dispatches command");
  [c closeCommandPopup];layout_test::present();[c updateCommandPopup];Check(!c.commandPopup,@"camera dismissal still forgets old selection anchor");
  layout_test::pick();layout_test::present();[c updateCommandPopup];
  Check(c.commandPopup&&[c.preferences[@"popupAutoHide"] boolValue],@"popup auto hide defaults on");
  auto idleActivation=refrozen::ios::popup::latest()->activation;
  [NSRunLoop.mainRunLoop runUntilDate:[NSDate dateWithTimeIntervalSinceNow:3.1]];
  layout_test::present();[c updateCommandPopup];
  Check(!c.commandPopup&&refrozen::ios::popup::latest()->activation==idleActivation,@"UIKit idle hides despite fresh capture");
  layout_test::pick();layout_test::present();[c updateCommandPopup];
  Check(c.commandPopup,@"same unit repick opens new idle activation");
  command=(UIButton*)c.commandPopup.subviews.firstObject;[command sendActionsForControlEvents:UIControlEventTouchDown];
  [NSRunLoop.mainRunLoop runUntilDate:[NSDate dateWithTimeIntervalSinceNow:3.1]];
  layout_test::present();[c updateCommandPopup];Check(c.commandPopup&&c.commandPopup.touching,@"UIKit held command survives idle deadline");
  [command sendActionsForControlEvents:UIControlEventTouchCancel];[c updateCommandPopup];
  Check(c.commandPopup&&!c.commandPopup.touching,@"cancel clears held idle state");
  c.settingsPage=6;[c toggleSettings];
  RFSettingsToggle* idleOption=(RFSettingsToggle*)Find(c.panel,@"rf.touch.option.popupAutoHide");
  Check(idleOption&&idleOption.indicator.on,@"idle option exposed in settings");
  [idleOption sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(![c.preferences[@"popupAutoHide"] boolValue],@"idle setting toggles off");
  [c toggleSettings];layout_test::present();[c updateCommandPopup];
  [NSRunLoop.mainRunLoop runUntilDate:[NSDate dateWithTimeIntervalSinceNow:3.1]];
  layout_test::present();[c updateCommandPopup];Check(c.commandPopup,@"disabled idle retains UIKit commands");
  c.preferences[@"popupAutoHide"]=@YES;[c closeCommandPopup];
  result[@"popup_idle_controls"]=@YES;
  result[@"production_popup_bridge"]=@YES;
  // A displayed frame may already be 201ms old when a finger goes down.
  // Two ordinary 300ms captures during the hold must not expire the intent.
  layout_test::pick();layout_test::present();[c updateCommandPopup];
  command=(UIButton*)c.commandPopup.subviews.firstObject;
  layout_test::now+=201;
  [command sendActionsForControlEvents:UIControlEventTouchDown];
  layout_test::present();[c updateCommandPopup];layout_test::present();[c updateCommandPopup];
  TestCommandHold* skillHold=[TestCommandHold new];[command addGestureRecognizer:skillHold];skillHold.simulatedState=UIGestureRecognizerStateBegan;
  const auto beforeSkillHold=layout_test::clicks;
  layout_test::inputEvents.clear();layout_test::presentation={2360,1640,2360,1640,{0,0,2360,1640}};
  [c.commandPopup held:skillHold];layout_test::dispatch();
  Check(std::count_if(layout_test::inputEvents.begin(),layout_test::inputEvents.end(),[](const SDL_Event& e){return e.type==SDL_EVENT_MOUSE_MOTION&&e.motion.which==recomp::hle::nativeHUDPointer&&e.motion.state==0;})==1,@"popup hold hovers original HUD without buttons");
  Check(layout_test::clicks==beforeSkillHold,@"fresh identical skill hold inspects without clicking");
  [command sendActionsForControlEvents:UIControlEventTouchUpInside];layout_test::dispatch();
  Check(layout_test::clicks==beforeSkillHold,@"renewed skill hold release cannot cast");
  layout_test::present();[c updateCommandPopup];
  [command sendActionsForControlEvents:UIControlEventTouchDown];layout_test::memory[0xb168]++;
  layout_test::present();[c updateCommandPopup];[c.commandPopup held:skillHold];layout_test::dispatch();
  Check(layout_test::clicks==beforeSkillHold,@"changed skill identity cancels held command");
  layout_test::memory[0xb168]--;[command removeGestureRecognizer:skillHold];
  layout_test::present();[c updateCommandPopup];command=(UIButton*)c.commandPopup.subviews.firstObject;
  TestPan* skillSwipe=[TestPan new];[command addGestureRecognizer:skillSwipe];skillSwipe.simulatedState=UIGestureRecognizerStateChanged;
  [command sendActionsForControlEvents:UIControlEventTouchDown];skillSwipe.delta=CGPointMake(0,24);[c.commandPopup dragged:skillSwipe];layout_test::dispatch();
  Check(layout_test::clicks==beforeSkillHold+1&&layout_test::originalButton==3,@"popup downward swipe reaches original right button");
  [command sendActionsForControlEvents:UIControlEventTouchUpInside];layout_test::dispatch();
  Check(layout_test::clicks==beforeSkillHold+1,@"popup downward swipe release never casts");
  // Dispatch invalidates the sampled command image. Simulate the next frame
  // before another gesture, as the real presentation loop does.
  c.preferences[@"skillAutoGesture"]=@"hold";layout_test::present();[c updateCommandPopup];
  command=(UIButton*)c.commandPopup.subviews.firstObject;
  const auto beforeSwapped=layout_test::clicks;
  [command addGestureRecognizer:skillHold];[command sendActionsForControlEvents:UIControlEventTouchDown];
  [c.commandPopup held:skillHold];[command sendActionsForControlEvents:UIControlEventTouchUpInside];layout_test::dispatch();
  Check(layout_test::clicks==beforeSwapped+1&&layout_test::originalButton==3,@"popup swapped hold emits original right button once");
  layout_test::present();[c updateCommandPopup];command=(UIButton*)c.commandPopup.subviews.firstObject;
  [command addGestureRecognizer:skillSwipe];
  layout_test::inputEvents.clear();[command sendActionsForControlEvents:UIControlEventTouchDown];[c.commandPopup dragged:skillSwipe];
  [command sendActionsForControlEvents:UIControlEventTouchUpInside];layout_test::dispatch();
  Check(layout_test::clicks==beforeSwapped+1&&!layout_test::inputEvents.empty(),@"popup swapped swipe hovers without extra cast");
  [command removeGestureRecognizer:skillHold];c.preferences[@"skillAutoGesture"]=@"swipe";
  [command removeGestureRecognizer:skillSwipe];
  [c closeCommandPopup];
  layout_test::inventory();layout_test::present();
  RFGameGesture* inventoryGesture=[[RFGameGesture alloc]initWithOwner:c];c.gameGesture=inventoryGesture;[self.window addGestureRecognizer:inventoryGesture];
  TestFinger* finger=[TestFinger new];finger.point=CGPointMake(c.bounds.size.width*.55,c.bounds.size.height*.77);finger.time=10;
  auto begin=[&]{[inventoryGesture reset];[inventoryGesture touchesBegan:[NSSet setWithObject:finger] withEvent:nil];};
  auto end=[&]{[inventoryGesture touchesEnded:[NSSet setWithObject:finger] withEvent:nil];layout_test::dispatch();};
  // Expanded terrain occupies the old inventory rectangle. Invisible source
  // slots must not claim this finger before the world recognizer sees it.
  const auto savedHud=refrozen::ios::hud::current();
  {std::lock_guard lock(refrozen::ios::hud::mutex);refrozen::ios::hud::published=
    refrozen::ios::hud::layout({0,.04,1,1},{.01,.76,.18,.99},{.78,.16,.96,.40},1600,1200);}
  Check(![c inventoryAt:finger.point],@"hidden inventory never claims expanded terrain");
  const auto hiddenItemClicks=layout_test::clicks,hiddenItemOutputs=c.gestureOutputs;
  begin();finger.time+=.1;end();
  Check(layout_test::clicks==hiddenItemClicks&&c.gestureOutputs>hiddenItemOutputs,@"hidden occupied inventory forwards world gesture without item action");
  {std::lock_guard lock(refrozen::ios::hud::mutex);refrozen::ios::hud::published=savedHud;}
  const auto beforeItems=layout_test::clicks,outputCount=c.gestureOutputs;
  begin();finger.time=10.1;end();
  Check(layout_test::clicks==beforeItems+1&&layout_test::originalButton==1&&c.gestureOutputs==outputCount,@"inventory tap uses original left slot without world output");
  layout_test::memory[0x11b4]=0x9000;layout_test::present();finger.time=11;begin();finger.time=11.65;finger.point=CGPointMake(c.bounds.size.width*.5,c.bounds.size.height*.5);[inventoryGesture touchesMoved:[NSSet setWithObject:finger] withEvent:nil];finger.time=11.8;end();
  Check(layout_test::clicks==beforeItems+2&&layout_test::targetTaps==0,@"inventory drag waits for original targeting transition");
  layout_test::present();layout_test::dispatch();
  Check(layout_test::clicks==beforeItems+2&&layout_test::targetTaps==1&&std::abs(layout_test::targetX-.5f)<1e-5f&&std::abs(layout_test::targetY-.5f)<1e-5f&&c.gestureOutputs==outputCount,@"inventory hold drag queues one paced ground target without HUD helper");
  // The SDL consumer is covered by the real-SDL chain test. Restore this
  // fixture's normal controller explicitly; queueing is not game acceptance.
  layout_test::memory[0x11b4]=0x9000;
  layout_test::present();finger.point=CGPointMake(c.bounds.size.width*.55,c.bounds.size.height*.77);finger.time=12;begin();finger.time=12.1;finger.point=CGPointMake(c.bounds.size.width*.5,c.bounds.size.height*.5);[inventoryGesture touchesMoved:[NSSet setWithObject:finger] withEvent:nil];end();
  Check(layout_test::clicks==beforeItems+2&&layout_test::targetTaps==1&&c.gestureOutputs==outputCount,@"early inventory drag cancels without use/drop");
  layout_test::present();finger.point=CGPointMake(c.bounds.size.width*.55,c.bounds.size.height*.77);finger.time=13;begin();
  TestFinger* second=[TestFinger new];second.point=CGPointMake(50,50);second.time=13.1;
  [inventoryGesture touchesBegan:[NSSet setWithObject:second] withEvent:nil];
  [inventoryGesture touchesEnded:[NSSet setWithObject:second] withEvent:nil];end();
  Check(layout_test::clicks==beforeItems+2&&layout_test::targetTaps==1&&c.gestureOutputs==outputCount,@"second finger cancels inventory intent without pan/use");
  layout_test::present();finger.time=14;begin();[c releaseInputs];end();
  Check(layout_test::clicks==beforeItems+2&&layout_test::targetTaps==1,@"lifecycle release cancels inventory intent");
  [c updateCommandPopup]; // Foreground refresh restores sampling after releaseInputs.
  layout_test::inventory();layout_test::present();finger.point=CGPointMake(c.bounds.size.width*.55,c.bounds.size.height*.77);finger.time=15;begin();
  finger.time=15.65;finger.point=CGPointMake(c.bounds.size.width*.59,c.bounds.size.height*.77);[inventoryGesture touchesMoved:[NSSet setWithObject:finger] withEvent:nil];end();
  const auto beforeSlotTarget=layout_test::targetTaps;layout_test::present();layout_test::dispatch();
  Check(layout_test::targetTaps==beforeSlotTarget+1&&std::abs(layout_test::targetX-.59f)<1e-5f&&std::abs(layout_test::targetY-.77f)<1e-5f,@"inventory drag reaches another original slot");
  layout_test::memory[0x11b4]=0x9000;layout_test::present();
  // UIKit logical points -> Retina presentation -> source coordinates.
  // These off-centre targets catch an inverse FitRect applied twice.
  [c updateCommandPopup];
  const auto originalPresentation=layout_test::presentation;
  for(auto p: {recomp::gfx::Presentation{2360,1640,3200,1640,{420,0,2780,1640}},
               recomp::gfx::Presentation{2360,1640,2360,2000,{0,180,2360,1820}},
               recomp::gfx::Presentation{2360,1640,4720,3280,{0,0,4720,3280}}}){
    layout_test::presentation=p;layout_test::memory[0x11b4]=0x9000;layout_test::present();
    auto screen=[&](double x,double y){return CGPointMake(c.bounds.size.width*(p.rect.left+x*(p.rect.right-p.rect.left))/p.out_w,c.bounds.size.height*(p.rect.top+y*(p.rect.bottom-p.rect.top))/p.out_h);};
    finger.point=screen(.55,.77);finger.time+=2;
    auto converted=[c sourcePoint:finger.point];result[@"fitted_pre"]=@{@"pointX":@(converted?converted->x:-1),@"pointY":@(converted?converted->y:-1),@"hit":@(bool([c inventoryAt:finger.point]))};begin();
    finger.time+=.65;finger.point=screen(.3,.4);[inventoryGesture touchesMoved:[NSSet setWithObject:finger] withEvent:nil];finger.time+=.15;end();
    auto taps=layout_test::targetTaps;layout_test::present();layout_test::dispatch();
    result[@"fitted_debug"]=@{@"tapsBefore":@(taps),@"tapsAfter":@(layout_test::targetTaps),@"x":@(layout_test::targetX),@"y":@(layout_test::targetY),@"outW":@(p.out_w),@"sourceHit":@(bool([c inventoryAt:screen(.55,.77)]))};
    Check(layout_test::targetTaps==taps+1&&std::abs(layout_test::targetX-.3f)<1e-5f&&std::abs(layout_test::targetY-.4f)<1e-5f,@"UIKit fitted Retina inventory preserves off-centre source target");
  }
  layout_test::presentation=originalPresentation;layout_test::memory[0x11b4]=0x9000;layout_test::present();
  [self.window removeGestureRecognizer:inventoryGesture];c.gameGesture=nil;
  // Physical peripherals hide virtual UI, not the native finger inventory path.
  for(int device=0;device<2;++device){
    c.hardwareKeyboard=device==0;c.hardwareMouse=device==1;
    layout_test::pick();[c updateCommandPopup];layout_test::present();[c updateCommandPopup];
    Check(!c.commandPopup,@"hardware hides virtual command popup");
    Check(bool([c inventoryAt:CGPointMake(c.bounds.size.width*.55,c.bounds.size.height*.77)]),@"hardware retains direct finger inventory sampling");
  }
  c.hardwareKeyboard=NO;c.hardwareMouse=NO;[c updateCommandPopup];
  result[@"production_inventory_gestures"]=@YES;
  // Drive the real UIKit recognizer and joystick, rather than extracted
  // handlers. UITouch delivery and the SDL sink remain explicit boundaries.
  layout_test::liveWindow=true;layout_test::memory[0x5010]=0;
  c.forceBoxSelection=NO;c.commandMode=NO;c.collapsed=NO;
  [c.preferences removeObjectForKey:@"cameraDragFingers"];
  RFGameGesture* cameraGesture=[[RFGameGesture alloc]initWithOwner:c];
  c.gameGesture=cameraGesture;[self.window addGestureRecognizer:cameraGesture];
  auto countOutput=[](Kind kind,int code,bool down){return std::count_if(gestureTrace.begin(),gestureTrace.end(),[&](const Output& e){return e.kind==kind&&e.code==code&&e.down==down;});};
  auto armFollow=[&]{SetCameraFollowAvailable(true);SetCameraFollowEnabled(true);Check(cameraFollowEnabled.load(),@"camera test starts with an armed follow lock");};
  auto resetCameraGesture=[&]{[cameraGesture reset];gestureTrace.clear();layout_test::inputEvents.clear();};
  TestFinger* first=[TestFinger new];first.point=CGPointMake(300,200);first.time=30;
  resetCameraGesture();armFollow();layout_test::present();
  first.point=CGPointMake(c.bounds.size.width*.1,c.bounds.size.height*.85);
  [cameraGesture touchesBegan:[NSSet setWithObject:first] withEvent:nil];
  Check(cameraFollowExploring.load()&&cameraFollowEnabled.load(),@"UIKit original minimap suspends follow without clearing intent");
  [cameraGesture touchesEnded:[NSSet setWithObject:first] withEvent:nil];
  Check(cameraFollowExploring.load()&&countOutput(Kind::Button,SDL_BUTTON_LEFT,true)==1&&countOutput(Kind::Button,SDL_BUTTON_MIDDLE,true)==0,@"UIKit minimap retains original left click and exploration after release");
  // Default drag must box-select even with an empty guest selection.
  resetCameraGesture();first.point=CGPointMake(300,200);
  Check(![c singlePanAt:first.point],@"default empty selection reserves one finger for box selection");
  [cameraGesture touchesBegan:[NSSet setWithObject:first] withEvent:nil];
  first.point=CGPointMake(380,240);[cameraGesture touchesMoved:[NSSet setWithObject:first] withEvent:nil];
  [cameraGesture touchesEnded:[NSSet setWithObject:first] withEvent:nil];
  Check(countOutput(Kind::Button,SDL_BUTTON_LEFT,true)==1&&countOutput(Kind::Button,SDL_BUTTON_LEFT,false)==1&&countOutput(Kind::Button,SDL_BUTTON_MIDDLE,true)==0,@"default UIKit drag sends box selection not camera movement");
  c.preferences[@"cameraDragFingers"]=@1;
  const auto cameraHud=refrozen::ios::hud::current();
  {std::lock_guard lock(refrozen::ios::hud::mutex);refrozen::ios::hud::published=
    refrozen::ios::hud::layout({0,.04,1,1},{.01,.76,.18,.99},{.78,.16,.96,.40},1600,1200);}
  c.preferences[@"hideHUD"]=@YES;
  resetCameraGesture();armFollow();
  Check([c singlePanAt:first.point],@"hidden old minimap is pannable terrain");
  [cameraGesture touchesBegan:[NSSet setWithObject:first] withEvent:nil];
  Check(!cameraFollowExploring.load(),@"hidden old minimap never enters map exploration");
  first.point=CGPointMake(first.point.x+40,first.point.y);[cameraGesture touchesMoved:[NSSet setWithObject:first] withEvent:nil];
  [cameraGesture touchesEnded:[NSSet setWithObject:first] withEvent:nil];
  Check(countOutput(Kind::Button,SDL_BUTTON_MIDDLE,true)==1,@"hidden old minimap forwards world camera pan");
  resetCameraGesture();armFollow();first.point=CGPointMake(c.bounds.size.width*.87,c.bounds.size.height*.28);
  Check(![c singlePanAt:first.point],@"detached displayed minimap reserves click");
  [cameraGesture touchesBegan:[NSSet setWithObject:first] withEvent:nil];
  Check(cameraFollowExploring.load(),@"detached displayed minimap enters exploration");
  [cameraGesture touchesEnded:[NSSet setWithObject:first] withEvent:nil];
  Check(countOutput(Kind::Button,SDL_BUTTON_LEFT,true)==1&&countOutput(Kind::Button,SDL_BUTTON_MIDDLE,true)==0,@"detached minimap retains left click instead of world pan");
  {std::lock_guard lock(refrozen::ios::hud::mutex);refrozen::ios::hud::published=cameraHud;}
  c.preferences[@"hideHUD"]=@NO;
  result[@"native_hud_input_provenance"]=@YES;
  resetCameraGesture();armFollow();first.point=CGPointMake(300,200);
  [cameraGesture touchesBegan:[NSSet setWithObject:first] withEvent:nil];
  Check(!cameraFollowExploring.load(),@"world touch does not impersonate minimap navigation");
  [cameraGesture touchesCancelled:[NSSet setWithObject:first] withEvent:nil];
  Check([c singlePanAt:first.point],@"empty normal selection enables real UIKit single pan");
  resetCameraGesture();armFollow();
  [cameraGesture touchesBegan:[NSSet setWithObject:first] withEvent:nil];
  first.point=CGPointMake(380,240);[cameraGesture touchesMoved:[NSSet setWithObject:first] withEvent:nil];
  [cameraGesture touchesEnded:[NSSet setWithObject:first] withEvent:nil];
  Check(countOutput(Kind::Button,SDL_BUTTON_MIDDLE,true)==1&&countOutput(Kind::Button,SDL_BUTTON_MIDDLE,false)==1&&
        countOutput(Kind::Button,SDL_BUTTON_LEFT,true)==0&&cameraFollowEnabled.load()&&cameraFollowManual.load()==0,@"UIKit single pan owns middle and restores automatic follow");
  Check(std::any_of(layout_test::inputEvents.begin(),layout_test::inputEvents.end(),[](const SDL_Event& e){return e.type==SDL_EVENT_MOUSE_MOTION&&(e.motion.state&SDL_BUTTON_MMASK)&&e.motion.xrel>0&&e.motion.yrel>0;}),@"UIKit pan delivers native relative motion with finger direction");
  // With a selection, simultaneous equal finger translations must pan, never
  // pinch, deselect or produce a left click as the remaining finger lifts.
  layout_test::memory[0x5010]=1;
  Check([c singlePanAt:first.point],@"explicit single finger camera works with selected units");
  c.preferences[@"cameraDragFingers"]=@2;
  Check(![c singlePanAt:first.point],@"two finger camera reserves single finger for selected units");
  resetCameraGesture();armFollow();first.point=CGPointMake(300,200);second.point=CGPointMake(500,200);
  NSSet* pair=[NSSet setWithObjects:first,second,nil];
  [cameraGesture touchesBegan:pair withEvent:nil];
  first.point=CGPointMake(380,240);second.point=CGPointMake(580,240);
  [cameraGesture touchesMoved:pair withEvent:nil];
  [cameraGesture touchesEnded:[NSSet setWithObject:first] withEvent:nil];
  second.point=CGPointMake(600,260);[cameraGesture touchesMoved:[NSSet setWithObject:second] withEvent:nil];
  [cameraGesture touchesEnded:[NSSet setWithObject:second] withEvent:nil];
  Check(countOutput(Kind::Button,SDL_BUTTON_MIDDLE,true)==1&&countOutput(Kind::Button,SDL_BUTTON_MIDDLE,false)==1&&
        countOutput(Kind::Button,SDL_BUTTON_LEFT,true)==0&&std::none_of(gestureTrace.begin(),gestureTrace.end(),[](const Output& e){return e.kind==Kind::Zoom;})&&countOutput(Kind::Cancel,27,false)==0,@"UIKit paired translation never pinches or clicks on finger lift");
  Check(cameraFollowEnabled.load()&&cameraFollowManual.load()==0,@"UIKit paired pan restores automatic follow");
  resetCameraGesture();armFollow();
  first.point=CGPointMake(300,200);second.point=CGPointMake(500,200);
  [cameraGesture touchesBegan:pair withEvent:nil];
  first.point=CGPointMake(260,200);second.point=CGPointMake(540,200);
  [cameraGesture touchesMoved:pair withEvent:nil];[cameraGesture touchesEnded:pair withEvent:nil];
  Check(std::any_of(gestureTrace.begin(),gestureTrace.end(),[](const Output& e){return e.kind==Kind::Zoom&&e.code>0;})&&
        countOutput(Kind::Button,SDL_BUTTON_MIDDLE,true)==0&&cameraFollowEnabled.load(),@"UIKit pinch zoom retains follow without middle drag");
  Check(std::any_of(layout_test::inputEvents.begin(),layout_test::inputEvents.end(),[](const SDL_Event& e){return e.type==SDL_EVENT_MOUSE_WHEEL&&e.wheel.y>0&&e.wheel.which==SDL_TOUCH_MOUSEID&&e.wheel.direction==SDL_MOUSEWHEEL_NORMAL;}),@"UIKit pinch emits native wheel with matching zoom direction");
  // Cancellation releases an active camera drag exactly once.
  c.preferences[@"cameraDragFingers"]=@1;layout_test::memory[0x5010]=0;resetCameraGesture();first.point=CGPointMake(300,200);
  [cameraGesture touchesBegan:[NSSet setWithObject:first] withEvent:nil];first.point=CGPointMake(340,220);
  [cameraGesture touchesMoved:[NSSet setWithObject:first] withEvent:nil];
  [c releaseInputs];[c releaseInputs];
  // releaseInputs owns the held-button set directly, so observe the actual
  // SDL queue, including releases that do not originate from outputs:.
  auto middleEdges=[](bool down){return std::count_if(layout_test::inputEvents.begin(),layout_test::inputEvents.end(),[&](const SDL_Event& raw){SDL_Event decoded{};bool tap=false;return recomp::hle::DecodeNativeTouchButton(raw,&decoded,&tap)&&decoded.button.button==SDL_BUTTON_MIDDLE&&decoded.button.down==down&&!tap;});};
  Check(middleEdges(true)==1&&middleEdges(false)==1,@"UIKit lifecycle releases camera middle once");
  [self.window removeGestureRecognizer:cameraGesture];c.gameGesture=nil;
  RFJoystickButton* stick=(RFJoystickButton*)c.buttons[@"joystick"];
  [c setControl:@"joystick" visible:YES];[c layoutIfNeeded];
  Check(stick.inputEnabled,@"visible joystick accepts direct finger");
  const CGFloat radius=MAX(1.,stick.bounds.size.width*.34);
  first.point=CGPointMake(CGRectGetMidX(stick.bounds)+radius,CGRectGetMidY(stick.bounds));
  layout_test::keyEdges.clear();armFollow();
  UIGestureRecognizer* stickGesture=nil;
  for(UIGestureRecognizer* g in stick.gestureRecognizers)if([NSStringFromClass(g.class) isEqual:@"RFJoystickGesture"])stickGesture=g;
  Check(stickGesture!=nil,@"camera stick owns direct recognizer instead of UIButton tracking hooks");
  [stickGesture touchesBegan:[NSSet setWithObject:first] withEvent:nil];
  Check(stickGesture.state==UIGestureRecognizerStateBegan,@"deflected direct stick claims finger before layout editor");
  UILongPressGestureRecognizer* stickHold=nil;
  for(UIGestureRecognizer* g in stick.gestureRecognizers)if([g isKindOfClass:UILongPressGestureRecognizer.class])stickHold=(UILongPressGestureRecognizer*)g;
  Check(stickHold&&![c gestureRecognizerShouldBegin:stickHold],@"deflected joystick must not be cancelled by long-press editor");
  Check(cameraStickSample.load()!=0&&layout_test::keyEdges.empty(),@"UIKit stick publishes analog sample without duplicate arrows");
  [stickGesture touchesEnded:[NSSet setWithObject:first] withEvent:nil];
  Check(cameraStickSample.load()==0&&layout_test::keyEdges.empty()&&CGPointEqualToPoint(stick.displacement,CGPointZero)&&cameraFollowEnabled.load()&&cameraFollowManual.load()==0,@"UIKit joystick analog release resets sample and follow gate");
  // Cover movement, UIKit cancellation and an idle centre separately from
  // button tracking. A second finger must not steal or release the owner.
  RFJoystickGesture* direct=[[RFJoystickGesture alloc]initWithStick:stick];direct.delegate=c;[stick addGestureRecognizer:direct];
  layout_test::keyEdges.clear();
  first.point=CGPointMake(CGRectGetMidX(stick.bounds),CGRectGetMidY(stick.bounds));
  [direct touchesBegan:[NSSet setWithObject:first] withEvent:nil];
  Check(layout_test::keyEdges.empty()&&[c gestureRecognizerShouldBegin:stickHold],@"stick centre keeps layout hold without camera input");
  first.point=CGPointMake(first.point.x+radius,first.point.y);[direct touchesMoved:[NSSet setWithObject:first] withEvent:nil];
  Check(direct.state==UIGestureRecognizerStateBegan&&cameraStickSample.load()!=0&&std::bit_cast<float>(uint32_t(cameraStickSample.load()))>.99&&layout_test::keyEdges.empty(),@"moving stick centre claims direct camera input");
  const auto sample=cameraStickSample.load();second.point=CGPointZero;
  [direct touchesBegan:[NSSet setWithObject:second] withEvent:nil];[direct touchesEnded:[NSSet setWithObject:second] withEvent:nil];
  Check(cameraStickSample.load()==sample,@"extra finger cannot steal stick");
  [direct touchesCancelled:[NSSet setWithObject:first] withEvent:nil];
  Check(cameraStickSample.load()==0&&layout_test::keyEdges.empty()&&CGPointEqualToPoint(stick.displacement,CGPointZero)&&cameraFollowManual.load()==0,@"direct stick cancellation releases camera and follow gate");
  [direct reset];Check(cameraStickSample.load()==0&&layout_test::keyEdges.empty(),@"direct stick reset does not duplicate release");
  Check([c gestureRecognizer:direct shouldReceiveTouch:first],@"gameplay accepts direct stick recognizer");
  c.editingLayout=YES;Check(![c gestureRecognizer:direct shouldReceiveTouch:first],@"layout editor owns stick drag instead of camera");c.editingLayout=NO;
  [stick removeGestureRecognizer:direct];
  layout_test::liveWindow=false;ResetCameraFollow();
  // Exercise the actual installed display link, not a manually called update.
  // The SDL boundary advertises no windows; attach just this isolated overlay.
  c.hidden=NO;c.gameplayVisible=YES;c.editingLayout=NO;c.panel=nil;
  RFInstallTouchControls();layout_test::prepare();
  if(c.bounds.size.height<420)layout_test::memory[0x10164]=std::bit_cast<uint32_t>(-8.4f);
  overlays[@1]=c;[c updateCommandPopup];
  Check([commandPopupTimer isKindOfClass:CADisplayLink.class],@"popup position refresh uses display link");
  layout_test::pick();layout_test::present();
  [NSRunLoop.mainRunLoop runUntilDate:[NSDate dateWithTimeIntervalSinceNow:.12]];
  Check(c.commandPopup&&!c.commandPopup.hidden,@"display link publishes popup without manual update");
  const auto previousY=c.commandPopup.frame.origin.y;
  layout_test::memory[0x10164]=std::bit_cast<uint32_t>(std::bit_cast<float>(layout_test::memory[0x10164])+.2f);
  layout_test::present();
  [NSRunLoop.mainRunLoop runUntilDate:[NSDate dateWithTimeIntervalSinceNow:.12]];
  Check(std::abs(c.commandPopup.frame.origin.y-previousY)>1,@"display link tracks live camera projection");
  RFUninstallTouchControls();
  Check(!commandPopupTimer&&overlays.count==0,@"uninstall releases display link and overlays");
  result[@"popup_display_link"]=@YES;
  [self.window addSubview:c];
  // Explicit world right-command mode must not turn a short skill tap into autocast.
  layout_test::prepare();refrozen::ios::popup::setEnabled(true);layout_test::present();
  TestHeldGesture* skillGesture=[[TestHeldGesture alloc]initWithOwner:c];
  layout_test::liveWindow=true;[self.window addGestureRecognizer:skillGesture];c.gameGesture=skillGesture;
  c.commandMode=YES;[skillGesture reset];gestureTrace.clear();layout_test::inputEvents.clear();
  first.point=CGPointMake(c.bounds.size.width*.82,c.bounds.size.height*.92);
  Check(bool([c commandAt:first.point]),@"original HUD skill available for gesture test");
  const auto savedSkillHud=refrozen::ios::hud::current();
  {std::lock_guard lock(refrozen::ios::hud::mutex);refrozen::ios::hud::published=
    refrozen::ios::hud::layout({0,.04,1,1},{.01,.76,.18,.99},{.78,.16,.96,.40},1600,1200);}
  Check(![c commandAt:first.point],@"hidden skill never claims expanded terrain");
  [skillGesture touchesBegan:[NSSet setWithObject:first] withEvent:nil];
  [skillGesture touchesEnded:[NSSet setWithObject:first] withEvent:nil];
  Check(countOutput(Kind::Button,SDL_BUTTON_RIGHT,true)==1&&countOutput(Kind::Button,SDL_BUTTON_LEFT,true)==0,@"hidden skill forwards world command gesture");
  {std::lock_guard lock(refrozen::ios::hud::mutex);refrozen::ios::hud::published=savedSkillHud;}
  [skillGesture reset];gestureTrace.clear();layout_test::inputEvents.clear();
  [skillGesture touchesBegan:[NSSet setWithObject:first] withEvent:nil];
  [skillGesture touchesEnded:[NSSet setWithObject:first] withEvent:nil];
  Check(countOutput(Kind::Button,SDL_BUTTON_LEFT,true)==1&&countOutput(Kind::Button,SDL_BUTTON_RIGHT,true)==0,@"short skill tap stays left in world command mode");
  [skillGesture reset];gestureTrace.clear();
  [skillGesture touchesBegan:[NSSet setWithObject:first] withEvent:nil];
  first.point=CGPointMake(first.point.x+1,first.point.y+24);[skillGesture touchesMoved:[NSSet setWithObject:first] withEvent:nil];
  Check(countOutput(Kind::Button,SDL_BUTTON_RIGHT,true)==1&&countOutput(Kind::Button,SDL_BUTTON_LEFT,true)==0,@"HUD downward swipe uses right without left drag");
  [skillGesture touchesEnded:[NSSet setWithObject:first] withEvent:nil];
  Check(countOutput(Kind::Button,SDL_BUTTON_RIGHT,true)==1&&countOutput(Kind::Button,SDL_BUTTON_LEFT,true)==0,@"HUD downward swipe consumes release");
  c.preferences[@"skillAutoGesture"]=@"hold";[skillGesture reset];gestureTrace.clear();
  first.point=CGPointMake(c.bounds.size.width*.82,c.bounds.size.height*.92);
  [skillGesture touchesBegan:[NSSet setWithObject:first] withEvent:nil];
  c.preferences[@"skillAutoGesture"]=@"swipe"; // This touch retains the mapping captured at press.
  first.point=CGPointMake(first.point.x,first.point.y+24);[skillGesture touchesMoved:[NSSet setWithObject:first] withEvent:nil];[skillGesture touchesEnded:[NSSet setWithObject:first] withEvent:nil];
  Check(countOutput(Kind::Button,SDL_BUTTON_RIGHT,true)==0&&countOutput(Kind::Button,SDL_BUTTON_LEFT,true)==0&&!gestureTrace.empty(),@"HUD swapped swipe inspects using press-time mapping");
  first.point=CGPointMake(c.bounds.size.width*.82,c.bounds.size.height*.92);
  [skillGesture reset];gestureTrace.clear();
  [skillGesture touchesBegan:[NSSet setWithObject:first] withEvent:nil];
  [skillGesture touchesBegan:[NSSet setWithObject:second] withEvent:nil];
  first.point=CGPointMake(first.point.x,first.point.y+30);[skillGesture touchesMoved:[NSSet setWithObject:first] withEvent:nil];
  [skillGesture touchesEnded:[NSSet setWithObjects:first,second,nil] withEvent:nil];
  Check(countOutput(Kind::Button,SDL_BUTTON_RIGHT,true)==0&&countOutput(Kind::Button,SDL_BUTTON_LEFT,true)==0,@"HUD extra finger cancels entire skill sequence");
  first.point=CGPointMake(c.bounds.size.width*.82,c.bounds.size.height*.92);
  // Yield the main queue: a nested run loop inside this GCD block would
  // prevent the production dispatch_after callback from being serviced.
  [skillGesture reset];gestureTrace.clear();layout_test::inputEvents.clear();
  [skillGesture touchesBegan:[NSSet setWithObject:first] withEvent:nil];
  result[@"utilities"]=@(utilities.count);result[@"actions_moved"]=@(actionsMoved);
  result[@"production_overlay"]=@YES;result[@"game_runtime_tested"]=@NO;
  dispatch_after(dispatch_time(DISPATCH_TIME_NOW,700*NSEC_PER_MSEC),dispatch_get_main_queue(),^{
   @try {
    Check(countOutput(Kind::Button,SDL_BUTTON_RIGHT,true)==0&&countOutput(Kind::Button,SDL_BUTTON_LEFT,true)==0,@"HUD delayed hold inspects without clicking");
    [skillGesture touchesEnded:[NSSet setWithObject:first] withEvent:nil];
    Check(countOutput(Kind::Button,SDL_BUTTON_LEFT,true)==0&&countOutput(Kind::Button,SDL_BUTTON_RIGHT,true)==0,@"HUD long release never casts again");
    Check(std::count_if(layout_test::inputEvents.begin(),layout_test::inputEvents.end(),[](const SDL_Event& raw){SDL_Event decoded{};bool tap=false;return recomp::hle::DecodeNativeTouchButton(raw,&decoded,&tap)&&decoded.button.button==SDL_BUTTON_RIGHT&&decoded.button.down&&!tap;})==0,@"HUD inspection never sends SDL right button");
    [skillGesture reset];gestureTrace.clear();layout_test::inputEvents.clear();c.commandMode=NO;
    [skillGesture touchesBegan:[NSSet setWithObject:first] withEvent:nil];
    [skillGesture touchesCancelled:[NSSet setWithObject:first] withEvent:nil];
   }@catch(NSException* e){result[@"passed"]=@NO;result[@"failure"]=e.reason;[self.window removeGestureRecognizer:skillGesture];c.gameGesture=nil;layout_test::liveWindow=false;[self writeResult:result];return;}
   dispatch_after(dispatch_time(DISPATCH_TIME_NOW,700*NSEC_PER_MSEC),dispatch_get_main_queue(),^{
    @try {
     Check(countOutput(Kind::Button,SDL_BUTTON_RIGHT,true)==0,@"cancelled HUD hold cannot autocast");
     result[@"production_skill_holds"]=@YES;result[@"production_camera_gestures"]=@YES;result[@"passed"]=@YES;
    }@catch(NSException* e){result[@"passed"]=@NO;result[@"failure"]=e.reason;}
    [self.window removeGestureRecognizer:skillGesture];c.gameGesture=nil;
    layout_test::inventory();layout_test::now+=300;layout_test::present();
    TestHeldGesture* itemGesture=[[TestHeldGesture alloc]initWithOwner:c];c.gameGesture=itemGesture;[self.window addGestureRecognizer:itemGesture];
    TestFinger* itemFinger=[TestFinger new];itemFinger.time=100;itemFinger.point=CGPointMake(c.bounds.size.width*.55,c.bounds.size.height*.77);
    const auto itemClicks=layout_test::clicks;layout_test::inputEvents.clear();
    [itemGesture touchesBegan:[NSSet setWithObject:itemFinger] withEvent:nil];
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW,700*NSEC_PER_MSEC),dispatch_get_main_queue(),^{
     @try {
      layout_test::dispatch();
      auto motions=[] {return std::count_if(layout_test::inputEvents.begin(),layout_test::inputEvents.end(),[](const SDL_Event& e){return e.type==SDL_EVENT_MOUSE_MOTION&&e.motion.which==recomp::hle::nativeHUDPointer&&e.motion.state==0;});};
      Check(motions()==1&&layout_test::clicks==itemClicks,@"inventory delayed hold hovers without clicking");
      itemFinger.time=100.7;[itemGesture touchesEnded:[NSSet setWithObject:itemFinger] withEvent:nil];layout_test::dispatch();
      Check(layout_test::clicks==itemClicks,@"inventory held release never arms drop");
      Check(c.inventoryActions&&Find(c.inventoryActions,@"rf.inventory.drop"),@"inventory hold offers explicit drop give actions");
      UIButton* use=(UIButton*)Find(c.inventoryActions,@"rf.inventory.use");
      [use sendActionsForControlEvents:UIControlEventTouchUpInside];layout_test::dispatch();
      Check(layout_test::clicks==itemClicks+1&&layout_test::originalButton==1&&!c.inventoryActions,@"inventory action bar uses original left click");
      [itemGesture reset];layout_test::inputEvents.clear();layout_test::present();
      itemFinger.time=102;[itemGesture touchesBegan:[NSSet setWithObject:itemFinger] withEvent:nil];
      layout_test::memory[0x40074]++;layout_test::present();
     }@catch(NSException* e){result[@"passed"]=@NO;result[@"failure"]=e.reason;[self.window removeGestureRecognizer:itemGesture];c.gameGesture=nil;layout_test::liveWindow=false;[self writeResult:result];return;}
     dispatch_after(dispatch_time(DISPATCH_TIME_NOW,700*NSEC_PER_MSEC),dispatch_get_main_queue(),^{
      @try {
       layout_test::dispatch();
       Check(layout_test::inputEvents.empty()&&layout_test::clicks==itemClicks+1&&!c.inventoryActions,@"inventory hold rechecks complete identity");
       itemFinger.time=102.7;[itemGesture touchesEnded:[NSSet setWithObject:itemFinger] withEvent:nil];layout_test::dispatch();
       Check(layout_test::clicks==itemClicks+1,@"stale inventory release never drops");
       result[@"production_inventory_holds"]=@YES;
      }@catch(NSException* e){result[@"passed"]=@NO;result[@"failure"]=e.reason;}
      [self.window removeGestureRecognizer:itemGesture];c.gameGesture=nil;layout_test::liveWindow=false;[self writeResult:result];
     });
    });
   });
  });return;
#else
  [c setNeedsLayout];
  c.preferences[@"hideHUD"]=@YES;[c save];
  {
   std::lock_guard lock(hud::mutex);
   hud::published=hud::layout({0,.04,1,1},{.01,.76,.18,.99},{.78,.16,.96,.40},1600,1200);
  }
  NSString* fixtureBase=[NSBundle.mainBundle pathForResource:@"PopupFixtures" ofType:nil];
  NSArray* kinds=[NSFileManager.defaultManager fileExistsAtPath:[fixtureBase stringByAppendingPathComponent:@"militia.json"]]?@[@"hall",@"worker",@"militia"]:@[@"hall",@"worker"];
  for(NSString* kind in kinds){
   UIImageView* background=[[UIImageView alloc]initWithFrame:c.gameView.bounds];NSString* base=[NSBundle.mainBundle pathForResource:@"PopupFixtures" ofType:nil];background.image=[UIImage imageWithContentsOfFile:[base stringByAppendingPathComponent:[kind stringByAppendingString:@".png"]]];[c.gameView addSubview:background];
   layout_test::frame=Fixture(kind);
   if(c.bounds.size.height<420){
    // Recorded tablet roofs do not provide phone headroom for labelled cells.
    // Keep the captured art and explicitly adjust the synthetic camera for
    // visibility lifecycle tests. The bridge separately tests insufficient
    // room at its original roof and actual camera projection.
    auto adjusted=std::make_shared<popup::Snapshot>(*layout_test::frame);
    adjusted->anchor.y=.82;layout_test::frame=adjusted;
    result[@"phone_fixture_camera_adjusted"]=@YES;
   }
   [c updateCommandPopup];
   Check(layout_test::enabled&&c.commandPopup&&!c.commandPopup.hidden,@"selected real guest fixture popup invisible");
   CGFloat roof=layout_test::frame->anchor.y*c.gameView.bounds.size.height;
   CGFloat gap=refrozen::ios::popup::halfCentimeterPoints(UIDevice.currentDevice.userInterfaceIdiom==UIUserInterfaceIdiomPad,UIScreen.mainScreen.nativeScale);
   const CGFloat roofX=layout_test::frame->anchor.x*c.gameView.bounds.size.width;
   Check(CGRectGetMaxY(c.commandPopup.frame)<=roof-gap+.001||CGRectGetMinY(c.commandPopup.frame)>=roof+gap-.001||
         CGRectGetMaxX(c.commandPopup.frame)<=roofX-gap+.001||CGRectGetMinX(c.commandPopup.frame)>=roofX+gap-.001,@"popup overlaps model roof clearance");
   Check(c.commandPopup.subviews.count==14,@"original command cells missing");
   for(UIView* slot in c.commandPopup.subviews)if(!slot.hidden)Check(slot.bounds.size.width>=44&&slot.bounds.size.height>=44,@"popup targets too small");
   CheckPopupTargets(c,self.window);
   Screen(self.window,[kind stringByAppendingString:@"-popup"]);
   c.gameplayVisible=NO;[c updateCommandPopup];Check(!layout_test::enabled&&!c.commandPopup,@"menu retains popup");c.gameplayVisible=YES;[c updateCommandPopup];Check(c.commandPopup&&!c.commandPopup.hidden,@"popup not restored after gameplay visibility");
   c.preferences[@"hideControls"]=@YES;[c save];[c layoutIfNeeded];[c updateCommandPopup];
   Check(c.collapsed&&layout_test::enabled&&c.commandPopup&&!c.commandPopup.hidden,@"hidden fixed controls must retain contextual popup");
   CheckPopupTargets(c,self.window);
   c.preferences[@"hideControls"]=@NO;[c save];[c layoutIfNeeded];[c updateCommandPopup];
   c.hidden=YES;[c updateCommandPopup];Check(!layout_test::enabled&&!c.commandPopup,@"hidden overlay retains contextual popup");c.hidden=NO;
   c.editingLayout=YES;[c updateCommandPopup];Check(!layout_test::enabled&&!c.commandPopup,@"layout editor retains contextual popup");c.editingLayout=NO;
   c.panel=[UIView new];[c updateCommandPopup];Check(!layout_test::enabled&&!c.commandPopup,@"settings retains contextual popup");c.panel=nil;
   [c updateCommandPopup];Check(layout_test::enabled&&c.commandPopup&&!c.commandPopup.hidden,@"contextual popup not restored after settings");
   // Original militia occupancy recorded from Booty Bay, not inferred from
   // screenshots or a nonzero layout rectangle. Preserve original slot tags.
   auto militia=std::make_shared<refrozen::ios::popup::Snapshot>(*layout_test::frame);militia->id+=100;
   for(unsigned i=0;i<12;++i){const bool occupied=i<=4||i==10;militia->state.cells[i].visible=occupied;militia->state.cells[i].words[10]=occupied?i+1:0;}
   layout_test::frame=militia;[c updateCommandPopup];unsigned visible=0;
   const unsigned compactColumns=c.commandPopup.bounds.size.height==132?6:3;
   for(UIButton* slot in c.commandPopup.subviews){if(slot.tag<0)continue;const unsigned i=unsigned(slot.tag);const bool occupied=i<=4||i==10;
    Check(slot.hidden!=occupied,@"militia empty original commands hidden");
    if(occupied){Check(slot.frame.origin.x==16+(visible%compactColumns)*96&&slot.frame.origin.y==14+(visible/compactColumns)*104,@"militia command positions packed without terrain holes");++visible;}
   }
   Check(visible==6&&c.commandPopup.bounds.size.height==(compactColumns==6?132:236),@"militia popup shrinks to occupied rows");
   CheckPopupTargets(c,self.window);Screen(self.window,[kind stringByAppendingString:@"-compact-popup"]);
   [background removeFromSuperview];
  }
  // Production panel and original slot routing, with actual captured artwork.
  c.hidden=YES;
  RFCommandPopup* pages=[RFCommandPopup new];pages.sdlID=7;
  pages.english=[NSLocale.preferredLanguages.firstObject hasPrefix:@"en"];
  [self.window addSubview:pages];
  auto root=std::make_shared<popup::Snapshot>(*Fixture(@"worker"));root->worker=true;root->activation=700;
  for(unsigned i=0;i<12;++i)root->state.cells[i].visible=i==0||i==5||i==8;
  root->state.cells[0].command[2]=0xd0012;root->state.cells[5].command[2]=0xd0039;
  root->state.cells[8].command[2]=0xd001b;root->state.cells[8].command[4]=0x20;
  CGRect pageSafe=CGRectInset(self.window.bounds,20,40);CGPoint pageAnchor=CGPointMake(CGRectGetMidX(pageSafe),CGRectGetMaxY(pageSafe));
  auto showPage=[&](std::shared_ptr<const popup::Snapshot> f){layout_test::frame=f;[pages showSnapshot:f anchor:pageAnchor safe:pageSafe accent:c.accent avoid:{}];};
  auto calls=layout_test::queueCalls;showPage(root);
  Check(layout_test::queueCalls==calls+1&&layout_test::queuedSlot==8&&pages.hidden,@"worker defaults to original building page once");
  showPage(root);Check(layout_test::queueCalls==calls+1,@"worker automatic page switch never repeats per capture");
  auto buildings=std::make_shared<popup::Snapshot>(*root);buildings->id+=100;
  for(unsigned i=0;i<12;++i)buildings->state.cells[i].visible=i==0||i==3||i==8;
  buildings->state.cells[0].command[2]=0x68686f75;buildings->state.cells[3].command[2]=0x68626172;
  buildings->state.cells[8].command[2]=851976;buildings->state.cells[8].command[4]=0;
  showPage(buildings);
  UIButton* turn=(UIButton*)Find(pages,@"rf.command.page");
  Check(!pages.hidden&&turn&&!turn.hidden&&Contains(pages.bounds,turn.frame)&&turn.bounds.size.height>=44,@"worker page navigation visible and contained");
  Check([[turn titleForState:UIControlStateNormal] containsString:@"1/2"],@"building page numbered first");
  unsigned buildingsVisible=0;
  for(UIButton* button in pages.subviews)if(button.tag>=0&&!button.hidden){++buildingsVisible;Check(button.tag==0||button.tag==3,@"building page excludes original cancel cell");Check(CGRectGetMaxY(button.frame)<=turn.frame.origin.y,@"worker navigation never overlaps command labels");}
  Check(buildingsVisible==2,@"worker building page preserves every available building");
  Screen(self.window,@"worker-buildings-first");
  [turn sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(layout_test::queueCalls==calls+2&&layout_test::queuedSlot==8&&layout_test::queuedFrame==buildings,@"worker other page uses original cancel slot");
  showPage(root);
  Check(!pages.hidden&&[[turn titleForState:UIControlStateNormal] containsString:@"2/2"]&&layout_test::queueCalls==calls+2,@"worker other page stays selected across captures");
  unsigned otherVisible=0;
  for(UIButton* button in pages.subviews)if(button.tag>=0&&!button.hidden){++otherVisible;Check(button.tag==0||button.tag==5,@"worker other page packs only other commands");}
  Check(otherVisible==2,@"worker other commands retained");
  [turn layoutIfNeeded];
  UILabel* pageLabel=turn.titleLabel;
  CALayer* presented=pageLabel.layer.presentationLayer;
  result[@"worker_page_label_diagnostic"]=@{@"text":pageLabel.text?:@"",@"alpha":@(pageLabel.alpha),@"opacity":@(pageLabel.layer.opacity),@"presented":@(presented?presented.opacity:1),@"animations":pageLabel.layer.animationKeys?:@[],@"frame":NSStringFromCGRect(pageLabel.frame)};
  Check([pageLabel.text containsString:@"2/2"]&&!pageLabel.hidden&&pageLabel.alpha>.99&&(!presented||presented.opacity>.99)&&Contains(turn.bounds,pageLabel.frame)&&pageLabel.bounds.size.width>0,@"worker page title immediately readable after switch");
  Screen(self.window,@"worker-other-page");
  [turn sendActionsForControlEvents:UIControlEventTouchUpInside];
  Check(layout_test::queueCalls==calls+3&&layout_test::queuedSlot==8&&layout_test::queuedFrame==root,@"worker return to buildings uses original build slot");
  auto reselected=std::make_shared<popup::Snapshot>(*root);reselected->activation++;
  showPage(reselected);Check(layout_test::queueCalls==calls+4,@"worker fresh selection opens buildings again");
  auto edge=std::make_shared<popup::Snapshot>(*root);edge->worker=false;edge->activation=800;
  for(unsigned i=0;i<12;++i)edge->state.cells[i].visible=i<6;
  const CGFloat inwardGap=popup::halfCentimeterPoints(UIDevice.currentDevice.userInterfaceIdiom==UIUserInterfaceIdiomPad,UIScreen.mainScreen.nativeScale);
  for(unsigned side=0;side<5;++side){
   CGPoint anchor=CGPointMake(side==0||side==3?CGRectGetMinX(pageSafe)+3:side==1||side==4?CGRectGetMaxX(pageSafe)-3:CGRectGetMidX(pageSafe),side>=2?CGRectGetMinY(pageSafe)+3:CGRectGetMidY(pageSafe));
   ++edge->id;[pages showSnapshot:edge anchor:anchor safe:pageSafe accent:c.accent avoid:{}];
   Check(!pages.hidden&&Contains(pageSafe,pages.frame),@"edge popup contained in safe frame");
   if(side==0||side==3)Check(CGRectGetMinX(pages.frame)>=anchor.x+inwardGap-.01,@"left edge UIKit panel opens inward");
   if(side==1||side==4)Check(CGRectGetMaxX(pages.frame)<=anchor.x-inwardGap+.01,@"right edge UIKit panel opens inward");
   if(side==2)Check(CGRectGetMinY(pages.frame)>=anchor.y+inwardGap-.01,@"top edge UIKit panel opens inward");
  }
  Screen(self.window,@"edge-popup-inward");result[@"edge_popup_inward"]=@YES;
  [pages removeFromSuperview];c.hidden=NO;result[@"worker_building_pages"]=@YES;
  result[@"popup_guest_fixture_rendered"]=@YES;
#endif

  result[@"passed"]=@YES;result[@"utilities"]=@(utilities.count);result[@"actions_moved"]=@(actionsMoved);result[@"production_overlay"]=@YES;result[@"game_runtime_tested"]=@NO;
 }@catch(NSException* e){result[@"passed"]=@NO;result[@"failure"]=e.reason?:e.name;}
 NSData* json=[NSJSONSerialization dataWithJSONObject:result options:NSJSONWritingPrettyPrinted error:nil];[json writeToFile:[NSHomeDirectory() stringByAppendingString:@"/Documents/result.json"] atomically:YES];
}
@end
int main(int argc,char**argv){@autoreleasepool{return UIApplicationMain(argc,argv,nil,NSStringFromClass(App.class));}}
