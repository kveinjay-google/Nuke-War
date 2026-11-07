#!/usr/bin/env python3
"""Run actual Objective-C++ SDL touch-emission methods on Mac, no device/UI.

SDL_PushEvent is a recording sink. Gesture decisions and production methods
are executed, not reimplemented. This does not test UIKit delivery or guest
message provenance, which remain separate integration requirements.
"""
from pathlib import Path
import os, subprocess, sys
TREE=Path(__file__).resolve().parents[1]
ROOT=Path(os.environ.get('REFROZEN_ROOT',TREE))
source=Path(os.environ.get('REFROZEN_TOUCH_SOURCE',TREE/'platform/ios/game/TouchControls.mm')).read_text()
model=Path(os.environ.get('REFROZEN_CONTROLS_SOURCE',TREE/'platform/ios/game'))
out=ROOT/'build/touch-event-origin-tests';out.mkdir(parents=True,exist_ok=True)
def method(start,end):
 return source[source.index(start):source.index(end,source.index(start))]
fixture=r'''
#import <Foundation/Foundation.h>
#include <SDL3/SDL.h>
#include "runtime/hle/native_touch_event.h"
#include "TouchControlsModel.h"
#include "TouchJoystickModel.h"
#include "CameraFollow.h"
#include <set>
#include <vector>
using namespace refrozen::ios;
using RFPoint=refrozen::ios::Point;
constexpr SDL_MouseID kNativeTouch=SDL_TOUCH_MOUSEID;
static std::vector<SDL_Event> recorded;
extern "C" Uint32 SDL_RegisterEvents(int){return SDL_EVENT_USER+17;}
extern "C" SDL_Window* SDL_GetWindowFromID(SDL_WindowID id){return id?reinterpret_cast<SDL_Window*>(1):nullptr;}
extern "C" SDL_Keycode SDL_GetKeyFromScancode(SDL_Scancode scan, SDL_Keymod, bool){return scan==SDL_SCANCODE_BACKSPACE?SDLK_BACKSPACE:SDLK_UNKNOWN;}
extern "C" bool SDL_PushEvent(SDL_Event* event){recorded.push_back(*event);return true;}
@interface RFJoystickButton:NSObject
@property(nonatomic) RFPoint displacement;
@end
@implementation RFJoystickButton
@end
@interface RFControls:NSObject {
 std::set<Uint8> _heldMouse;
 RFPoint _pointer;
 KeyHolds _keys;
 CameraJoystick _joystick;
}
@property(nonatomic) SDL_WindowID sdlID;
@property(nonatomic) NSUInteger selectionCancels;
@property(nonatomic) NSUInteger popupCloses;
@property(nonatomic) BOOL editingLayout;
@property(nonatomic) BOOL collapsed;
@property(nonatomic) BOOL hidden;
@property(nonatomic,strong) NSObject* panel;
- (void)cancelSelection:(BOOL)selectionOnly;
- (void)closeCommandPopup;
- (void)outputs:(const std::vector<Output>&)outputs;
@end
@implementation RFControls
- (void)cancelSelection:(BOOL)selectionOnly {if(selectionOnly)self.selectionCancels++;}
- (void)closeCommandPopup {self.popupCloses++;}
- (RFPoint)windowPoint:(RFPoint)p {return p;}
'''
fixture+=method('- (void)sendKey:', '- (RFPoint)windowPoint:')
fixture+=method('- (void)backspaceText {', '- (void)validateTextInput:')
# Stop at sourcePoint:; popup geometry is covered by the real UIKit suite.
fixture+=method('- (void)movePointer:', '- (std::optional<refrozen::ios::popup::Point>)sourcePoint:')
fixture+=method('- (void)outputs:(const std::vector<Output>&)outputs {', '- (void)chordEdges:')
fixture+=method('- (void)joystickChanged:', '- (void)longPressEdit:')
fixture+=r'''
@end
static void expect(bool ok,const char* name){if(!ok){fprintf(stderr,"FAIL %s\n",name);exit(1);}}
static void button(const SDL_Event& native,bool down,Uint8 clicks) {
 SDL_Event e{};bool tap=false;
 expect(recomp::hle::DecodeNativeTouchButton(native,&e,&tap),"explicit native envelope");
 expect(e.type==(down?SDL_EVENT_MOUSE_BUTTON_DOWN:SDL_EVENT_MOUSE_BUTTON_UP),"native button edge ordering");
 expect(e.button.which==SDL_TOUCH_MOUSEID&&e.button.windowID==7,"native touch origin and window preserved");
 expect(e.button.clicks==clicks,"native SDL tap provenance");
 expect(e.button.x==120&&e.button.y==140,"button retains logical coordinates");
}
int main(){@autoreleasepool {
 RFControls* controls=[RFControls new];controls.sdlID=7;
 [controls backspaceText];
 expect(recorded.size()==2,"backspace emits exactly paired physical key edges");
 expect(recorded[0].type==SDL_EVENT_KEY_DOWN&&recorded[0].key.scancode==SDL_SCANCODE_BACKSPACE&&recorded[0].key.key==SDLK_BACKSPACE&&recorded[0].key.windowID==7,"backspace keydown targets game");
 expect(recorded[1].type==SDL_EVENT_KEY_UP&&!recorded[1].key.down,"backspace released");
 recorded.clear();
 Gesture g;
 [controls outputs:g.begin(1,{120,140})];recorded.clear();
 [controls outputs:g.end(1,{120,140})];
 expect(recorded.size()==3,"native completed tap emits motion and paired edges");
 button(recorded[1],true,1);button(recorded[2],false,1);
 recorded.clear();[controls outputs:g.begin(1,{120,140})];
 [controls outputs:g.move(1,{150,160})];
 expect(recorded.size()==4,"native drag motion and down");
 button(recorded[2],true,0);
 recorded.clear();[controls outputs:g.cancel()];
 expect(recorded.size()==1,"native cancellation releases once");
 expect(recorded[0].type==recomp::hle::NativeTouchButtonType()&&recorded[0].button.clicks==0&&!recorded[0].button.down,"native cancellation cannot become tap");
 recorded.clear();[controls outputs:g.cancel()];expect(recorded.empty(),"native duplicate cancellation emits nothing");
 cameraFollowEnabled.store(true);
 Gesture camera;camera.singleFingerPan=true;
 [controls outputs:camera.begin(2,{20,30})];recorded.clear();
 [controls outputs:camera.move(2,{50,60})];
 expect(cameraFollowEnabled.load()&&cameraFollowManual.load()==1,"manual pan pauses camera follow");
 expect(controls.popupCloses==1,"camera pan dismisses command popup");
 expect(recorded.size()==3,"camera begins motion middle-down motion");
 SDL_Event middle{};bool cameraTap=true;
 expect(recomp::hle::DecodeNativeTouchButton(recorded[1],&middle,&cameraTap)&&
        middle.button.button==SDL_BUTTON_MIDDLE&&middle.button.down&&!cameraTap,
        "camera middle edge is not contextual tap");
 expect(recorded[2].motion.xrel==30&&recorded[2].motion.yrel==30&&
        recorded[2].motion.state==SDL_BUTTON_MMASK,"camera first displacement retains held button");
 recorded.clear();[controls outputs:camera.move(2,{50.25,59.875})];
 expect(recorded.size()==1&&recorded[0].motion.xrel==.25f&&recorded[0].motion.yrel==-.125f,
        "camera fractional displacement reaches SDL emission");
 recorded.clear();[controls outputs:camera.cancel()];
 expect(cameraFollowEnabled.load()&&cameraFollowManual.load()==0,"pan release restores automatic follow");
 expect(recorded.size()==1&&recomp::hle::DecodeNativeTouchButton(recorded[0],&middle,&cameraTap)&&
        middle.button.button==SDL_BUTTON_MIDDLE&&!middle.button.down&&!cameraTap,
        "camera cancellation releases middle without tap");
 recorded.clear();[controls outputs:camera.cancel()];
 expect(cameraFollowEnabled.load()&&cameraFollowManual.load()==0,"pan release restores automatic follow");
 expect(recorded.empty(),"camera duplicate cancellation emits nothing");
 // SDL normal wheel convention: positive is away from the user (zoom in),
 // negative is toward the user (zoom out); preserve pointer and device origin.
 recorded.clear();[controls outputs:{{Kind::Move,{120,140}}}];recorded.clear();
 cameraFollowEnabled.store(true);
 [controls outputs:{{Kind::Zoom,{},2},{Kind::Zoom,{},-3}}];
 expect(cameraFollowEnabled.load(),"pinch preserves follow lock");
 expect(controls.popupCloses==3,"each pinch output dismisses command popup");
 expect(recorded.size()==2,"pinch emits one wheel event per zoom output");
 for(const auto& wheel:recorded){
  expect(wheel.type==SDL_EVENT_MOUSE_WHEEL&&wheel.wheel.windowID==7&&
         wheel.wheel.which==SDL_TOUCH_MOUSEID,"pinch retains touch device and game window");
  expect(wheel.wheel.direction==SDL_MOUSEWHEEL_NORMAL&&wheel.wheel.x==0,
         "pinch uses normal vertical wheel convention");
  expect(wheel.wheel.mouse_x==120&&wheel.wheel.mouse_y==140,
         "pinch retains last logical pointer coordinates");
 }
 expect(recorded[0].wheel.y==2&&recorded[1].wheel.y==-3,"pinch preserves signed wheel ticks");
 [controls outputs:{{Kind::Cancel,{}}}];expect(controls.selectionCancels==1,"two-finger cancel clears selection");
 // Execute the actual stick handler and SDL key mapping, beyond the model.
 recorded.clear();RFJoystickButton* stick=[RFJoystickButton new];
 stick.displacement={.1,0};[controls joystickChanged:stick];
 expect(cameraFollowEnabled.load(),"joystick deadzone preserves follow");
 stick.displacement={1,0};[controls joystickChanged:stick];
 expect(cameraFollowEnabled.load()&&cameraFollowManual.load()==2,"joystick pauses camera follow");

 expect(recorded.empty()&&std::bit_cast<float>(uint32_t(cameraStickSample.load()))>.99,"joystick right publishes analog sample");
 [controls joystickChanged:stick];expect(recorded.empty(),"joystick never duplicates hardware arrows");
 stick.displacement={0,-1};[controls joystickChanged:stick];
 expect(std::bit_cast<float>(uint32_t(cameraStickSample.load()>>32))<-.99,"joystick up publishes negative screen Y");
 stick.displacement={0,0};[controls joystickChanged:stick];
 expect(cameraStickSample.load()==0&&cameraFollowManual.load()==0,"joystick release stops analog camera");
 stick.displacement={-1,1};[controls joystickChanged:stick];
 expect(std::bit_cast<float>(uint32_t(cameraStickSample.load()))<0&&std::bit_cast<float>(uint32_t(cameraStickSample.load()>>32))>0,"joystick lower left publishes both axes");
 controls.editingLayout=YES;[controls joystickChanged:stick];expect(cameraStickSample.load()==0,"joystick edit entry releases both axes");controls.editingLayout=NO;
 for(int guard=0;guard<3;guard++){
  stick.displacement={1,0};[controls joystickChanged:stick];
  controls.panel=guard==0?[NSObject new]:nil;controls.collapsed=guard==1;controls.hidden=guard==2;
  [controls joystickChanged:stick];
  expect(cameraStickSample.load()==0,"joystick panel collapse or hide releases held direction");
  controls.panel=nil;controls.collapsed=NO;controls.hidden=NO;
 }
 recorded.clear();controls.sdlID=0;[controls outputs:{{Kind::Zoom,{},1}}];
 expect(recorded.empty(),"destroyed window rejects pinch wheel events");
 controls.sdlID=0;[controls outputs:g.begin(1,{120,140})];[controls outputs:g.end(1,{120,140})];
 expect(recorded.empty(),"destroyed window emits no synthetic input");
 puts("PASS actual native SDL touch tap/drag/cancel emission");
}}
'''
path=out/'events.mm';path.write_text(fixture)
# Headers only; recording implementations replace SDL functions used here.
headers=ROOT/'tools/ios-media/.sources/SDL3-3.4.18/include'
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-flto','-fobjc-arc','-fblocks','-Wall','-Wextra','-Werror','-I'+str(headers),'-I'+str(ROOT/'tools/x86recomp/src'),'-I'+str(model),str(path),'-framework','Foundation','-o',str(out/'events')],check=True,timeout=45)
sys.exit(subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'events')],timeout=15).returncode)
