"""Skill inspection/downward-autocast UIKit faults; original owner bridge."""
SKILL_UI_MUTANTS=[
 dict(id='SKILL-UI-FRESH',file='platform/ios/game/CommandPopupPanel.inc',test='test_ios_touch_layout_ui.py',production_bridge=True,
 old='popup::queue(_snapshot,slot,self.sdlID,',new='popup::queue(frame,slot,self.sdlID,',expect='popup hold hovers original HUD without buttons'),
 dict(id='SKILL-UI-RIGHT',file='platform/ios/game/CommandPopupPanel.inc',test='test_ios_touch_layout_ui.py',production_bridge=True,
 old='intent==CommandGesture::Inspect?0:',new='intent==CommandGesture::Inspect?3:',expect='popup hold hovers original HUD without buttons'),
 dict(id='SKILL-UI-TAP',file='platform/ios/game/TouchControls.mm',test='test_ios_touch_layout_ui.py',production_bridge=True,
 old='const int button=intent==CommandGesture::Right?SDL_BUTTON_RIGHT:SDL_BUTTON_LEFT;',new='const int button=SDL_BUTTON_RIGHT;',expect='short skill tap stays left in world command mode'),
 dict(id='SKILL-UI-TIMER',file='platform/ios/game/TouchControls.mm',test='test_ios_touch_layout_ui.py',production_bridge=True,
 old='if(intent==CommandGesture::Inspect)return;',new='if(false&&intent==CommandGesture::Inspect)return;',expect='HUD delayed hold inspects without clicking'),
 dict(id='SKILL-UI-SWIPE',file='platform/ios/game/CommandGestureModel.h',test='test_ios_touch_layout_ui.py',production_bridge=True,
 old='cancel();return Right;',new='cancel();return Tap;',expect='popup downward swipe reaches original right button'),
 dict(id='SKILL-UI-HOVER',file='platform/ios/game/CommandPopup.cpp',test='test_ios_touch_layout_ui.py',production_bridge=True,
 old='if(button==0){',new='if(false&&button==0){',expect='popup hold hovers original HUD without buttons'),
]
