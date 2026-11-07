#include "HeroSkillModel.h"
#include "command_popup_fixture.h"
#include <cstdio>
#include <cstdlib>
using namespace refrozen::ios::popup;
void check(bool b,const char* s){if(!b){fprintf(stderr,"FAIL %s\n",s);exit(1);}}
int main(){
 std::map<uint32_t,uint32_t> m;popupFixture(m);auto read=[&](uint32_t p,uint32_t& v){auto i=m.find(p);if(i==m.end())return false;v=i->second;return true;};
 auto state=readState(read);m[0x7030]=0x48616d67;m[0x705c]=0;m[0x7058]=0;
 check(ownedHero(read,state),"original HERO uppercase and exclusion flag predicate");
 m[0x7030]=0x68666f6f;check(!ownedHero(read,state),"ordinary unit not a hero");
 m[0x7030]=0x48616d67;m[0x705c]=0x40000000;check(!ownedHero(read,state),"original hero exclusion flag");
 m[0x705c]=0;m[0x7058]=1;check(!ownedHero(read,state),"enemy hero has no controllable skill dock");
 m[0x7058]=0;state.selection.count=2;check(!ownedHero(read,state),"ambiguous mixed selection not a guessed hero");state.selection.count=1;
 for(auto& c:state.cells)c.visible=0;
 for(unsigned i:{0u,4u,8u,11u})state.cells[i].visible=1;
 state.cells[0].command[2]=851986;state.cells[4].command[2]=851983;
 state.cells[8].command[2]=852122;state.cells[11].command[2]=852095;
 auto slots=heroSlots(state);check(slots.size()==2&&slots[0]==8&&slots[1]==11,"real ability order slots retained, move and attack omitted");
 state.cells[11].command[2]=852000;check(heroSlots(state).size()==1,"learn submenu not presented as cast skill");
 SkillAim aim;aim.begin({100,100});check(aim.end({103,102})==SkillAim::Tap,"short skill tap retains original selection targeting");
 aim.begin({100,100});aim.move({156,100});check(aim.end({156,100})==SkillAim::Cast,"drag release casts");
 auto target=aimTarget({.5,.4},{1,0},{0,0,1,.72},2.);check(target&&fabs(target->x-.9)<1e-9&&fabs(target->y-.4)<1e-9,"horizontal full deflection original source target");
 target=aimTarget({.5,.4},{0,-.25},{0,0,1,.72},2.);check(target&&fabs(target->x-.5)<1e-9&&fabs(target->y-.2)<1e-9,"vertical aiming respects screen aspect and world bounds");
 target=aimTarget({.5,.4},{0,-1},{0,0,1,.72},2.);check(target&&fabs(target->y)<1e-9,"aim target clips at original world edge");
 check(!aimTarget({.5,.9},{1,0},{0,0,1,.72},2.),"offscreen hero cannot aim from fabricated center");
 aim.begin({100,100});aim.move({300,100});check(aim.end({300,100})==SkillAim::None,"outside stick cancel radius sends no cast");
 aim.begin({100,100});aim.move({NAN,100});check(aim.end({156,100})==SkillAim::None,"invalid motion cancels gesture");
 aim.begin({100,100});check(aim.inspect(),"stationary long press inspects");check(aim.end({100,100})==SkillAim::None,"inspection does not cast on release");
 aim.begin({100,100});aim.move({130,100});check(!aim.inspect(),"aiming cannot invoke long press inspection");aim.cancel();check(aim.end({130,100})==SkillAim::None,"cancelled drag sends no game input");
 puts("hero skill model PASS");
}
