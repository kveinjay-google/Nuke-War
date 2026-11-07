#include "CommandGestureModel.h"
#include <cstdio>
#include <cstdlib>
using namespace refrozen::ios;
void check(bool ok,const char* message){if(!ok){fprintf(stderr,"FAIL %s\n",message);exit(1);}}
int main(){
 CommandGesture g;using G=CommandGesture;
 g.begin({100,100});check(g.end({102,101})==G::Tap,"short skill tap uses left button");
 g.begin({100,100});check(g.move({102,123})==G::None,"swipe below threshold never autocasts");
 check(g.move({102,124})==G::Right,"downward skill swipe uses right button");
 check(g.move({102,150})==G::None&&g.inspect()==G::None&&g.end({102,150})==G::None,"swipe fires once and consumes release");
 g.begin({100,100});check(g.inspect()==G::Inspect,"stationary skill hold inspects");
 check(g.move({100,150})==G::None&&g.inspect()==G::None&&g.end({100,150})==G::None,"inspection never casts on release or later swipe");
 for(Point p: {Point{124,101},Point{100,76},Point{121,124},Point{NAN,124}}){
  g.begin({100,100});check(g.move(p)==G::None&&g.inspect()==G::None&&g.end(p)==G::None,"unrecognized skill drag never clicks");
 }
 g.begin({100,100});g.move({100,109});check(g.inspect()==G::None&&g.end({100,109})==G::None,"moving skill hold never inspects or taps");
 g.begin({100,100});g.cancel();check(g.inspect()==G::None&&g.move({100,140})==G::None&&g.end({100,100})==G::None,"cancelled skill touch is consumed");
 g.begin({NAN,100});check(g.end({100,100})==G::None,"invalid start rejected");
 puts("PASS skill tap swipe inspection and cancellation");
}
