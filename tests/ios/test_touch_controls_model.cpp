#include "TouchControlsModel.h"
#include "DisplayPolicy.h"
#include <cstdio>
#include <cstdlib>
using namespace refrozen::ios;
void expect(bool ok,const char* what){if(!ok){fprintf(stderr,"FAIL %s\n",what);exit(1);}}
int main(){
  // Original TFT EnableUserControl (6F3B3880 -> 6F2FC0F0) writes
  // CGameUI+0x1ac. CinematicModeBJ disables it, then restores it.
  uint32_t control=0; int reads=0;
  auto readControl=[&](uint32_t address,uint32_t& value){++reads;if(address!=0x100001ac)return false;value=control;return true;};
  expect(!guestUserControlEnabled(0x10000000,readControl),"cinematic hides virtual controls");
  control=1;
  expect(guestUserControlEnabled(0x10000000,readControl),"gameplay restores virtual controls");
  control=0;
  expect(!guestUserControlEnabled(0x10000000,readControl),"later cinematic hides controls again");
  const int previousReads=reads;
  expect(!guestUserControlEnabled(0,readControl)&&!guestUserControlEnabled(UINT32_MAX-0x100,readControl)&&reads==previousReads,"invalid UI pointer never read");
  expect(!guestUserControlEnabled(0x20000000,readControl),"unreadable control state keeps overlay hidden");

  for(long state:{-1L,0L,1L,2L,3L,2147483647L})
    expect(thermalFrameLimit(state)==0,"system manages thermal pressure without app frame cap");
  expect(keepDisplayAwake(true,true),"active game keeps display awake");
  expect(!keepDisplayAwake(true,false),"background releases display wake request");
  expect(!keepDisplayAwake(false,true)&&!keepDisplayAwake(false,false),"uninstalled controls never hold display awake");
  expect(touchOverlayVisible(true,false),"map without keyboard shows touch controls");
  expect(touchOverlayVisible(true,true),"hardware keyboard retains settings overlay");
  expect(!touchShortcutsVisible(false,true,false)&&!touchShortcutsVisible(false,false,true),"either hardware device hides shortcuts");
  expect(touchShortcutsVisible(false,false,false)&&touchShortcutsVisible(true,true,true),"touch defaults and explicit hardware override");
  expect(!touchOverlayVisible(false,false)&&!touchOverlayVisible(false,true),"menus never show touch controls");
  expect(touchSurfaceEnabled(false),"menus retain native motion-before-click input");
  expect(touchSurfaceEnabled(true),"hardware keyboard must retain touchscreen gestures");
  expect(controlVisible(false,false,true,false),"visible individual icon");
  expect(!controlVisible(false,false,true,true),"hidden individual icon excluded in play");
  expect(controlVisible(false,true,false,true),"edit reveals hidden icons even in closed groups");
  expect(!controlVisible(true,true,true,false),"collapsed overlay remains hidden");
  auto air=landscapeDisplay(1640,2360);expect(air.width==2360&&air.height==1640,"Air native landscape pixels");
  auto phone=landscapeDisplay(2796,1290);expect(phone.width==2796&&phone.height==1290,"iPhone native landscape pixels");
  for(int bad:{-1,0,8193,2147483647})expect(landscapeDisplay(bad,1000).width==1280,"invalid display dimensions bounded");
  expect(acceptsSurfaceTouch(false,false,true,false),"collapsed controls preserve game surface touch");
  expect(acceptsSurfaceTouch(false,false,false,false),"expanded controls accept game surface touch");
  for(bool collapsed:{false,true}) {
    expect(!acceptsSurfaceTouch(true,false,collapsed,false),"settings block game surface touch");
    expect(!acceptsSurfaceTouch(false,true,collapsed,false),"layout edit blocks game surface touch");
    expect(!acceptsSurfaceTouch(false,false,collapsed,true),"native controls do not leak into game surface");
  }
  expect(!acceptsSurfaceTouch(false,false,false,false,true),"native modal blocks underlying game touch");
  expect(!commandModeAfterAction(true,"menu",0),"menu switches future taps to left click");
  expect(!commandModeAfterAction(true,"escape",0),"escape switches future taps to left click");
  for(const char* item:{"item1","item2","item4","item5","item7","item8"})
    expect(!commandModeAfterAction(true,item,4),"inventory activation enables left target tap");
  expect(!commandModeAfterAction(false,"item1",4),"immediate item activation leaves selection mode intact");
  expect(!commandModeAfterAction(true,"skillQ",3),"skill activation enables left target tap");
  expect(!commandModeAfterAction(true,"attack",1)&&!commandModeAfterAction(true,"patrol",1),"targeted commands enable left target tap");
  expect(commandModeAfterAction(true,"stop",1)&&commandModeAfterAction(true,"hold",1),"untargeted commands preserve command mode");
  expect(commandModeAfterAction(false,"command",0)&&!commandModeAfterAction(true,"select",0),"explicit mouse mode controls retain precedence");
  GroupChord chord;
  auto edges=chord.toggle(224);
  expect(edges.size()==1&&edges[0].code==224&&edges[0].down&&chord.armed(),"arming acquires Ctrl before number touch");
  edges=chord.begin(30);
  expect(edges.size()==1&&edges[0].code==30&&edges[0].down&&chord.armed(),"number touch begins without releasing chord");
  expect(chord.begin(31).empty(),"second number touch cannot replace chord owner");
  edges=chord.finish();
  expect(edges.size()==2&&edges[0].code==30&&!edges[0].down&&edges[1].code==224&&!edges[1].down&&!chord.armed(),"number release precedes Ctrl release");
  expect(chord.finish().empty()&&chord.cancel().empty(),"duplicate release and lifecycle cancellation are idempotent");
  chord.toggle(224);edges=chord.toggle(224);
  expect(edges.size()==1&&!edges[0].down&&!chord.armed(),"toggle off releases armed Ctrl");
  chord.toggle(224);chord.begin(30);edges=chord.cancel();
  expect(edges.size()==2&&edges[0].code==30&&edges[1].code==224&&!edges[0].down&&!edges[1].down,"interruptions release active number then Ctrl");
  expect(chord.begin(30).empty(),"unarmed number does not create assignment chord");
  KeyHolds sharedCtrl;
  expect(sharedCtrl.press(224),"independent Ctrl owner pressed");
  for(auto edge:chord.toggle(224))expect(!sharedCtrl.press(edge.code),"assignment shares existing Ctrl without duplicate edge");
  for(auto edge:chord.cancel())expect(!sharedCtrl.release(edge.code)&&sharedCtrl.held(224),"assignment cancellation preserves independent Ctrl owner");
  expect(sharedCtrl.release(224),"last independent Ctrl owner releases physical key");
  LayoutDrag layoutDrag;
  layoutDrag.position({400,300},{-12,7},true);
  layoutDrag.position({400,300},{-24,14},false);
  auto dragged=layoutDrag.position({400,300},{-36,20},false);
  expect(dragged.x==364&&dragged.y==320,"layout drag preserves all movement before deferred layout");
  dragged=layoutDrag.position({390,307},{-48,27},false);
  expect(dragged.x==352&&dragged.y==327,"layout passes during drag do not change anchor");
  dragged=layoutDrag.position({200,100},{8,-5},true);
  expect(dragged.x==208&&dragged.y==95,"new drag uses visible center and includes initial translation");
  auto stored=normalize(dragged,{20,30,800,400});stored.x=1-stored.x;
  auto restored=place(stored,{20,30,800,400},60,true);
  expect(std::abs(restored.x-dragged.x)<.000001&&std::abs(restored.y-dragged.y)<.000001,"drag position survives mirrored preference roundtrip");
  // Camera direct manipulation uses the original middle-button drag, never
  // time-dependent arrow pulses. Slow samples preserve every subpixel delta.
  {
    Gesture camera;camera.singleFingerPan=true;camera.begin(1,{100,100});
    auto first=camera.move(1,{108,100});
    expect(first.size()==3&&first[0].kind==Kind::Move&&first[0].point.x==100&&
      first[1].kind==Kind::Button&&first[1].code==2&&first[1].down&&
      first[2].kind==Kind::Move&&first[2].point.x==108,
      "pan begins original middle drag at anchor before first displacement");
    for(int i=1;i<=20;i++){
      auto sample=camera.move(1,{108+i*.25,100+i*.125});
      expect(sample.size()==1&&sample[0].kind==Kind::Move&&
        sample[0].point.x==108+i*.25&&sample[0].point.y==100+i*.125,
        "active pan preserves slow subpixel diagonal motion without deadband");
    }
    auto stop=camera.end(1,{113,102.5});
    expect(stop.size()==1&&stop[0].kind==Kind::Button&&stop[0].code==2&&!stop[0].down&&!stop[0].tap,
      "lifting stops middle drag immediately without a contextual tap");
    expect(camera.cancel().empty(),"completed pan has no held input or delayed release");
  }
  {
    Gesture camera;camera.singleFingerPan=true;camera.begin(1,{100,100});camera.move(1,{110,100});
    auto release=camera.begin(2,{210,100});
    expect(release.size()==1&&release[0].code==2&&!release[0].down,"second finger releases single pan before centroid rebase");
    auto pan=camera.moveMany({{1,{120,100}},{2,{220,100}}});
    expect(pan.size()==3&&pan[0].point.x==160&&pan[2].point.x==170,"two finger pan rebases without coordinate jump");
    auto zoom=camera.moveMany({{1,{90,100}},{2,{250,100}}});
    expect(zoom.size()==2&&zoom[0].kind==Kind::Button&&!zoom[0].down&&zoom[1].kind==Kind::Zoom,"pinch releases middle before wheel");
    expect(camera.end(1,{90,100}).empty()&&camera.end(2,{250,100}).empty(),"pinch lift never produces command tap");
    camera.begin(1,{100,100});camera.move(1,{110,100});
    auto cancelled=camera.cancel();
    expect(cancelled.size()==1&&cancelled[0].code==2&&!cancelled[0].down&&camera.cancel().empty(),"pan cancellation releases exactly once");
  }
  {
    Gesture camera;camera.singleFingerPan=true;camera.begin(1,{100,100});camera.move(1,{110,100});
    auto end=camera.end(1,{112.5,101.25});
    expect(end.size()==2&&end[0].kind==Kind::Move&&end[0].point.x==112.5&&end[0].point.y==101.25&&end[1].kind==Kind::Button&&!end[1].down,
      "pan consumes final lift coordinate before releasing middle");
  }
  {
    Gesture camera;camera.begin(1,{100,100});camera.begin(2,{200,100});
    camera.moveMany({{1,{300,100}},{2,{400,100}}});
    auto zoom=camera.moveMany({{1,{270,100}},{2,{430,100}}});
    expect(zoom.size()==2&&zoom[0].kind==Kind::Button&&!zoom[0].down&&zoom[1].kind==Kind::Zoom&&zoom[1].code>0,
      "pinch after long two finger pan does not require lifting");
    camera.cancel();camera.begin(1,{100,100});camera.begin(2,{200,100});
    camera.moveMany({{1,{300,100}},{2,{400,100}}});
    bool zoomed=false;
    for(int i=1;i<=80;++i){auto out=camera.moveMany({{1,{300-i*.125,100}},{2,{400+i*.125,100}}});for(auto e:out)zoomed|=e.kind==Kind::Zoom;}
    expect(zoomed,"slow pinch after pan accumulates span without resetting each callback");
    camera.cancel();
  }
  {
    Gesture camera;camera.begin(1,{100,100});camera.begin(2,{200,100});
    camera.moveMany({{1,{110,100}},{2,{210,100}}});
    auto end=camera.end(2,{220,102});
    expect(end.size()==2&&end[0].kind==Kind::Move&&end[0].point.x==165&&end[0].point.y==101&&end[1].kind==Kind::Button&&!end[1].down,
      "two finger pan consumes final centroid before first lift releases middle");
    expect(camera.end(1,{110,100}).empty(),"last finger after final centroid cannot click");
  }
  {
    Gesture camera;camera.begin(1,{100,100});camera.begin(2,{200,100});
    camera.moveMany({{1,{70,100}},{2,{230,100}}});
    auto jitter=camera.moveMany({{1,{71,101}},{2,{231,101}}});
    expect(jitter.empty(),"minor translation during pinch never begins camera drag");
    auto pan=camera.moveMany({{1,{110,120}},{2,{270,120}}});
    expect(pan.size()==3&&pan[0].kind==Kind::Move&&pan[0].point.x==150&&pan[0].point.y==100&&
      pan[1].kind==Kind::Button&&pan[1].code==2&&pan[1].down&&pan[2].point.x==190&&pan[2].point.y==120,
      "two finger translation resumes after pinch without lifting or coordinate jump");
    auto next=camera.moveMany({{1,{110.25,120.125}},{2,{270.25,120.125}}});
    expect(next.size()==1&&next[0].kind==Kind::Move&&next[0].point.x==190.25,
      "pan resumed after pinch preserves subpixel displacement");
    camera.cancel();
  }
  {
    Gesture camera;camera.begin(1,{100,100});camera.begin(2,{200,100});
    camera.moveMany({{1,{110,100}},{2,{210,100}}});
    auto end=camera.endMany({{1,{120,110}},{2,{220,110}}});
    expect(end.size()==2&&end[0].kind==Kind::Move&&end[0].point.x==170&&end[0].point.y==110&&
      end[1].kind==Kind::Button&&end[1].code==2&&!end[1].down,
      "simultaneous finger lift consumes complete final centroid");
    expect(camera.endMany({{1,{120,110}},{2,{220,110}}}).empty(),"simultaneous lift cannot replay clicks");
    camera.begin(2,{100,100});camera.begin(1,{200,100});
    camera.moveMany({{2,{110,100}},{1,{210,100}}});
    end=camera.endMany({{2,{120,110}},{1,{220,110}}});
    expect(end.size()==2&&end[0].point.x==170&&end[0].point.y==110,
      "simultaneous final centroid independent of finger order");
    camera.begin(1,{100,100});
    end=camera.endMany({{1,{101,102}},{99,{800,800}}});
    expect(end.size()==3&&end[1].tap&&end[2].tap&&end[0].point.x==101&&end[0].point.y==102,
      "batched single tap preserves provenance and ignores unknown fingers");
  }
  {
    Gesture camera;camera.begin(1,{100,100});camera.begin(2,{200,100});
    camera.moveMany({{1,{70,100}},{2,{230,100}}});
    camera.end(2,{230,100});
    camera.begin(3,{530,100});
    auto moved=camera.moveMany({{1,{71,100}},{3,{531,100}}});
    expect(moved.size()==3&&moved[0].kind==Kind::Move&&moved[0].point.x==300&&
      moved[1].kind==Kind::Button&&moved[1].code==2&&moved[1].down&&moved[2].point.x==301,
      "replacement finger starts camera from fresh pair centroid after pinch");
    auto pinch=camera.moveMany({{1,{41,100}},{3,{561,100}}});
    expect(pinch.size()==2&&pinch[0].kind==Kind::Button&&!pinch[0].down&&
      pinch[1].kind==Kind::Zoom&&pinch[1].code>0,
      "replacement pair still transitions from pan to pinch");
    auto ended=camera.endMany({{1,{41,100}},{3,{561,100}}});
    expect(ended.empty(),"replacement pinch final lift cannot click");
    camera.cancel();
  }
  Gesture g;
  auto hover=g.begin(1,{100,100});
  expect(hover.size()==1&&hover[0].kind==Kind::Move&&hover[0].point.x==100&&hover[0].point.y==100,"touch begin updates hover before later click");
  auto e=g.end(1,{100,100});
  expect(e.size()==3&&e[0].kind==Kind::Move&&e[1].kind==Kind::Button&&e[1].down&& !e[2].down,"tap click ordered");
  expect(e[1].tap&&e[2].tap,"completed tap retains provenance on both edges");
  g.button=3;g.begin(1,{100,100});e=g.end(1,{101,101});expect(e[1].code==3,"command uses right mouse");
  expect(e[1].tap&&e[2].tap,"command tap retains provenance");
  g.button=1;g.begin(1,{10,20});expect(g.move(1,{14,23}).empty(),"small movement remains tap");
  e=g.move(1,{30,40});expect(e.size()==3&&e[0].point.x==10&&e[1].down&&e[2].point.x==30,"box select anchor before move");
  expect(!e[1].tap,"box drag is not a contextual tap");
  e=g.cancel();expect(e.size()==1&&!e[0].down,"cancel releases drag");expect(g.cancel().empty(),"cancel idempotent");
  expect(!e[0].tap,"cancelled drag release is not a tap");
  g.begin(1,{0,0});g.move(1,{20,20});e=g.end(1,{20,20});
  expect(e.size()==2&&!e[1].tap,"completed drag release is not a tap");
  g.begin(1,{0,0});g.move(1,{20,20});e=g.begin(2,{40,40});expect(e.size()==1&&!e[0].down,"second finger releases existing drag");
  e=g.moveMany({{1,{60,20}},{2,{80,40}}});expect(e.size()==3&&e[1].kind==Kind::Button&&e[1].code==2&&e[1].down&&e[2].point.x==70,"two finger centroid begins original inverse middle pan");
  e=g.end(2,{80,40});expect(e.size()==1&&e[0].kind==Kind::Button&&e[0].code==2&&!e[0].down,"pan release clears middle button");
  expect(g.end(1,{20,20}).empty(),"remaining finger cannot accidentally click");
  g.begin(1,{1,1});g.begin(2,{2,2});g.begin(3,{3,3});g.cancel();expect(g.end(3,{3,3}).empty(),"extra touches bounded/cancelled");
  g.begin(1,{0,0});g.begin(2,{40,40});
  g.move(2,{42,40});g.move(2,{44,40});e=g.move(2,{46,40});
  expect(e.size()==1&&e[0].kind==Kind::Move&&e[0].point.x==23,"slow two finger motion preserves centroid");g.cancel();
  g.begin(1,{0,0});g.begin(2,{100,0});
  e=g.moveMany({{1,{-30,0}},{2,{130,0}}});
  expect(e.size()==1&&e[0].kind==Kind::Zoom&&e[0].code>0,"pinch apart zooms without starting a pan");
  e=g.moveMany({{1,{0,0}},{2,{100,0}}});
  expect(e.size()==1&&e[0].kind==Kind::Zoom&&e[0].code<0,"pinch together zooms out");
  g.end(1,{0,0});expect(g.end(2,{100,0}).empty(),"pinch cannot become click");
  g.singleFingerPan=true;g.begin(1,{100,100});e=g.move(1,{120,120});
  expect(e.size()==3&&e[1].kind==Kind::Button&&e[1].code==2&&e[1].down&&e[2].point.x==120&&e[2].point.y==120,"single finger pan starts original camera drag");
  e=g.cancel();expect(e.size()==1&&e[0].kind==Kind::Button&&e[0].code==2&&!e[0].down,"single pan cancellation releases middle");
  g.singleFingerPan=false;
  KeyHolds keys;expect(keys.press(20),"first owner key down");expect(!keys.press(20),"shared owner no duplicate down");
  expect(!keys.release(20)&&keys.held(20),"first owner release preserves second");
  expect(keys.release(20)&&!keys.held(20),"last owner key up");expect(!keys.release(20),"duplicate release ignored");
  expect(!keys.press(-1)&&!keys.press(999999),"invalid key bounded");
  auto p=place({-2,2},{20,30,800,400},60,true);expect(p.x==790&&p.y==400,"clamp mirror safe placement");
  auto n=normalize({420,230},{20,30,800,400});expect(n.x==.5&&n.y==.5,"normalized center");
  p=place({.25,.75},{20,30,800,400},60,true);expect(p.x==620&&p.y==330,"left handed mirror");
  n=normalize({0,0},{0,0,0,0});expect(n.x==.5&&n.y==.5,"zero viewport safe");
  p=place({NAN,INFINITY},{20,30,800,400},60,false);expect(p.x==420&&p.y==230,"nonfinite preferences safe");
  Gesture hold;hold.begin(1,{100,100});
  auto right=hold.longPress();
  expect(right.size()==3&&right[0].kind==Kind::Move&&right[1].code==3&&right[1].down&&!right[1].tap&&right[2].code==3&&!right[2].down,"hold emits one raw right click");
  expect(hold.longPress().empty()&&hold.move(1,{120,120}).empty()&&hold.end(1,{120,120}).empty(),"hold consumed without left click or drag");
  hold.begin(1,{100,100});hold.move(1,{109,100});expect(hold.longPress().empty(),"drag rejects hold");hold.cancel();
  hold.begin(1,{100,100});hold.begin(2,{160,100});expect(hold.longPress().empty(),"multitouch rejects hold");hold.cancel();
  hold.begin(1,{100,100});hold.cancel();expect(hold.longPress().empty(),"cancel rejects delayed hold");
  hold.begin(1,{100,100});hold.longPress();hold.begin(2,{160,100});hold.end(1,{100,100});expect(hold.end(2,{160,100}).empty(),"second finger after hold cannot deselect");
  hold.button=3;hold.begin(1,{100,100});expect(hold.longPress().empty(),"explicit command mode retains release click");hold.cancel();
  Gesture cancelTap;cancelTap.begin(1,{100,100});cancelTap.begin(2,{160,100});
  auto cancelOutput=cancelTap.endMany({{1,{100,100}},{2,{160,100}}});
  expect(cancelOutput.size()==1&&cancelOutput[0].code==27,"two-finger stationary tap emits one cancel command");
  cancelTap.begin(1,{100,100});cancelTap.begin(2,{160,100});
  cancelTap.moveMany({{1,{150,100}},{2,{210,100}}});
  cancelOutput=cancelTap.endMany({{1,{150,100}},{2,{210,100}}});
  for(auto o:cancelOutput)expect(o.kind!=Kind::Cancel,"camera pan must never cancel selection");
  cancelTap.begin(1,{100,100});cancelTap.begin(2,{160,100});cancelTap.cancel();
  expect(cancelTap.endMany({{1,{100,100}},{2,{160,100}}}).empty(),"interrupted gesture cannot cancel selection");
  puts("PASS touch gesture ordering/cancel/pan and safe layout");
}
