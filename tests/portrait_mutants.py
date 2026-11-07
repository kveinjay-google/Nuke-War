"""Exact-text faults for original portrait layout and touch ownership."""
PORTRAIT_TESTS={'ios-portrait-layout':'test_ios_portrait_layout.py','ios-portrait-gestures':'test_ios_portrait_gestures.py','ios-portrait-preferences':'test_ios_touch_preferences_validation.py'}
PORTRAIT_MUTANTS=[]
def add(ident,file,old,new,expect,test='ios-portrait-layout'):
 PORTRAIT_MUTANTS.append(dict(id=ident,milestone='IOS',area='native portrait movement',file='platform/ios/game/'+file,old=old,new=new,expect=expect,test=test))
add('PORTRAIT-VISIBLE','PortraitLayout.h','visible!=1','false','hidden hero never hit')
add('PORTRAIT-GRID','PortraitLayout.h','rows==7','rows>=7','hero count bounded')
add('PORTRAIT-TYPE','PortraitLayout.h','vt==0x6f93f974','true','lower selected portrait cannot impersonate hero bar')
add('PORTRAIT-RECT','PortraitLayout.h','r[1]/.8,1-r[2]/.6,r[3]/.8,1-r[0]/.6','r[1]/.8,1-r[0]/.6,r[3]/.8,1-r[2]/.6','all original hero slots and idle-worker sampled')
add('PORTRAIT-TTL','PortraitLayout.h','time-published.born<=750','time-published.born<=7500','stale or time-reversed geometry rejected')
add('PORTRAIT-TARGET','PortraitLayout.h','!std::isfinite(p->x)','false','target input finite and bounded')
add('PORTRAIT-SLOP','PortraitLayout.h','>12','>120','movement before hold cancels without order')
add('PORTRAIT-OFFSET','PortraitLayout.h','start.x+p.x-origin.x,start.y+p.y-origin.y','p.x,p.y','drag retains finger-to-portrait offset')
add('PORTRAIT-CLAMP','PortraitLayout.h','std::clamp(p.x,safe.left+x','std::clamp(p.x,safe.left','portrait remains below resource bar inside safe viewport')
add('PORTRAIT-CONTEXT','PortraitLayout.cpp','~Restore(){c=saved;}','~Restore(){}','native anchor calls restore complete guest context')
add('PORTRAIT-ANCHOR','PortraitLayout.cpp','{4,state.ui+0xb4,0,','{0,state.ui+0xb4,0,','original hero frame centered relative to root layout')
add('PORTRAIT-SIGN','PortraitLayout.cpp','float(-target.y*.6)','float(target.y*.6)','native coordinates preserve top-left origin and vertical sign')
add('PORTRAIT-RESET','PortraitLayout.cpp','value_or(original.center)','value_or(Point{.5,.5})','reset layout restores original center')
add('PORTRAIT-LEFT','TouchControls.mm','{Kind::Button,point,SDL_BUTTON_LEFT,true},{Kind::Button,point,SDL_BUTTON_LEFT,false}','{Kind::Button,point,SDL_BUTTON_RIGHT,true},{Kind::Button,point,SDL_BUTTON_RIGHT,false}','portrait short tap uses original left selection even in right command mode','ios-portrait-gestures')
add('PORTRAIT-CANCEL','TouchControls.mm','if(_portraitOwned)portraits::setTarget(_portraitSlot,_portraitPrevious);','/* cancelled drag leaves partial target */','second finger cancels and restores target without click pan or save','ios-portrait-gestures')
add('PORTRAIT-STALE','TouchControls.mm','current.frames[_portraitSlot].object==_portraitStart.frames[_portraitSlot].object','true','replaced native object rejects delayed tap','ios-portrait-gestures')
add('PORTRAIT-SAVE','TouchControls.mm','self.preferences[@"positions"][PortraitID(slot)]=@[@(center.x),@(center.y)];','/* missing persisted target */','hold drag commits one normalized position without world or selection events','ios-portrait-gestures')
add('PORTRAIT-INVERSE','TouchControls.mm','(r.left+point.x*(r.right-r.left))','(point.x*p.out_w)','portrait inverse mapping handles horizontal and vertical black bars','ios-portrait-gestures')
add('PORTRAIT-IDS','TouchControls.mm','if([ident isEqual:PortraitID(i)])return true;','if(false)return true;','native portrait positions survive reload with bounded IDs','ios-portrait-preferences')

add('PORTRAIT-REVALIDATE','PortraitLayout.cpp','{.01,.065,.99,std::clamp(hud::consoleTop.load(),.5,.95)}','{0,0,1,1}','persisted position revalidated against native frame size')

add('PORTRAIT-MAP','PortraitLayout.h','if(avoid.width()<=0||avoid.height()<=0||!overlap(p))return p;','if(true)return p;','fully covered safe region rejects placement')

add('PORTRAIT-MAP-RESTORE','PortraitLayout.cpp','layout.active?layout.mapDestination:Rect{}','layout.active&&false?layout.mapDestination:Rect{}','restored portrait avoids current detached minimap')
add('PORTRAIT-MAP-DROP','TouchControls.mm','portraits::placeCenter(*p,frame,area,layout.active?layout.mapDestination:popup::Rect{})','portraits::placeCenter(*p,frame,area)','portrait drop never disappears beneath detached minimap','ios-portrait-gestures')
