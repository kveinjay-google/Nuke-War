#include "HeroSkillModel.h"
#include "HeroMovementModel.h"
#include <cstdio>
#include <cstdlib>
using namespace refrozen::ios::popup;
void check(bool b,const char* s){if(!b){fprintf(stderr,"FAIL %s\n",s);exit(1);}}
int main(){
 State hero;hero.valid=true;hero.selection.count=1;hero.selection.units[0]={0x7000,21,42};
 HeroMovement move;using Intent=HeroMovement::Intent;
 move.input({.1,0},hero.selection);check(!move.active()&&move.poll(hero.selection,1000)==Intent::None,"dead zone cannot issue hero move");
 move.input({1,0},hero.selection);check(move.active()&&move.poll(hero.selection,1000)==Intent::Move,"hero stick starts immediately");
 move.accept(Intent::Move,1000);check(move.poll(hero.selection,1159)==Intent::None,"held move rate bounded to 160ms");
 check(move.poll(hero.selection,1160)==Intent::Move,"stationary held finger continues movement");
 move.input({0,-2},hero.selection);auto v=move.vector();check(v.x==0&&v.y==-1,"hero vector is finite and normalized");
 move.input({0,0},hero.selection);check(move.poll(hero.selection,1161)==Intent::Stop,"neutral requests immediate original stop");
 move.accept(Intent::Stop,1161);check(move.poll(hero.selection,1300)==Intent::None,"release stop sent once");
 move.input({1,0},hero.selection);move.suspend();check(move.poll(hero.selection,1500)==Intent::None,"spell aim pauses repeated move");
 move.input({0,1},hero.selection);check(move.poll(hero.selection,1700)==Intent::None,"held movement cannot cancel spell");
 move.input({0,0},hero.selection);check(move.poll(hero.selection,1800)==Intent::None,"paused release cannot stop spell");
 move.input({1,0},hero.selection);check(move.poll(hero.selection,1801)==Intent::Move,"fresh gesture resumes after skill");
 auto changed=hero.selection;changed.units[0].generation++;
 check(move.poll(changed,2000)==Intent::None,"changed selection generation rejects move");
 move.input({1,0},changed);check(move.poll(changed,2200)==Intent::None,"selection cannot retarget held stick");
 move.input({0,0},changed);move.input({1,0},changed);check(move.poll(changed,2300)==Intent::Move,"release permits newly selected hero");
 move.input({NAN,0},changed);check(!move.active()&&move.poll(changed,2500)==Intent::None,"invalid vector cancels without commands");
 move.input({1,0},hero.selection);move.input({0,0},hero.selection);check(move.poll(hero.selection,4000)==Intent::Stop,"stop retry starts from release poll");
 check(move.poll(hero.selection,4751)==Intent::None,"stop retry expires after 750ms");
 move.input({1,0},hero.selection);move.accept(Intent::Move,5000);check(move.poll(hero.selection,4999)==Intent::None,"backward clock cannot flood commands");
 move.cancel();check(move.poll(hero.selection,6000)==Intent::None,"background reset issues no late order");
 puts("hero movement model PASS");
}
