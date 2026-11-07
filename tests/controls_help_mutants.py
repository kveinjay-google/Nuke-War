"""Settings help navigation and responsive-documentation faults."""
CONTROLS_HELP_UI_MUTANTS=[
 dict(id='HELP-UI-NAV',file='platform/ios/game/TouchControls.mm',test='test_ios_touch_layout_ui.py',production_bridge=True,
 old='}else if(self.settingsPage==4){',new='}else if(self.settingsPage==40){',expect='controls help topics complete'),
 dict(id='HELP-UI-FIT',file='platform/ios/game/ControlsHelpPanel.inc',test='test_ios_touch_layout_ui.py',production_bridge=True,
 old='label.frame=CGRectMake(12,y,width,height);',new='label.frame=CGRectMake(12,y,width,12);',expect='controls help text fits actual width'),
 dict(id='HELP-UI-COPY',file='platform/ios/game/ControlsHelpPanel.inc',test='test_ios_touch_layout_ui.py',production_bridge=True,
 old='BOOL en=[[self cheatText:@"zh" english:@"en"] isEqual:@"en"];',new='BOOL en=YES;',expect='controls help distinguishes swipe and inspection'),
]
for mutation in CONTROLS_HELP_UI_MUTANTS:
 mutation.update(milestone='IOS',area='controls help',fault=mutation['expect'])
