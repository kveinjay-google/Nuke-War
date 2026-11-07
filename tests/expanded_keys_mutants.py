"""Bounded extra groups/custom chords; production UIKit and Foundation faults."""
EXPANDED_KEY_UI_MUTANTS=[
 dict(id='KEY-UI-COMPACT',file='platform/ios/game/CustomKeyPanel.inc',test='test_ios_touch_layout_ui.py',production_bridge=True,
 old='if(mask&4)[prefix appendString:@"⌥"];',new='/* missing compact Alt indicator */',expect='custom floating label identifies saved chord'),
 dict(id='KEY-UI-GROUP',file='platform/ios/game/TouchControls.mm',test='test_ios_touch_layout_ui.py',production_bridge=True,
 old='{"group0","10","0",2,.74,.84}',new='{"group0","10","5",2,.74,.84}',expect='all ten groups retain original Ctrl assignment order'),
 dict(id='KEY-UI-MODIFIER',file='platform/ios/game/TouchControls.mm',test='test_ios_touch_layout_ui.py',production_bridge=True,
 old='for(unsigned i=0;i<3;++i)if(mask&(1u<<i)){',new='for(unsigned i=1;i<3;++i)if(mask&(1u<<i)){',expect='custom chord emits exactly six edges'),
 dict(id='KEY-UI-ORDER',file='platform/ios/game/TouchControls.mm',test='test_ios_touch_layout_ui.py',production_bridge=True,
 old='for(auto i=chord->second.rbegin();i!=chord->second.rend();++i)',new='for(auto i=chord->second.begin();i!=chord->second.end();++i)',expect='custom modifiers enclose primary in reverse release order'),
 dict(id='KEY-UI-RELEASE',file='platform/ios/game/TouchControls.mm',test='test_ios_touch_layout_ui.py',production_bridge=True,
 old='while(!_buttonKeys.empty())[self releaseActionKey:_buttonKeys.begin()->first];',new='/* skip ordered chord cleanup */',expect='lifecycle releases custom primary before modifiers'),
 dict(id='KEY-UI-EDITOR',file='platform/ios/game/CustomKeyPanel.inc',test='test_ios_touch_layout_ui.py',production_bridge=True,
 old='@(mask^unsigned(sender.tag))',new='@(mask)',expect='modifier editor saves the configured chord'),
 dict(id='KEY-UI-LABEL',file='platform/ios/game/CustomKeyPanel.inc',test='test_ios_touch_layout_ui.py',production_bridge=True,
 old='if(mask&4)[title appendString:@"Alt+"];',new='/* missing Alt label */',expect='custom floating label identifies saved chord'),
]
EXPANDED_KEY_HOST_MUTANTS=[
 dict(id='KEY-HOST-MASK',file='platform/ios/game/TouchControls.mm',test='ios-touch-preferences',
 old='[value doubleValue]>7',new='[value doubleValue]>8',expect='only bounded custom modifier masks retained'),
 dict(id='KEY-HOST-INTEGER',file='platform/ios/game/TouchControls.mm',test='ios-touch-preferences',
 old='||std::floor([value doubleValue])!=[value doubleValue])',new=')',expect='only bounded custom modifier masks retained'),
 dict(id='KEY-HOST-ID',file='platform/ios/game/TouchControls.mm',test='ios-touch-preferences',
 old='||!CustomKeyID(key)||',new='||!ActionFor(key)||',expect='only bounded custom modifier masks retained'),
 dict(id='KEY-HOST-PERSIST',file='platform/ios/game/TouchControls.mm',test='ios-touch-persistence',
 old='[NSUserDefaults.standardUserDefaults setObject:self.preferences forKey:kPreferences];',new='NSMutableDictionary* filtered=[self.preferences mutableCopy];[filtered removeObjectForKey:@"keyModifiers"];[NSUserDefaults.standardUserDefaults setObject:filtered forKey:kPreferences];',expect='custom position key and modifiers survive process restart'),
]

for mutation in [*EXPANDED_KEY_UI_MUTANTS,*EXPANDED_KEY_HOST_MUTANTS]:
 mutation.update(milestone='IOS',area='expanded touch keyboard',fault=mutation['expect'])
