"""HUD composition and original-coordinate dispatch faults, independent vectors."""
HUD_TESTS={'ios-hud-presentation':'test_ios_hud_presentation.py'}
HUD_MUTANTS=[
 dict(id="HUD-ART-CLIP",file="platform/ios/game/HudPresentation.cpp",old="std::clamp(consoleTop.load(),.5,.95)",new="std::clamp(.94,.5,.95)",expect="only lower console replaced leaving top and left portraits intact"),
 dict(id="HUD-MAP-FRAME",file="platform/ios/game/CommandPopupModel.h",old="field(map,0xf8+i*4,bits)",new="field(map,0x12c+i*4,bits)",expect="scratch copied composed and released once"),
 dict(id='HUD-WORLD',file='platform/ios/game/HudPresentation.h',old='l.world=world;l.destination=world;',new='l.world=world;l.world.left=.1;l.destination=world;',expect='world never crops or scales'),
 dict(id='HUD-MAP',file='platform/ios/game/HudPresentation.h',old='return map(p,mapDestination,minimap);',new='return (void(map),p);',expect='detached minimap center maps original'),
 dict(id='HUD-TOP',file='platform/ios/game/HudPresentation.h',old='world.top=std::max(world.top,.04);',new='world.top=world.top;',expect='top resource and upkeep strip preserved'),
 dict(id='HUD-RELEASE',file='platform/ios/game/HudPresentation.cpp',old='dev.DestroyTexture(texture);',new='(void)texture;',expect='scratch copied composed and released once'),
 dict(id='HUD-MENU',file='platform/ios/game/HudPresentation.cpp',old='read(ui+0x3fc,chat)&&chat',new='read(ui+0x3fc,chat)',expect='loading or menu never crops game'),
 dict(id='HUD-POINT',file='tools/x86recomp/src/runtime/hle/user32_window.cpp',old='if(!original)if(auto mapper=',new='if(false&&!original)if(auto mapper=',expect='equal-size ClientPoint applies minimap mapping'),
 dict(id='HUD-ORIGINAL',file='tools/x86recomp/src/runtime/hle/user32_window.cpp',old='if(!original)if(auto mapper=',new='if((void(original),true))if(auto mapper=',expect='original target transactions bypass remapping'),
 dict(id='HUD-CONTENT-X',file='platform/ios/game/CommandPopupModel.h',old='frame->width()*x/256.',new='frame->width()*x/512.',expect='tall map crops horizontal padding'),
 dict(id='HUD-CONTENT-Y',file='platform/ios/game/CommandPopupModel.h',old='frame->height()*y/256.',new='frame->height()*y/512.',expect='wide map removes only documented texture padding'),
 dict(id='HUD-CONTENT-READY',file='platform/ios/game/CommandPopupModel.h',old='!read(map+0x624,ready)||!ready',new='!read(map+0x624,ready)',expect='uninitialized map cannot publish content'),
 dict(id='HUD-CONTENT-BOUND',file='platform/ios/game/CommandPopupModel.h',old='x>=128||y>=128',new='x>128||y>128',expect='invalid map padding rejected'),
 dict(id='HUD-ASPECT-WIDE',file='platform/ios/game/HudPresentation.cpp',old='dest.bottom=dest.top+dest.width()*w/(aspect*h)',new='dest.bottom=dest.top+dest.width()*w/h',expect='detached map preserves actual pixel aspect'),
 dict(id='HUD-ASPECT-TALL',file='platform/ios/game/HudPresentation.cpp',old='dest.left=dest.right-dest.height()*h*aspect/w',new='dest.left=dest.right-dest.height()*h/w',expect='tall compositor shrinks width and publishes aspect'),

 dict(id='HUD-IDENTITY',file='platform/ios/game/HudPresentation.cpp',old='band,{0,0},band,false',new='band,{0,0},{0,0,w,h},false',expect='world pixels restored exactly one to one'),
 dict(id='HUD-SNAPSHOT-RELEASE',file='platform/ios/game/HudPresentation.cpp',old='if(snapshot.texture)dev.DestroyTexture(snapshot.texture);',new='if(snapshot.texture)(void)snapshot.texture;',expect='scratch copied composed and released once'),
 dict(id='HUD-TEARDOWN',file='platform/ios/game/HudPresentation.cpp',old='nativeDeviceDestroyObserver.store(release)',new='nativeDeviceDestroyObserver.store(+[](recomp::gfx::Device&){})',expect='device teardown retires pending snapshot'),
]
for m in HUD_MUTANTS:m.update(test='ios-hud-presentation',milestone='IOS',area='HUD composition/input',fault=m['expect'])
