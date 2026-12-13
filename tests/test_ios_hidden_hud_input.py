#!/usr/bin/env python3
"""O2 host execution of unchanged ObjC++ hit-test methods; UIKit/guest are boundaries.

The simulator recognizer test remains separate. This test can run when
CoreSimulator cannot finish an app launch; it is not device input evidence.
"""
from pathlib import Path
import os, subprocess, sys

ROOT = Path(__file__).resolve().parents[1]
source = Path(os.environ.get('REFROZEN_TOUCH_SOURCE', ROOT/'platform/ios/game'))
text = (source/'TouchControls.mm').read_text()
methods = []
for name in ['displayPoint', 'sourcePoint', 'minimapAt', 'commandAt', 'inventoryAt', 'singlePanAt']:
    # Definitions start at column zero. Declarations have no opening brace.
    matches = [line for line in text.splitlines() if line.startswith('- (') and
               name+':(CGPoint)point {' in line]
    if not matches:
        assert name in ('displayPoint', 'minimapAt'), name
        continue
    assert len(matches) == 1, name
    start = text.index(matches[0])
    methods.append(text[start:text.index('\n}', start)+2])
out = ROOT/'build/hidden-hud-input';out.mkdir(parents=True, exist_ok=True)
fixture = r'''
#import <Foundation/Foundation.h>
#import <CoreGraphics/CoreGraphics.h>
#include "HudPresentation.h"
#include "CommandPopup.h"
#include "TouchControlsModel.h"
#include "CameraGesturePreferences.h"
#include <cstdio>
using namespace refrozen::ios;
using RFPoint=refrozen::ios::Point;
enum { UIApplicationStateActive=0 };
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
@end
@implementation UIView
- (CGPoint)convertPoint:(CGPoint)p fromView:(id)view {return p;}
@end
namespace recomp {
void* g_proc=(void*)1;
bool EvalGuestExpr(const char*,uint32_t* v){*v=0;return true;}
}
namespace recomp::gfx {
struct PixelRect{int left,top,right,bottom;};
struct Presentation {int src_w,src_h,out_w,out_h;PixelRect rect;};
Presentation presented{1600,1200,1600,1200,{0,0,1600,1200}};
Presentation LastPresentation(){return presented;}
}
int selection=0;
template<class Read> bool normalSelectionMode(Read){return true;}
template<class Read> int localSelectionCount(Read){return selection;}
namespace refrozen::ios::popup {
bool teleportArmed(){return false;}
bool surfaceMinimap(Point p){return hud::inside({.01,.76,.18,.99},p);}
std::optional<State> surfaceCommand(Point p){return hud::inside({.8,.8,.98,.98},p)?std::optional<State>(State{}):std::nullopt;}
std::optional<InventoryHit> surfaceInventory(Point p){return hud::inside({.5,.74,.7,.9},p)?std::optional<InventoryHit>(InventoryHit{}):std::nullopt;}
}
@interface RFControls:UIView
@property BOOL gameplayVisible,editingLayout,hidden,commandMode,forceBoxSelection;
@property(strong) id panel,window;
@property(strong) UIView* gameView;
@property(strong) NSMutableDictionary* preferences;
- (std::optional<popup::Point>)displayPoint:(CGPoint)p;
- (std::optional<popup::Point>)sourcePoint:(CGPoint)p;
- (BOOL)minimapAt:(CGPoint)p;
- (std::optional<popup::State>)commandAt:(CGPoint)p;
- (std::optional<popup::InventoryHit>)inventoryAt:(CGPoint)p;
- (BOOL)singlePanAt:(CGPoint)p;
@end
@implementation RFControls
''' + '\n'.join(methods) + r'''
@end
void check(bool ok,const char* message){if(!ok){fprintf(stderr,"FAIL %s\n",message);exit(1);}}
int main(){@autoreleasepool {
 auto c=[RFControls new];c.gameplayVisible=YES;c.window=[NSObject new];
 c.bounds=CGRectMake(0,0,800,600);c.gameView=[UIView new];c.gameView.bounds=c.bounds;
 c.preferences=[@{@"hideHUD":@NO,@"cameraDragFingers":@1} mutableCopy];
 check(bool([c inventoryAt:CGPointMake(440,462)]),"visible inventory retains original hit");
 check(bool([c commandAt:CGPointMake(680,552)]),"visible skill retains original hit");
 check(![c singlePanAt:CGPointMake(80,510)],"visible minimap reserves click");
 hud::published=hud::layout({0,.04,1,1},{.01,.76,.18,.99},{.78,.16,.96,.40},1600,1200);
 c.preferences[@"hideHUD"]=@YES;
 check(![c inventoryAt:CGPointMake(440,462)],"hidden inventory never claims expanded terrain");
 check(![c commandAt:CGPointMake(680,552)],"hidden skill never claims expanded terrain");
 check([c singlePanAt:CGPointMake(80,510)],"hidden old minimap is pannable terrain");
 check(![c singlePanAt:CGPointMake(696,168)],"detached displayed minimap reserves click");
 auto p=[c sourcePoint:CGPointMake(696,168)];
 check(p&&std::abs(p->x-.095)<1e-6&&std::abs(p->y-.875)<1e-6,"detached minimap inverse applies once");
 for(auto presentation:{recomp::gfx::Presentation{1600,1200,2400,1200,{400,0,2000,1200}},
                        recomp::gfx::Presentation{1600,1200,1600,1600,{0,200,1600,1400}}}){
  recomp::gfx::presented=presentation;
  auto screen=[&](double x,double y){auto r=presentation.rect;return CGPointMake(800*(r.left+x*(r.right-r.left))/presentation.out_w,600*(r.top+y*(r.bottom-r.top))/presentation.out_h);};
  check([c singlePanAt:screen(.1,.85)],"fitted old minimap remains world");
  check(![c singlePanAt:screen(.87,.28)],"fitted detached minimap reserves click");
 }
 recomp::gfx::presented={1600,1200,1600,1200,{0,0,1600,1200}};
 check(hud::placeSidebar(hud::published,{.02,.09,.97,.98},.71,1600,1200),"sidebar fits safe area");
 auto target=[&](size_t i,popup::Point p){
   auto panel=hud::published.panels[i];
   auto point=hud::transfer(p,panel.source,panel.target);
   return CGPointMake(point.x*800,point.y*600);
 };
 check(bool([c commandAt:target(2,{.85,.92})]),"sidebar command mapped to original command");
 check(bool([c inventoryAt:target(1,{.55,.77})]),"sidebar inventory mapped to original item");
 check(![c singlePanAt:target(1,{.55,.77})],"sidebar never starts camera panning");
 check([c minimapAt:target(0,{.09,.86})],"sidebar minimap input");
 check(![c inventoryAt:CGPointMake(440,462)],"old sidebar inventory area is world");
 hud::published={};c.preferences[@"hideHUD"]=@NO;
 recomp::gfx::presented={1600,1200,1600,1200,{0,0,1600,1200}};
 check(bool([c inventoryAt:CGPointMake(440,462)])&&bool([c commandAt:CGPointMake(680,552)]),"restoring HUD restores slot gestures");
 puts("PASS hidden HUD input methods (UIKit delivery and guest dispatch excluded)");
}}
'''
(out/'test.mm').write_text(fixture)
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-fobjc-arc','-Wno-incomplete-implementation',
                '-I'+str(source),str(out/'test.mm'),'-framework','Foundation','-framework','CoreGraphics',
                '-o',str(out/'test')],check=True,timeout=45)
subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'test')],check=True,timeout=20)
