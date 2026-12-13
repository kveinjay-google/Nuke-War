#!/usr/bin/env python3
"""Real compositor; independent D3D depth/colour/stencil and ordering vectors.

The software boundary models Clear flags (TARGET=1, ZBUFFER=2, STENCIL=4)
and LESS depth testing, not the implementation of captureWorld. Physical
portrait evidence is retained separately from the iPad Air experiment.
"""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
# Generate the shared declarations from the production prerequisite. Mutation
# selection applies to the depth fixture below, so an older compositor check
# cannot mask the exact new assertion that must reject each depth fault.
prerequisite_env = dict(os.environ)
prerequisite_env.pop('REFROZEN_HUD_SOURCE', None)
subprocess.run([sys.executable, '-I', str(ROOT/'tests/test_ios_hud_presentation.py')],
               env=prerequisite_env, check=True, timeout=75)
base = ROOT/'build/hud-presentation-tests'
out = ROOT/'build/ios-performance-plan/hud-depth-test'
out.mkdir(parents=True, exist_ok=True)
prefix = (base/'test.cpp').read_text().split('int main(){', 1)[0]
fixture = r'''
struct DepthDevice:Device {
 struct ClearCall {uint32_t count,flags;float z;std::vector<recomp::gfx::Rect> rects;};
 std::vector<ClearCall> clears;std::vector<char> events;
 std::vector<float> depth;std::vector<uint32_t> color;std::vector<uint8_t> stencil;
 bool fast;
 explicit DepthDevice(int w,int h,bool direct=true):fast(direct){
  width=w;height=h;depth.assign(size_t(w)*h,.1f);
  color.assign(size_t(w)*h,0xff336699);stencil.assign(size_t(w)*h,19);
 }
 template<class F>void each(const recomp::gfx::Rect& r,F f){
  check(r.left>=0&&r.top>=0&&r.right<=width&&r.bottom<=height&&
        r.left<r.right&&r.top<r.bottom,"DEPTH_RECT_BOUNDED");
  for(int y=r.top;y<r.bottom;++y)for(int x=r.left;x<r.right;++x)f(size_t(y)*width+x);
 }
 void backing(const recomp::gfx::Rect& r,uint32_t c){events.push_back('b');each(r,[&](size_t i){color[i]=c;});}
 bool TryFillBackbuffer(const recomp::gfx::Rect& r,uint32_t c)override{
  if(!fast)return false;backing(r,c);return true;
 }
 void StretchRect(recomp::gfx::ColorTarget a,const recomp::gfx::Rect& sr,
                  recomp::gfx::ColorTarget b,const recomp::gfx::Rect& dr,bool linear)override{
  Device::StretchRect(a,sr,b,dr,linear);
  if(a.tex&&b.tex==0)backing(dr,0xff000000);
  else if(a.tex==0&&b.tex)events.push_back('s');
 }
 void Clear(uint32_t count,const recomp::gfx::Rect* rects,uint32_t flags,
            uint32_t c,float z,uint32_t s)override{
  clears.push_back({count,flags,z,{}});events.push_back('d');
  auto clear=[&](const recomp::gfx::Rect& r){clears.back().rects.push_back(r);each(r,[&](size_t i){
   if(flags&1)color[i]=c;if(flags&2)depth[i]=z;if(flags&4)stencil[i]=uint8_t(s);
  });};
  if(!count)clear({0,0,width,height});else for(uint32_t i=0;i<count;++i)clear(rects[i]);
 }
 bool portraitPixel(int x,int y){const auto i=size_t(y)*width+x;
  if(.5f>=depth[i])return false;color[i]=0xffcc8844;depth[i]=.5f;return true;
 }
 void retire(){recomp::hle::nativeDeviceDestroyObserver.load()(*this);}
};
void setup(){inventoryFixture(memory);hud::install();hud::requested=false;
 hud::sidebarRequested=false;hud::nativeExpanded=true;hud::consoleTop=.71;hud::normalWorldBottom=.13;}
int main(){
 for(bool direct:{false,true}){
  setup();DepthDevice d(2868,1320,direct);
  check(!d.portraitPixel(1200,1150),"WORLD_DEPTH_REPRODUCES_PORTRAIT_OCCLUSION");
  hud::captureWorld(d,2868,1320);
  check(d.clears.size()==1,"DOCKED_CONSOLE_RESETS_DEPTH");
  const auto& call=d.clears[0];
  check(call.count==1&&call.rects.size()==1&&call.rects[0].left==554&&
        call.rects[0].top==1034&&call.rects[0].right==2314&&call.rects[0].bottom==1320,
        "DEPTH_ONLY_ORIGINAL_CONSOLE_RECT");
  check(call.flags==2,"DEPTH_CLEAR_PRESERVES_COLOR_AND_STENCIL");
  check(call.z==1.f,"DEPTH_CLEAR_FAR_PLANE");
  for(int y=0;y<1320;++y)for(int x=0;x<2868;++x){
   const bool console=x>=554&&x<2314&&y>=1034;
   const auto i=size_t(y)*2868+x;
   check(d.depth[i]==(console?1.f:.1f),"WORLD_DEPTH_UNTOUCHED_OUTSIDE_CONSOLE");
   check(d.stencil[i]==19,"HUD_CLEAR_NEVER_CHANGES_STENCIL");
  }
  check(d.color[size_t(1150)*2868+1200]==0xff000000,
        "PORTRAIT_BACKING_STAYS_OPAQUE_BLACK");
  check(d.portraitPixel(1200,1150),"PORTRAIT_PASSES_OVER_EXPANDED_TERRAIN");
  check(!d.portraitPixel(1200,500),"TERRAIN_DEPTH_STILL_OCCLUDES_OUTSIDE_HUD");
  check(d.events.size()>=2&&d.events[0]=='b'&&d.events[1]=='d',
        "BACKING_PRECEDES_DEPTH_RESET");
  d.retire();
 }
 // A sidebar takes the unmodified world snapshot before the original console
 // is prepared; its portrait then has the same depth isolation as docked HUD.
 setup();hud::requested=true;hud::sidebarRequested=true;
 DepthDevice sidebar(2868,1320);hud::captureWorld(sidebar,2868,1320);
 check(sidebar.clears.size()==1&&sidebar.events.size()>=3&&
       sidebar.events[0]=='s'&&sidebar.events[1]=='b'&&sidebar.events[2]=='d',
       "SIDEBAR_SAVES_WORLD_BEFORE_DEPTH_RESET");
 check(sidebar.portraitPixel(1200,1150),"SIDEBAR_SOURCE_PORTRAIT_VISIBLE");sidebar.retire();
 // Hidden HUD keeps the expanded world's depth. It still gets an opaque map.
 setup();hud::requested=true;DepthDevice hidden(2868,1320);
 hud::captureWorld(hidden,2868,1320);
 check(hidden.clears.empty()&&std::all_of(hidden.depth.begin(),hidden.depth.end(),
       [](float z){return z==.1f;}),"HIDDEN_HUD_PRESERVES_WORLD_DEPTH");
 check(!hidden.events.empty()&&hidden.events.back()=='b',"HIDDEN_MINIMAP_STILL_OPAQUE");hidden.retire();
 setup();DepthDevice classic(1600,1200);hud::captureWorld(classic,1600,1200);
 check(classic.clears.empty(),"CLASSIC_4_BY_3_DEPTH_UNCHANGED");classic.retire();
 setup();hud::nativeExpanded=false;DepthDevice normal(2868,1320);hud::captureWorld(normal,2868,1320);
 check(normal.clears.empty(),"UNEXPANDED_DEPTH_UNCHANGED");normal.retire();
 setup();hud::normalWorldBottom=0;DepthDevice empty(2868,1320);hud::captureWorld(empty,2868,1320);
 check(empty.clears.empty(),"EMPTY_CONSOLE_DEPTH_UNCHANGED");empty.retire();
 setup();memory[0x6faccc44]=0x40000;memory[0x40180]=12;memory[0x40184]=0x41000;memory[0x41000]=0x6f96748c;
 DepthDevice score(2868,1320);hud::captureWorld(score,2868,1320);
 check(score.clears.empty()&&score.events.empty(),"SCORE_SCREEN_DEPTH_UNCHANGED");score.retire();
 setup();hud::consoleTop=NAN;DepthDevice invalid(2868,1320);
 hud::captureWorld(invalid,2868,1320);hud::consoleTop=.71;hud::captureWorld(invalid,0,1320);
 check(invalid.clears.empty()&&invalid.events.empty(),"INVALID_FRAME_DEPTH_UNCHANGED");invalid.retire();
 puts("PASS O2 HUD depth isolation, portrait visibility, hidden HUD, sidebar, opacity and bounds");
}
'''
(out/'test.cpp').write_text(prefix+fixture)
source = Path(os.environ.get('REFROZEN_HUD_SOURCE', ROOT/'platform/ios/game'))
runtime = Path(os.environ.get('REFROZEN_HUD_RUNTIME', ROOT/'tools/x86recomp/src'))
def run(seconds, threads, args):
    subprocess.run([sys.executable, '-I', str(ROOT/'scripts/ios/run_bounded.py'),
                    '--seconds', str(seconds), '--threads', str(threads), *map(str,args)],
                   check=True, timeout=seconds+10)
run(45,16,['xcrun','clang++','-std=c++20','-O2','-Wall','-Wextra','-Werror',
    '-fsanitize=address,undefined','-fno-sanitize-recover=all','-I'+str(base/'shim'),
    '-I'+str(source),'-I'+str(runtime),'-I'+str(ROOT/'tests/ios'),
    out/'test.cpp', source/'HudPresentation.cpp','-o',out/'test'])
run(10,8,[out/'test'])
