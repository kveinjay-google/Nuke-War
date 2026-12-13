#!/usr/bin/env python3
"""Real compositor with independent pixel/order/ownership vectors, O2 + sanitizers."""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
# Reuse boundary declarations, not the older lifetime expectations/main.
subprocess.run([sys.executable, '-I', str(ROOT/'tests/test_ios_hud_presentation.py')],
               check=True, timeout=75)
base = ROOT/'build/hud-presentation-tests'
out = ROOT/'build/ios-performance-plan/hud-cache-test'
out.mkdir(parents=True, exist_ok=True)
prefix = (base/'test.cpp').read_text().split('int main(){', 1)[0]
fixture = r'''
struct Pixels:recomp::gfx::Device {
 struct Image {int w,h;std::vector<uint32_t> data;};
 std::map<uint32_t,Image> textures;
 struct Copy {uint32_t from,to;};std::vector<Copy> copies;
 int w=160,h=120;std::vector<uint32_t> back=std::vector<uint32_t>(160*120);
 unsigned created=0,destroyed=0,filled=0,peakCount=0;
 uint64_t bytes=0,peakBytes=0;bool failNext=false,metadataOnly=false;
 void resize(int width,int height){w=width;h=height;back.assign(size_t(w)*h,0);}
 uint32_t CreateTexture(int width,int height,int levels,recomp::gfx::Format,bool target)override{
  check(width>0&&height>0&&width<=8192&&height<=8192&&levels==1&&target,"bounded cache dimensions");
  if(failNext){failNext=false;return 0;}
  const auto id=++created+100;
  textures[id]={width,height,metadataOnly?std::vector<uint32_t>{}:std::vector<uint32_t>(size_t(width)*height)};
  bytes+=uint64_t(width)*height*4;peakBytes=std::max(peakBytes,bytes);
  peakCount=std::max(peakCount,unsigned(textures.size()));return id;
 }
 void DestroyTexture(uint32_t id)override{
  check(textures.count(id)==1,"release only owned live texture");
  auto& image=textures.at(id);bytes-=uint64_t(image.w)*image.h*4;
  textures.erase(id);++destroyed;
 }
 void FillTexture(uint32_t id,const recomp::gfx::Rect& r,uint32_t color)override{
  auto& image=textures.at(id);
  check(image.w==1&&image.h==1&&r.right==1&&r.bottom==1&&color==0xff000000,"cache opaque fallback");
  if(!metadataOnly)image.data[0]=color;++filled;
 }
 void StretchRect(recomp::gfx::ColorTarget from,const recomp::gfx::Rect& a,
                  recomp::gfx::ColorTarget to,const recomp::gfx::Rect& b,bool)override{
  check(from.tex!=to.tex,"cache no in-place blit");
  copies.push_back({from.tex,to.tex});
  if(metadataOnly)return;
  const auto& src=from.tex?textures.at(from.tex).data:back;
  auto& dst=to.tex?textures.at(to.tex).data:back;
  const int sw=from.tex?textures.at(from.tex).w:w,sh=from.tex?textures.at(from.tex).h:h;
  const int dw=to.tex?textures.at(to.tex).w:w,dh=to.tex?textures.at(to.tex).h:h;
  check(a.left>=0&&a.top>=0&&a.right<=sw&&a.bottom<=sh&&a.right>a.left&&a.bottom>a.top&&
        b.left>=0&&b.top>=0&&b.right<=dw&&b.bottom<=dh&&b.right>b.left&&b.bottom>b.top,"cache blit bounds");
  for(int y=b.top;y<b.bottom;++y)for(int x=b.left;x<b.right;++x){
   const int sx=a.left+(x-b.left)*(a.right-a.left)/(b.right-b.left);
   const int sy=a.top+(y-b.top)*(a.bottom-a.top)/(b.bottom-b.top);
   dst[size_t(y)*dw+x]=src[size_t(sy)*sw+sx];
  }
 }
 void world(uint32_t color){std::fill(back.begin(),back.end(),color);back[5*w+5]=0xff123456;}
 void guestHUD(uint32_t color){for(int y=int(std::floor(.71*h));y<h;++y)for(int x=0;x<w;++x)back[size_t(y)*w+x]=color;}
 void retire(){recomp::hle::nativeDeviceDestroyObserver.load()(*this);}
};
void setup(){inventoryFixture(memory);hud::install();hud::setMapDestination({.78,.16,.96,.40});
 hud::setSidebarSafe({.045,.09,.95,.97});hud::requested=true;hud::nativeExpanded=true;hud::sidebarRequested=false;hud::consoleTop=.71;}
void frame(Pixels& d,unsigned tick){
 // Match the guest's centered 4:3 console when changing render aspect.
 const double canvas=std::min(1.,4.*d.h/(3.*d.w)),left=(1-canvas)/2;
 memory[0x270fc]=std::bit_cast<uint32_t>(float((left+.00625*canvas)*.8));
 memory[0x27104]=std::bit_cast<uint32_t>(float((left+.175*canvas)*.8));
 const uint32_t world=0xff000000|tick,ui=0xff800000|tick;
 d.world(world);const auto start=d.copies.size();hud::captureWorld(d,d.w,d.h);d.guestHUD(ui);hud::present(d,d.w,d.h);
 const auto l=hud::current();check(l.active,"cache frame active");
 check(d.back[5*d.w+5]==0xff123456,"cache top and portrait pixels untouched");
 check(d.back[size_t(d.h-5)*d.w+d.w/2]==world,"cache restores this frame world pixels");
 const int mx=int((l.mapDestination.left+l.mapDestination.right)*d.w/2);
 const int my=int((l.mapDestination.top+l.mapDestination.bottom)*d.h/2);
 if(d.back[size_t(my)*d.w+mx]!=ui)std::fprintf(stderr,"pixel mismatch tick=%u sidebar=%d size=%dx%d destination=%d,%d actual=%08x expected=%08x\n",tick,l.sidebar,d.w,d.h,mx,my,d.back[size_t(my)*d.w+mx],ui);
 check(d.back[size_t(my)*d.w+mx]==ui,"cache copies this frame guest HUD pixels");
 // A world capture must precede copying guest HUD; restoration must precede
 // detached drawing. The solid fill can occur between the two captures.
 const auto end=d.copies.size();if(end<start+5)std::fprintf(stderr,"copy count tick=%u sidebar=%d size=%dx%d count=%zu\n",tick,l.sidebar,d.w,d.h,end-start);
 check(end>=start+5,"cache ordered copy count");
 auto first=d.copies[start],saveUI=d.copies[end-(l.sidebar?5:3)];
 auto restore=d.copies[end-(l.sidebar?4:2)],last=d.copies.back();
 check(first.from==0&&first.to!=0&&saveUI.from==0&&saveUI.to!=first.to&&
       restore.from==first.to&&restore.to==0&&last.from==saveUI.to&&last.to==0,"cache preserves world HUD restore display order");
}
int main(){
 setup();Pixels d;
 for(unsigned i=1;i<=120;++i)frame(d,i);
 check(d.created==3&&d.destroyed==0&&d.filled==1&&d.textures.size()==3,"120 stable frames reuse exactly band scratch solid");
 check(d.peakCount==3&&d.peakBytes<=uint64_t(160)*120*8+4,"cache bounded stable bytes");
 auto copies=d.copies.size();hud::present(d,d.w,d.h);
 check(!hud::current().active&&d.copies.size()==copies,"present cannot reuse prior frame validity");
 check(d.textures.size()==1,"missing capture retires large cache");
 memory[0x27624]=1;memory[0x27214]=64;memory[0x27218]=0;
 frame(d,121);
 // Minimap raster padding can become ready without changing the viewport.
 // Shrink then grow the source, so reusing an undersized target is observable.
 memory[0x27214]=0;frame(d,122);
 // Same world-band size but changed mode: no additional retained old target.
 hud::sidebarRequested=true;
 for(unsigned i=122;i<=241;++i)frame(d,i);
 const auto sidebarCreates=d.created;
 for(unsigned i=242;i<=361;++i)frame(d,i);
 check(d.created==sidebarCreates&&d.textures.size()==3,"120 sidebar frames reuse full scratch");
 check(d.peakCount==3,"mode replacement never grows target count");
 // One hundred changes exercise release-before-replace across mode/size keys.
 for(unsigned i=0;i<100;++i){d.resize(i%2?240:160,i%2?132:120);hud::sidebarRequested=(i%3)==0;frame(d,400+i);
  check(d.textures.size()==3&&d.peakCount==3,"100 transitions bounded to three targets");}
 Pixels unrelated;const auto before=d.destroyed;unrelated.retire();check(d.destroyed==before,"unrelated teardown preserves cache");
 // A failed world capture cannot retain an older frame or alter original HUD.
 d.resize(200,140);d.world(0xff223344);d.failNext=true;hud::captureWorld(d,d.w,d.h);d.guestHUD(0xff445566);
 const auto original=d.back;hud::present(d,d.w,d.h);
 check(!hud::current().active&&d.back==original&&d.textures.size()==1,"failed band preserves original image and input");
 frame(d,501);
 // A scratch allocation failure after capturing world must not restore it.
 hud::requested=false;hud::captureWorld(d,d.w,d.h);hud::present(d,d.w,d.h);
 check(d.textures.size()==1,"docked mode releases large targets");hud::requested=true;
 d.world(0xff556677);hud::captureWorld(d,d.w,d.h);d.guestHUD(0xff778899);const auto withHUD=d.back;d.failNext=true;
 hud::present(d,d.w,d.h);check(!hud::current().active&&d.back==withHUD&&d.textures.size()==1,"failed scratch preserves original image and input");
 frame(d,502);
 memory[0x13fc]=0;hud::present(d,d.w,d.h);check(d.textures.size()==1&&!hud::current().active,"menu releases large targets");
 setup();frame(d,503);memory[0x6faccc44]=0x40000;memory[0x40180]=12;memory[0x40184]=0x41000;memory[0x41000]=0x6f96748c;
 hud::captureWorld(d,d.w,d.h);hud::present(d,d.w,d.h);check(d.textures.size()==1,"score screen releases large targets");
 setup();memory.erase(0x6faccc44);frame(d,504);
 // Device switching retires the previous owner before creating a new cache.
 Pixels other;frame(other,505);check(d.textures.empty()&&other.textures.size()==3,"device switch retires all old cache");
 d.retire();check(other.textures.size()==3,"old owner teardown preserves new owner");
 other.retire();other.retire();check(other.textures.empty()&&other.created==other.destroyed,"cache device teardown idempotent");
 // Huge metadata-only dimensions never allocate host-sized buffers. The total
 // retained render-target budget is 128 MiB, independent of successful driver allocation.
 Pixels limits;limits.metadataOnly=true;limits.w=8192;limits.h=8192;hud::consoleTop=.5;
 hud::captureWorld(limits,8192,8192);hud::present(limits,8192,8192);
 check(limits.peakBytes<=128ull*1024*1024+4&&!hud::current().active,"cache byte budget rejects oversized scratch");
 limits.retire();check(limits.textures.empty(),"budget failure no retained target");
 hud::captureWorld(limits,-1,120);hud::present(limits,-1,120);
 hud::captureWorld(limits,8193,120);hud::present(limits,8193,120);
 check(limits.textures.empty()&&!hud::current().active,"invalid dimensions create no cache");
 hud::consoleTop=NAN;hud::captureWorld(limits,120,120);hud::present(limits,120,120);
 check(limits.textures.empty()&&!hud::current().active,"nonfinite console top creates no cache");
 puts("PASS O2 HUD retained targets, independent pixels/order, bounds, retries and ownership");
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
