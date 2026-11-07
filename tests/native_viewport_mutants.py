"""Native viewport/lens/graphics-owner boundaries; exact independent assertions."""
NATIVE_VIEWPORT_TESTS = {
 'ios-native-viewport':'test_ios_native_viewport.py',
 'ios-native-projection':'test_ios_native_projection.py',
 'ios-current-graphics':'test_ios_current_graphics.py',
}
NATIVE_VIEWPORT_MUTANTS = [
 ('VIEW-EXPAND','HudViewport.cpp','Wr32(rectangle,0);Wr32(frame+0xf8,0);','Wr32(rectangle,normalBottom);Wr32(frame+0xf8,0);','ios-native-viewport','original update receives native extended rectangle'),
 ('VIEW-BASELINE','HudViewport.cpp','if(expandedFrame!=frame){','if(true){','ios-native-viewport','repeated expansion retains original lens baseline'),
 ('VIEW-PARENT','HudViewport.cpp','~Restore(){Wr32(p,value);}','~Restore(){}','ios-native-viewport','shared parent rectangle restored'),
 ('VIEW-RESTORE','HudViewport.cpp','Wr32(rectangle,normalBottom);expandedFrame=0;','Wr32(rectangle,0);expandedFrame=0;','ios-native-viewport','original update receives native extended rectangle'),
 ('VIEW-PUBLISH','HudViewport.cpp','nativeExpanded.store(hidden);','nativeExpanded.store(false);','ios-native-viewport','successful native update publishes expansion'),
 ('VIEW-CAPTURE','HudViewport.cpp','recomp::hle::VisitCurrentGLDevice(refrozen::ios::hud::captureWorld);','(void)0;','ios-native-viewport','world render visits current graphics owner'),
 ('VIEW-CAPTURE-OFF','HudViewport.cpp','&&refrozen::ios::hud::compositor.load())',')','ios-native-viewport','disabled compositor never captures world'),
 ('LENS-GLOBAL','CommandPopupCamera.cpp','(rectangle==0x6face6b4&&camera==Rd32(frame+0x140))','false','ios-native-projection','horizontal focal length never zooms'),
 ('LENS-PREPARE','CommandPopupCamera.cpp','(refrozen::ios::hud::nativeExpanded.load()||refrozen::ios::hud::preparingViewport);','(refrozen::ios::hud::nativeExpanded.load());','ios-native-projection','horizontal focal length never zooms'),
 ('LENS-RESTORE','CommandPopupCamera.cpp','if(active)Wr32(camera+0x114,fov);','if(active)(void)fov;','ios-native-projection','temporary camera FOV restored'),
 ('LENS-ANGLE','HudPresentation.h','std::atan(std::tan(fov/(2*std::sqrt(1+before*before)))*before/after)','std::atan(std::tan(fov/(2*std::sqrt(1+before*before))))','ios-native-projection','horizontal focal length never zooms'),
 ('GRAPHICS-TEARDOWN','runtime/hle/opengl32.cpp','if(it->second->dev)if(auto observer=nativeDeviceDestroyObserver.load())observer(*it->second->dev);','/* omit snapshot retirement */','ios-current-graphics','destruction observer runs before graphics device destruction'),
 ('GRAPHICS-VISITOR','runtime/hle/opengl32.cpp','visit(*t_current->dev,t_current->gl->Width(),t_current->gl->Height());','(void)visit;','ios-current-graphics','complete context makes synchronous visit'),
]
NATIVE_VIEWPORT_MUTANTS = [dict(id=i,file=('tools/x86recomp/src/'+f if f.startswith('runtime/') else 'platform/ios/game/'+f),
 old=old,new=new,test=test,expect=expect,milestone='IOS',area='native HUD viewport',fault=expect)
 for i,f,old,new,test,expect in NATIVE_VIEWPORT_MUTANTS]
