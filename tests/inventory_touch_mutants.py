"""Independent finger intent, original inventory and hardware policy faults."""
INVENTORY_TESTS={'ios-inventory-touch':'test_ios_inventory_touch.py','ios-inventory-bridge':'test_ios_command_popup.py'}
def m(n,file,old,new,expect,test='ios-inventory-touch'):
 return dict(id=f'IOS-INVENTORY{n}',milestone='IOS',area='inventory touch and hardware',file='platform/ios/game/'+file,test=test,fault=expect,old=old,new=new,expect='FAIL '+expect)
INVENTORY_MUTANTS=[
 m(1,'InventoryTouchModel.h','return Arm;','return Drop;','inventory tap arms drop without item use'),
 m(2,'InventoryTouchModel.h','if(!held)cancel();','if(!held)held=true;','early inventory drag never uses or drops'),
 m(3,'InventoryTouchModel.h','void cancel(){valid=false;}','void cancel(){}','second finger and lifecycle cancel inventory'),
 m(4,'InventoryTouchModel.h','held&&moved?Drop:None','!moved?Drop:None','hold then drag releases drop target'),
 m(5,'InventoryTouchModel.h','!std::isfinite(p.x)||!std::isfinite(p.y)||now<began','now<began','nonfinite inventory point rejected'),
 m(6,'InventoryTouchModel.h','array,i*8,cell.type','array,i*8+4,cell.type','empty inventory cannot arm drop'),
 m(7,'InventoryTouchModel.h','0x74+i*12,cell.reference[1]','0x70+i*12,cell.reference[1]','item generation included in inventory lease'),
 m(8,'InventoryTouchModel.h','visible!=1','false','hidden inventory rejected'),
 m(9,'InventoryTouchModel.h','h.slot<6','h.slot<5','sixth inventory slot usable'),
 m(10,'CommandPopup.cpp','now-born<=750','now-born<=1500','owner rejects expired inventory transaction','ios-inventory-bridge'),
 m(11,'CommandPopup.cpp','current!=inventory.hit.state','false','owner rejects changed inventory reference','ios-inventory-bridge'),
 m(12,'CommandPopup.cpp','inventoryPending={};}}','/* replay stays armed */;}}','inventory dispatch consumes pending request','ios-inventory-bridge'),
 m(13,'CommandPopup.cpp','ClickNativeCommand(c,hwnd,proc,x,y,3);','ClickNativeCommand(c,hwnd,proc,x,y,1);','inventory tap reaches original right slot','ios-inventory-bridge'),
 m(14,'CommandPopup.cpp','(target&&!inventoryDestination(hit,*target))','false','inventory drag never targets unrelated HUD','ios-inventory-bridge'),
 m(15,'CommandPopup.cpp','SDL_GetWindowID(window)!=inventory.window','false','inventory wrong window rejected','ios-inventory-bridge'),
 m(16,'CommandPopup.cpp','if(enabled==value)return;','/* clear every refresh */','repeated enabled refresh preserves sampled inventory','ios-inventory-bridge'),
 m(17,'TouchControlsModel.h','overrideHardware||(!keyboard&&!mouse)','(void(mouse),overrideHardware||!keyboard)','either hardware device hides shortcuts','ios-touch-controls'),
 m(18,'TouchControlsModel.h','overrideHardware||(!keyboard&&!mouse)','(void(overrideHardware),!keyboard&&!mouse)','touch defaults and explicit hardware override','ios-touch-controls'),
 m(22,'InventoryTouchModel.h','field(s.ui,0x3bc,world)','field(s.ui,0x3fc,world)','six actual inventory frames and slot order'),
 m(23,'InventoryTouchModel.h','(world?0x12c:0x44)','0x44','six actual inventory frames and slot order'),
 m(24,'InventoryTouchModel.h','out.width()>0&&out.height()>0','(world||(out.width()>0&&out.height()>0))','empty world geometry rejected'),
 m(19,'CommandPopup.cpp','if(!ready)return;','if(ready)return;','inventory drag ends at original left target','ios-inventory-bridge'),
 m(26,'InventoryTouchModel.h','vt==0x6F935DEC','true','target controller class revalidated'),
 m(27,'CommandPopup.cpp','if(targetPhase){','if(false){','inventory drag ends at original left target','ios-inventory-bridge'),
 m(28,'CommandPopupModel.h','active!=(expectedMode?expectedMode:normal)','(void(expectedMode),active!=normal)','target phase preserves inventory identity'),
 m(29,'CommandPopup.cpp','current!=request.hit.state','(void(current),false)','deferred presentation rejects changed item before queue','ios-inventory-bridge'),
]

INVENTORY_MUTANTS += [
 m(43,'InventoryTouchModel.h','&&!held&&now-began<550','', 'inventory inspection release never arms drop'),
 m(44,'InventoryTouchModel.h','if(!valid||moved||inspected)return false;','if(false)return false;', 'inventory repeated hold never repeats inspection'),
 m(45,'CommandPopup.cpp','if(inventory.button==0){hoverOriginal(hwnd,x,y,width,height);return;}','if(false){hoverOriginal(hwnd,x,y,width,height);return;}', 'inventory inspection never clicks','ios-inventory-bridge'),
 m(46,'CommandPopup.cpp','(button==0&&target)','false', 'inventory inspection rejects targets and use button','ios-inventory-bridge'),
 m(47,'InventoryTouchModel.h','slot!=h.slot&&contains','contains','source inventory slot rejects self drop'),
 m(48,'InventoryTouchModel.h','if(slot!=h.slot&&contains(h.state.cells[slot].rect,p))return true;','if(false) return true;','other occupied inventory slot accepts rearrange'),
 m(39,'CommandPopup.cpp','readInventory(read,request.mode)!=request.hit.state','false','changed item blocks delayed target at press','ios-inventory-bridge'),
 m(40,'CommandPopup.cpp','!fresh(request.hit.born)||!occupied(request.hit)||','!occupied(request.hit)||','expired item blocks delayed target at press','ios-inventory-bridge'),
 m(41,'CommandPopup.cpp','inventoryTargetMode(read,request.hit.state.ui)!=request.mode','false','target controller class blocks delayed target','ios-inventory-bridge'),
]
INVENTORY_UI_MUTANTS=[
 dict(id='IOS-INVENTORY-HOLD',milestone='IOS',area='inventory inspection UIKit',file='platform/ios/game/TouchControls.mm',test='test_ios_touch_layout_ui.py',
 old='if(!owner->_inventoryGesture.inspect())return;',new='return;',
 expect='inventory delayed hold hovers without clicking',production_bridge=True),
 dict(id='IOS-INVENTORY-HOLD-STATE',milestone='IOS',area='inventory inspection UIKit',file='platform/ios/game/TouchControls.mm',test='test_ios_touch_layout_ui.py',
 old='fresh->state!=owner->_inventoryHit->state',new='false',
 expect='inventory hold rechecks complete identity',production_bridge=True),
 dict(id='IOS-INVENTORY25',milestone='IOS',area='inventory/hardware UIKit',file='platform/ios/game/TouchControls.mm',test='test_ios_touch_layout_ui.py',
 old='{"chat","输入框","RETURN",0,.24,.18}',new='{"chat","输入框","TAB",0,.24,.18}',
 expect='input button sends original Return press and release',production_bridge=True),
 dict(id='IOS-INVENTORY20',milestone='IOS',area='inventory/hardware UIKit',file='platform/ios/game/TouchControls.mm',test='test_ios_touch_layout_ui.py',
 old='BOOL enabled=self.gameplayVisible&&!self.hidden&&!self.editingLayout&&!self.panel&&',
 new='BOOL enabled=[self shortcutsVisible]&&self.gameplayVisible&&!self.hidden&&!self.editingLayout&&!self.panel&&',
 expect='hardware retains direct finger inventory sampling',production_bridge=True),
 dict(id='IOS-INVENTORY21',milestone='IOS',area='inventory/hardware UIKit',file='platform/ios/game/TouchControls.mm',test='test_ios_touch_layout_ui.py',
 old='auto frame=enabled&&[self shortcutsVisible]?refrozen::ios::popup::latest():nullptr;',
 new='auto frame=enabled?refrozen::ios::popup::latest():nullptr;',
 expect='hardware hides virtual command popup',production_bridge=True),
]

# Production target confirmation must traverse real motion/DirectInput/Win32.
for n,old,new,expect in [
 (30,'    HandleSdlEvent(motion);','    /* no target motion */', 'target motion precedes button by an update interval'),
 (31,'button.button.down=!tap.pressed;','button.button.down=true;', 'atomic target posts motion then one native down and ordinary release'),
 (32,'g_key_down[1].load()||g_key_down[2].load()||g_key_down[4].load()||','false||','atomic target cannot mix physical gestures'),
 (33,'payload.epoch!=hle::nativeTargetTapEpoch.load()||','false||','suspension invalidates queued target epoch'),
 (34,'tap.epoch!=hle::nativeTargetTapEpoch.load()||','false||','cancelled motion never presses'),
 (42,'if(!nativeTargetDispatch&&','if(!nativeTargetDispatch&&nativeTargetTap.window&&','keyboard invalidates unconsumed target envelope'),
 (36,'frame.left+x*(frame.right-frame.left),frame.top+y*(frame.bottom-frame.top)','x*width,y*height','source target survives fitted presentation exactly once'),
 (37,'input.type==SDL_EVENT_KEY_DOWN||input.type==SDL_EVENT_KEY_UP||','false||','keyboard invalidates unconsumed target envelope'),
 (38,'const bool cancelled=invalidLease||','const bool cancelled=','revoked lease never presses delayed target'),
 (35,'if(!tap.pressed&&elapsed<40)return;','if(!tap.pressed&&elapsed<0)return;','target motion precedes button by an update interval'),
]:
 INVENTORY_MUTANTS.append(dict(id=f'IOS-INVENTORY{n}',milestone='IOS',area='paced target original input',file='tools/x86recomp/src/runtime/hle/user32_window.cpp',test='ios-touch-chain',fault=expect,old=old,new=new,expect='FAIL '+expect))
