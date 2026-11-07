"""Persistent camera intent, settings separation and HUD-clearance UI faults."""
SETTINGS_FOLLOW_UI_MUTANTS=[
 dict(id='FOLLOW-UI-EXPLORE-OFF',old='if(!self.panel&&cameraFollowEnabled.load()&&cameraFollowExploring.load())',new='if(cameraFollowEnabled.load()&&cameraFollowExploring.load())',expect='settings can disable follow during exploration'),
 dict(id='FOLLOW-UI-ARM',old='follow.enabled=self.gameplayVisible;',new='follow.enabled=self.selectedCount>0;',expect='follow setting can arm before selection'),
 dict(id='FOLLOW-UI-SAVE',old='SetCameraFollowEnabled([self.preferences[@"cameraFollow"] boolValue]);[self save];',new='SetCameraFollowEnabled([self.preferences[@"cameraFollow"] boolValue]);',expect='follow intent saves immediately without a selection'),
 dict(id='FOLLOW-UI-RESTORE',old='SetCameraFollowEnabled([self.preferences[@"cameraFollow"] boolValue]);\n  id mode=',new='/* saved follow intent not restored */\n  id mode=',expect='follow intent restores after process state reset'),
 dict(id='SETTINGS-UI-HUD',old='frame.origin.y=std::max(frame.origin.y,[self utilityTop]);',new='frame.origin.y=frame.origin.y;',expect='saved settings position cannot overlap top bar'),
 dict(id='SETTINGS-UI-COPY',old='end=668;',new='end=668;[self label:@"Instruction paragraph deliberately placed back in settings instead of its dedicated help page." y:650 height:100];',expect='controls settings contains controls without instruction paragraphs'),
 dict(id='POPUP-UI-TICK',old='for(RFControls* overlay in overlays.allValues)[overlay updateCommandPopup];',new='for(RFControls* overlay in overlays.allValues)(void)overlay;',expect='display link publishes popup without manual update'),
 dict(id='POPUP-UI-IDLE',old='if(frame&&!_popupIdle.visible(',new='if(false&&frame&&!_popupIdle.visible(',expect='UIKit idle hides despite fresh capture'),
 dict(id='POPUP-UI-HOLD',old='self.commandPopup.touching))frame=nullptr;',new='false))frame=nullptr;',expect='UIKit held command survives idle deadline'),
 dict(id='POPUP-UI-IDLE-SWITCH',old='[self.preferences[@"popupAutoHide"] boolValue],self.commandPopup.touching',new='true,self.commandPopup.touching',expect='disabled idle retains UIKit commands'),
 dict(id='FOLLOW-UI-MINIMAP',old='if(source&&refrozen::ios::popup::surfaceMinimap(*source))BeginCameraExploration();',new='if(false&&source&&refrozen::ios::popup::surfaceMinimap(*source))BeginCameraExploration();',expect='UIKit original minimap suspends follow without clearing intent'),
]
for mutation in SETTINGS_FOLLOW_UI_MUTANTS:
 mutation.update(file='platform/ios/game/TouchControls.mm',test='test_ios_touch_layout_ui.py',production_bridge=True,milestone='IOS',area='persistent follow/settings',fault=mutation['expect'])

for mutation in [
 dict(id='HUD-UI-SWITCH',old='sender.tag>5',new='sender.tag>4',expect='HUD toggle requests compositor and saves state'),
 dict(id='HUD-UI-DRAG',old='self.preferences[@"positions"][@"utility.minimap"]=@[@(normalized.x),@(normalized.y)]',new='self.preferences[@"positions"][@"utility.minimap"]=@[@(.9),@(.2)]',expect='detached minimap follows drag'),
 dict(id='HUD-UI-LEFT',old='if([self.preferences[@"left"] boolValue])normalized.x=1-normalized.x;',new='/* no left-hand inverse */',expect='left-handed minimap follows physical drag'),
 dict(id='HUD-UI-SOURCE',old='return hud::current().source(p);',new='return p;',expect='moved UIKit minimap tap maps original center'),
 dict(id='STICK-UI-HOLD',old='return hypot(d.x,d.y)<.22;',new='return YES;',expect='deflected joystick must not be cancelled by long-press editor'),
]:
 mutation.update(file='platform/ios/game/TouchControls.mm',test='test_ios_touch_layout_ui.py',production_bridge=True,milestone='IOS',area='HUD and stick UIKit',fault=mutation['expect'])
 SETTINGS_FOLLOW_UI_MUTANTS.append(mutation)
