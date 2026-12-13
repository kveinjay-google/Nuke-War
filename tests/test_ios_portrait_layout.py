#!/usr/bin/env python3
"""O2/ASan portrait sampler, gesture and actual native-anchor boundary.

Guest memory and CallGuest are recording boundaries; UIKit delivery and GPU
rendering are separately verified, not inferred from this host test.
"""
from pathlib import Path
import os, subprocess, sys
ROOT=Path(__file__).resolve().parents[1]
source=Path(os.environ.get('REFROZEN_PORTRAIT_SOURCE',ROOT/'platform/ios/game'))
out=ROOT/'build/portrait-layout-tests';(out/'shim/runtime').mkdir(parents=True,exist_ok=True)
(out/'shim/runtime/runtime.h').write_text('''#pragma once
#include <cstdint>
#include <initializer_list>
namespace recomp {struct Ctx {uint32_t ecx=0,esp=0,eax=0;};extern void* g_proc;bool EvalGuestExpr(const char*,uint32_t*);uint32_t CallGuest(Ctx&,uint32_t,std::initializer_list<uint32_t>);}
''')
(out/'test.cpp').write_text(r'''
#include "PortraitLayout.h"
#include "HudPresentation.h"
#include "runtime/runtime.h"
#include <map>
#include <vector>
#include <cstdio>
#include <cstdlib>
using namespace refrozen::ios::portraits;
std::map<uint32_t,uint32_t> m;
void check(bool b,const char* s){if(!b){fprintf(stderr,"FAIL %s\n",s);exit(1);}}
bool near(double a,double b){return std::abs(a-b)<1e-6;}
void rect(uint32_t p,float l,float t,float r,float b){m[p+0x44]=std::bit_cast<uint32_t>(b*.6f);m[p+0x48]=std::bit_cast<uint32_t>(l*.8f);m[p+0x4c]=std::bit_cast<uint32_t>((1-t)*.6f);m[p+0x50]=std::bit_cast<uint32_t>(r*.8f);}
bool read(uint32_t p,uint32_t& v){if(!m.count(p))return false;v=m.at(p);return true;}
struct Call{uint32_t entry,object;std::vector<uint32_t> args;};std::vector<Call> calls;bool fail=false;
namespace recomp {void* g_proc=(void*)1;
bool EvalGuestExpr(const char* s,uint32_t* v){unsigned p;return sscanf(s,"[0x%x]",&p)==1&&read(p,*v);}
uint32_t CallGuest(Ctx& c,uint32_t entry,std::initializer_list<uint32_t> a){
 calls.push_back({entry,c.ecx,a});if(entry==0x6f605d90&&!fail)m[c.ecx+0x58]=*a.begin();c.eax=99;c.esp+=40;if(fail)throw 7;return c.eax;
}}
void fixture(){m.clear();m[0x6fab4f80]=0x1000;m[0x13c8]=0x5000;m[0x13fc]=0x6000;
 m[0x13dc]=0x2000;m[0x2000]=0x6f93f974;m[0x2090]=1;m[0x2124]=7;m[0x2128]=1;m[0x2154]=0x3000;
 for(unsigned i=0;i<7;++i){m[0x3004+i*16]=1;m[0x3008+i*16]=0x4000+i*4;m[0x4000+i*4]=0x10000+i*0x1000;auto p=m[0x4000+i*4];m[p]=0x6f93f8dc;m[p+0x90]=1;m[p+0x54]=1;rect(p,.01,.1+i*.07,.06,1-(.15+i*.07));}
 m[0x13e0]=0x20000;m[0x20000]=0x6f93fc0c;m[0x20090]=1;m[0x20054]=1;rect(0x20000,.01,.65,.06,.3);
}
int main(){
 fixture();auto s=sample(read,1000);check(s.ui==0x1000&&s.frames[0].object==0x10000&&s.frames[6].object==0x16000&&s.frames[7].object==0x20000,"all original hero slots and idle-worker sampled");
 check(near(s.frames[0].rect.top,.1)&&near(s.frames[0].rect.bottom,.15),"simple-frame rectangle decoded not embedded CFrame clip");
 check(hit(s,{.03,.12})==0&&hit(s,{.03,.67})==7&&!hit(s,{.3,.2}),"portrait hit uses real rectangles");
 m[0x10090]=0;check(!sample(read,1000).frames[0].object,"hidden hero never hit");m[0x10090]=1;
 m[0x2000]=0x6f9401e4;check(!sample(read,1000).frames[0].object,"lower selected portrait cannot impersonate hero bar");fixture();
 m[0x2124]=8000;check(!sample(read,1000).frames[0].object,"hero count bounded");fixture();
 m[0x10044]=std::bit_cast<uint32_t>(NAN);check(!sample(read,1000).frames[0].object,"nonfinite frame rejected");fixture();
 m[0x13fc]=0;check(!sample(read,1000).ui,"menu clears sampled portraits");fixture();
 publish(s);check(current(1750).ui&&!current(1751).ui&&!current(999).ui,"stale or time-reversed geometry rejected");
 setTarget(0,Point{.4,.3});setTarget(0,Point{NAN,.2});setTarget(99,Point{.5,.5});check(savedTargets()[0]&&near(savedTargets()[0]->x,.4),"target input finite and bounded");setTarget(0,{});
 auto p=clampCenter({0,0},{0,0,.05,.05},{.01,.07,.99,.71});check(near(p.x,.035)&&near(p.y,.095),"portrait remains below resource bar inside safe viewport");
 p=clampCenter({1,1},{0,0,.05,.05},{.01,.07,.99,.71});check(near(p.x,.965)&&near(p.y,.685),"portrait cannot escape bottom or right safe margins");
 check(!placeCenter({.5,.5},{0,0,.05,.05},{.1,.1,.9,.9},{0,0,1,1}),"fully covered safe region rejects placement");
 Drag d;d.begin({100,100},{120,130});check(d.tap()&&!d.moving(),"short tap preserved");check(!d.move({113,100})&&!d.hold()&&!d.tap(),"movement before hold cancels without order");
 d.begin({100,100},{120,130});check(d.hold()&&d.moving()&&!d.tap(),"long hold owns drag without click");check(d.move({150,170})&&near(d.position().x,170)&&near(d.position().y,200),"drag retains finger-to-portrait offset");
 d.cancel();check(!d.tap()&&!d.moving()&&!d.move({50,50})&&!d.hold(),"multitouch or lifecycle cancel cannot select or drag");
 recomp::Ctx c{77,0x80000,88};setTarget(0,Point{.4,.3});apply(c);
 check(c.ecx==77&&c.esp==0x80000&&c.eax==88,"native anchor calls restore complete guest context");
 check(calls.size()==2&&calls[0].entry==0x6f606160&&calls[1].entry==0x6f606770,"original anchor clear and SetPoint used");
 auto a=calls[1];check(a.object==0x10000&&a.args.size()==6&&a.args[0]==4&&a.args[1]==0x10b4&&a.args[2]==0&&a.args[5]==1,"original hero frame centered relative to root layout");
 check(near(std::bit_cast<float>(a.args[3]),.32)&&near(std::bit_cast<float>(a.args[4]),-.18),"native coordinates preserve top-left origin and vertical sign");
 rect(0x10000,.375,.275,.425,.675);calls.clear();apply(c);check(calls.empty(),"settled portrait does not churn layout each frame");
 setTarget(0,{});apply(c);check(calls.size()==2&&near(std::bit_cast<float>(calls.back().args[3]),.028),"reset layout restores original center");
 calls.clear();fixture();setTarget(7,Point{.5,.4});apply(c);check(calls.size()==2&&calls.back().object==0x20000,"worker parent moves with original button and counter");
 fail=true;try{apply(c);check(false,"guest layout exception propagated");}catch(int x){check(x==7,"same layout exception");}check(c.ecx==77&&c.esp==0x80000&&c.eax==88,"context restored on anchor exception");fail=false;
 calls.clear();fixture();setTarget(7,{});setTarget(0,Point{1,1});apply(c);
 check(calls.size()==2&&near(std::bit_cast<float>(calls.back().args[3]),.965*.8)&&near(std::bit_cast<float>(calls.back().args[4]),-(.71-.025)*.6),"persisted position revalidated against native frame size");
 calls.clear();fixture();refrozen::ios::hud::published=refrozen::ios::hud::layout({0,.04,1,1},{.01,.76,.18,.99},{.78,.16,.96,.40},1600,1200);setTarget(0,Point{.87,.28});apply(c);
 auto placed=calls.back().args;const double px=std::bit_cast<float>(placed[3])/.8,py=-std::bit_cast<float>(placed[4])/.6;
 check(px+.025<=.780001||px-.025>=.959999||py+.025<=.160001||py-.025>=.399999,"restored portrait avoids current detached minimap");refrozen::ios::hud::published={};
 calls.clear();m[0x13fc]=0;apply(c);check(calls.empty(),"no native calls in menu");
 // A 132x81 stretched frame on a 2868x1320 phone becomes 81x81.
 fixture();setTarget(0,{});calls.clear();
 m[0x20058]=std::bit_cast<uint32_t>(.04f);
 apply(c);
 apply(c,2868,1320);
 check(c.ecx==77&&c.esp==0x80000&&c.eax==88,"native width call restores guest context");
 check(!calls.empty()&&calls.front().entry==0x6f605d90&&calls.front().object==0x20000,
   "wide drawable changes native worker width");
 check(near(std::bit_cast<float>(calls.front().args[0]),.04*1760/2868),
   "portrait preserves equal pixel scale");
 calls.clear();apply(c,1434,660);
 check(calls.empty(),"same drawable aspect does not repeat width update");
 calls.clear();apply(c,1600,1200);
 check(!calls.empty()&&calls.front().entry==0x6f605d90&&near(std::bit_cast<float>(calls.front().args[0]),.04),
   "returning to four by three restores authored width");
 // Native hero frames enter the same path and retain the saved center.
 fixture();m[0x10058]=std::bit_cast<uint32_t>(.04f);
 calls.clear();setTarget(0,Point{.4,.3});apply(c,2868,1320);
 check(calls.size()==3&&calls.front().object==0x10000&&calls.front().entry==0x6f605d90,
   "hero width and saved position share native layout");
 check(near(std::bit_cast<float>(calls.back().args[3]),.32),"hero saved center remains normalized");
 puts("PASS native portraits sampler, hold/drag, bounds, reset and original anchor calls (UIKit/GPU separate)");
}
''')
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Werror','-fsanitize=address,undefined',
 '-I'+str(out/'shim'),'-I'+str(source),str(out/'test.cpp'),str(source/'PortraitLayout.cpp'),'-o',str(out/'test')],check=True,timeout=45)
subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'test')],check=True,timeout=15)
