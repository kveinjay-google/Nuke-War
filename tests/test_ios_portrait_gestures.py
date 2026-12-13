#!/usr/bin/env python3
"""O2 production ObjC++ recognizer + mapping/persistence methods on host.

Only UIKit delivery, window presentation and SDL/guest queues are doubles.
The real hold timer, touch routing, cancellation and normalized positions run.
"""
from pathlib import Path
import os,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
source=Path(os.environ.get('REFROZEN_TOUCH_SOURCE',ROOT/'platform/ios/game'))
text=(source/'TouchControls.mm').read_text()
start=text.index('@implementation RFGameGesture {')
gesture=text[start:text.index('\n@end',start)+5]
methods=[]
for name in ['displayPoint','portraitPoint','portraitAt','movePortrait','syncPortraits']:
 lines=['- (void)syncPortraits {'] if name=='syncPortraits' else [l for l in text.splitlines() if l.startswith('- (') and name+':' in l and l.endswith('{')]
 assert len(lines)==1,(name,lines)
 a=text.index(lines[0]);methods.append(text[a:text.index('\n}',a)+2])
out=ROOT/'build/portrait-gesture-tests';out.mkdir(parents=True,exist_ok=True)
fixture=r'''
#import <Foundation/Foundation.h>
#import <CoreGraphics/CoreGraphics.h>
#import <CoreFoundation/CoreFoundation.h>
#include "TouchControlsModel.h"
#include "PortraitLayout.h"
#include "HudPresentation.h"
#include "CommandPopup.h"
#include "CommandGestureModel.h"
#include "SkillGesturePreferences.h"
#include <map>
using namespace refrozen::ios;
using RFPoint=refrozen::ios::Point;
enum {SDL_BUTTON_LEFT=1,SDL_BUTTON_RIGHT=3,UITouchTypeDirect=0,UIImpactFeedbackStyleLight=0,UIApplicationStateActive=0};
void BeginCameraExploration(){}
namespace recomp::gfx {
struct PixelRect{int left,top,right,bottom;};struct Presentation{int src_w,src_h,out_w,out_h;PixelRect rect;};
Presentation presented{1600,1200,1600,1200,{0,0,1600,1200}};Presentation LastPresentation(){return presented;}
}
namespace refrozen::ios::popup {bool queueInventory(const InventoryHit&,uint32_t,std::optional<Point>,int){return false;}}
@interface UIApplication:NSObject
+ (instancetype)sharedApplication;
@property int applicationState;
@end
@implementation UIApplication
+ (instancetype)sharedApplication {static UIApplication* app=[UIApplication new];return app;}
@end
@interface UIView:NSObject
@property CGRect bounds;
- (CGPoint)convertPoint:(CGPoint)p fromView:(id)view;
- (CGPoint)convertPoint:(CGPoint)p toView:(id)view;
@end
@implementation UIView
- (CGPoint)convertPoint:(CGPoint)p fromView:(id)view{return p;}
- (CGPoint)convertPoint:(CGPoint)p toView:(id)view{return p;}
@end
@interface UITouch:NSObject
@property CGPoint point;
@property double timestamp;
- (CGPoint)locationInView:(id)view;
@end
@implementation UITouch
- (CGPoint)locationInView:(id)view{return self.point;}
@end
@interface UIEvent:NSObject @end
@implementation UIEvent @end
enum {UIGestureRecognizerStatePossible,UIGestureRecognizerStateBegan,UIGestureRecognizerStateChanged,UIGestureRecognizerStateEnded,UIGestureRecognizerStateCancelled};
@interface UIGestureRecognizer:NSObject
@property int state;
@property BOOL cancelsTouchesInView,delaysTouchesBegan,delaysTouchesEnded;
@property(strong) NSArray* allowedTouchTypes;
- (instancetype)initWithTarget:(id)target action:(SEL)action;
- (void)reset;
@end
@implementation UIGestureRecognizer
- (instancetype)initWithTarget:(id)target action:(SEL)action{return [super init];}
- (void)reset{self.state=UIGestureRecognizerStatePossible;}
@end
@interface UIImpactFeedbackGenerator:NSObject
- (instancetype)initWithStyle:(int)style;
- (void)impactOccurred;
@end
@implementation UIImpactFeedbackGenerator
- (instancetype)initWithStyle:(int)style{return [super init];}
- (void)impactOccurred{}
@end
NSString* PortraitID(unsigned slot){return slot==7?@"portrait.worker":[NSString stringWithFormat:@"portrait.hero.%u",slot];}
std::vector<Output> trace;unsigned saves=0;
@interface RFControls:UIView
@property BOOL gameplayVisible,editingLayout,hidden,commandMode;
@property unsigned sdlID;
@property(strong) id panel,window;
@property(strong) UIView* gameView;
@property(strong) NSMutableDictionary* preferences;
- (std::optional<popup::Point>)displayPoint:(CGPoint)p;
- (CGPoint)portraitPoint:(popup::Point)p;
- (std::optional<unsigned>)portraitAt:(CGPoint)p;
- (void)movePortrait:(unsigned)slot point:(CGPoint)p frame:(popup::Rect)frame save:(BOOL)save;
- (void)syncPortraits;
- (void)suspendHeroMovement;
- (void)save;
- (CGRect)safeRect;
- (BOOL)minimapAt:(CGPoint)p;
- (BOOL)singlePanAt:(CGPoint)p;
- (std::optional<popup::Point>)sourcePoint:(CGPoint)p;
- (std::optional<popup::InventoryHit>)inventoryAt:(CGPoint)p;
- (std::optional<popup::State>)commandAt:(CGPoint)p;
- (void)outputs:(const std::vector<Output>&)outputs;
@end
@implementation RFControls
- (void)suspendHeroMovement {}
- (void)save {++saves;[self syncPortraits];}
- (CGRect)safeRect{return CGRectMake(10,0,780,600);}
- (BOOL)minimapAt:(CGPoint)p{return hud::inside(hud::current().mapDestination,{p.x/800,p.y/600});}
- (BOOL)singlePanAt:(CGPoint)p{return YES;}
- (std::optional<popup::Point>)sourcePoint:(CGPoint)p{return [self displayPoint:p];}
- (std::optional<popup::InventoryHit>)inventoryAt:(CGPoint)p{return {};}
- (std::optional<popup::State>)commandAt:(CGPoint)p{return {};}
- (void)outputs:(const std::vector<Output>&)outputs{trace.insert(trace.end(),outputs.begin(),outputs.end());}
@METHODS@
@end
@interface RFGameGesture:UIGestureRecognizer
@property(weak) RFControls* owner;
@end
@GESTURE@
void check(bool ok,const char* message){if(!ok){fprintf(stderr,"FAIL %s\n",message);exit(1);}}
void publish(unsigned slot=0,uint32_t object=0x2000){portraits::Snapshot s;s.ui=0x1000;s.born=portraits::now();s.frames[slot]={object,{.025,.1,.075,.15}};portraits::publish(s);}
void waitHold(){CFRunLoopRunInMode(kCFRunLoopDefaultMode,.58,false);}
bool near(double a,double b){return std::abs(a-b)<1e-6;}
int main(){@autoreleasepool {
 auto c=[RFControls new];c.gameplayVisible=YES;c.window=[NSObject new];c.bounds=CGRectMake(0,0,800,600);
 c.gameView=[UIView new];c.gameView.bounds=c.bounds;c.preferences=[@{@"positions":[NSMutableDictionary dictionary]} mutableCopy];
 auto g=[[RFGameGesture alloc]initWithOwner:c];auto f=[UITouch new];f.point=CGPointMake(40,75);auto set=[NSSet setWithObject:f];
 auto begin=[&]{[g reset];trace.clear();f.point=CGPointMake(40,75);publish();[g touchesBegan:set withEvent:nil];};
 auto buttons=[](int b){return std::count_if(trace.begin(),trace.end(),[&](const Output& o){return o.kind==Kind::Button&&o.code==b&&o.down;});};
 c.commandMode=YES;begin();[g touchesEnded:set withEvent:nil];
 check(buttons(1)==1&&!buttons(3)&&trace.size()==3,"portrait short tap uses original left selection even in right command mode");
 begin();waitHold();f.point=CGPointMake(240,135);[g touchesMoved:set withEvent:nil];[g touchesEnded:set withEvent:nil];
 auto p=portraits::savedTargets()[0];
 check(trace.empty()&&saves==1&&p&&near(p->x,.30)&&near(p->y,.225),"hold drag commits one normalized position without world or selection events");
 NSArray* stored=c.preferences[@"positions"][@"portrait.hero.0"];
 check(stored&&near([stored[0] doubleValue],.3),"hero position saved independently");
 portraits::setTarget(0,{});[c syncPortraits];check(portraits::savedTargets()[0]&&near(portraits::savedTargets()[0]->y,.225),"saved portrait position restored on next initialization");
 begin();f.point=CGPointMake(60,75);[g touchesMoved:set withEvent:nil];waitHold();[g touchesEnded:set withEvent:nil];
 check(trace.empty()&&saves==1,"drag before long hold cannot select or issue world order");
 begin();waitHold();f.point=CGPointMake(340,235);[g touchesMoved:set withEvent:nil];
 auto second=[UITouch new];second.point=CGPointMake(500,300);auto two=[NSSet setWithObject:second];[g touchesBegan:two withEvent:nil];[g touchesEnded:set withEvent:nil];[g touchesEnded:two withEvent:nil];
 check(trace.empty()&&saves==1&&near(portraits::savedTargets()[0]->x,.3),"second finger cancels and restores target without click pan or save");
 begin();waitHold();f.point=CGPointMake(400,250);[g touchesMoved:set withEvent:nil];[g touchesCancelled:set withEvent:nil];
 check(trace.empty()&&saves==1&&near(portraits::savedTargets()[0]->x,.3),"touch cancellation restores predrag target");
 begin();waitHold();f.point=CGPointMake(400,250);[g touchesMoved:set withEvent:nil];[g reset];
 check(trace.empty()&&saves==1&&near(portraits::savedTargets()[0]->x,.3),"lifecycle recognizer reset restores predrag target");
 begin();publish(0,0x9000);[g touchesEnded:set withEvent:nil];check(trace.empty()&&saves==1,"replaced native object rejects delayed tap");
 begin();portraits::publish({});[g touchesEnded:set withEvent:nil];check(trace.empty()&&saves==1,"leaving game rejects delayed tap");
 begin();c.panel=[NSObject new];[g touchesEnded:set withEvent:nil];check(trace.empty()&&saves==1,"opening settings rejects delayed tap");c.panel=nil;
 begin();waitHold();c.hidden=YES;[g touchesEnded:set withEvent:nil];check(trace.empty()&&saves==1,"inactive overlay cannot commit portrait drag");c.hidden=NO;
 for(auto presentation:{recomp::gfx::Presentation{1600,1200,2400,1200,{400,0,2000,1200}},recomp::gfx::Presentation{1600,1200,1600,1600,{0,200,1600,1400}}}){
  recomp::gfx::presented=presentation;publish();auto point=[c portraitPoint:{.05,.125}];auto inverse=[c displayPoint:point];
  check(inverse&&near(inverse->x,.05)&&near(inverse->y,.125)&&[c portraitAt:point]==0,"portrait inverse mapping handles horizontal and vertical black bars");
 }
 recomp::gfx::presented={1600,1200,1600,1200,{0,0,1600,1200}};
 publish();hud::published=hud::layout({0,.04,1,1},{.01,.76,.18,.99},{.78,.16,.96,.40},1600,1200);
 check([c portraitAt:CGPointMake(40,75)]==0,"hidden bottom HUD retains original hero hit");
 [c movePortrait:0 point:CGPointMake(0,0) frame:{.025,.1,.075,.15} save:YES];p=portraits::savedTargets()[0];
 check(p&&near(p->x,.0475)&&near(p->y,.09),"whole portrait clamped inside safe margins below resource strip");
 [c movePortrait:0 point:CGPointMake(800,600) frame:{.025,.1,.075,.15} save:YES];p=portraits::savedTargets()[0];
 check(p&&near(p->x,.9525)&&near(p->y,hud::consoleTop.load()-.025),"whole portrait stays above console and right edge");
 [c movePortrait:0 point:CGPointMake(696,168) frame:{.025,.1,.075,.15} save:YES];p=portraits::savedTargets()[0];
 check(p&&(p->x+.025<=.78||p->x-.025>=.96||p->y+.025<=.16||p->y-.025>=.40),"portrait drop never disappears beneath detached minimap");
 hud::published={};[g reset];trace.clear();publish(7);f.point=CGPointMake(40,75);[g touchesBegan:set withEvent:nil];waitHold();f.point=CGPointMake(480,240);[g touchesMoved:set withEvent:nil];[g touchesEnded:set withEvent:nil];
 check(trace.empty()&&c.preferences[@"positions"][@"portrait.worker"]&&near([c.preferences[@"positions"][@"portrait.worker"][0] doubleValue],.6),"idle worker supports same independent long hold drag");
 [c.preferences[@"positions"] removeAllObjects];[c syncPortraits];check(!portraits::savedTargets()[0]&&!portraits::savedTargets()[7],"recommended layout clears persisted native targets");
 puts("PASS production portrait recognizer, hold timer, cancellation, mapping and persistence (UIKit delivery separate)");
}}
'''.replace('@METHODS@','\n'.join(methods)).replace('@GESTURE@',gesture)
(out/'test.mm').write_text(fixture)
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-fobjc-arc','-fblocks','-Wno-incomplete-implementation','-I'+str(source),str(out/'test.mm'),'-framework','Foundation','-framework','CoreFoundation','-framework','CoreGraphics','-o',str(out/'test')],check=True,timeout=45)
subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','15','--threads','8',str(out/'test')],check=True,timeout=20)
