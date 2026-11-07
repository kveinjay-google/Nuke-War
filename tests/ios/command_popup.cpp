#include <map>
#include <bit>
#include <cstdio>
#include <cstdlib>
#include <limits>
#include "CommandPopupRoof.h"
#include "PopupIdle.h"
#include "command_popup_fixture.h"
using namespace refrozen::ios::popup;
void check(bool b,const char* why){if(!b){fprintf(stderr,"FAIL %s\n",why);exit(1);}}
int main(){
 PopupIdle idle;
 check(idle.visible(1,100,true,false),"fresh activation visible");
 check(idle.visible(1,3099,true,false),"idle panel remains before three seconds");
 check(!idle.visible(1,3100,true,false),"three second idle hides panel");
 check(!idle.visible(1,3200,true,false),"frame refresh cannot revive timed out panel");
 check(idle.visible(2,3300,true,false),"same unit new activation reopens panel");
 check(idle.visible(2,9000,true,true),"held command never disappears");
 check(idle.visible(2,11999,true,false),"release after hold renews idle timeout");
 idle.interact(9000);check(idle.visible(2,11999,true,false),"interaction renews timeout");
 check(!idle.visible(2,12000,true,false),"renewed deadline exact");
 check(idle.visible(2,13000,false,false),"auto hide disabled retains panel");
 check(!idle.visible(2,13001,true,false),"enabling auto hide preserves idle age");
 std::map<uint32_t,uint32_t> m;
 auto read=[&](uint32_t p,uint32_t& v){auto i=m.find(p);if(i==m.end())return false;v=i->second;return true;};
 auto f=[&](uint32_t p,float v){m[p]=std::bit_cast<uint32_t>(v);};
 popupFixture(m);
 auto minimap=readMinimap(read);
 check(minimap&&std::abs(minimap->top-(1-.14/.6))<1e-6,"minimap frame uses original bottom left top right");
 m[0x27000]=0x6F9408F4;check(!readMinimap(read),"time of day widget cannot impersonate minimap");m[0x27000]=0x6F94002C;
 f(0x27104,.005f);check(!readMinimap(read),"invalid minimap layout rejected");f(0x27104,.14f);
 f(0x27104,10);check(!readMinimap(read),"minimap out of source bounds rejected");f(0x27104,.14f);
 auto state=readState(read);check(state.valid,"actual 1.26a grid accepted");
 check(state.cells[6].button==0xbc00,"four columns three rows row-major indexing");
 check(state.selection.count==1&&state.selection.units[0].generation==42,"selection generation captured");
 check(state.cells[0].rect.top>.88&&state.cells[0].rect.bottom<.91,"bottom,left,top,right game rect converted to top-left normalized space");
 check(state.selection.contains(0x7000),"anchor must be selected object");
 auto same=readState(read);check(same==state,"stable exact state");m[0x7010]=43;check(!(readState(read)==state),"reused unit invalidates old command");m[0x7010]=42;
 m[0xb168]=99;check(!(readState(read)==state),"changed command page invalidates old command");m[0xb168]=0;
 m[0x6004]=0x6000;check(!readState(read).valid,"cycle rejected");m[0x6004]=0xffffffff;
 m[0x2124]=4;check(!readState(read).valid,"wrong grid shape rejected");m[0x2124]=3;
 f(0xb048,std::numeric_limits<float>::quiet_NaN());check(!readState(read).valid,"nan rectangle rejected");f(0xb048,.6f);
 m[0x11b4]=0x9004;check(!readState(read).valid,"targeting cannot expose command popup");m[0x11b4]=0x9000;
 m[0x5010]=0;check(!readState(read).valid,"no selection closes popup");m[0x5010]=1;
 auto panel=placePanel({590,400},{0,0,1180,600});check(panel.bottom==372&&panel.width()==200&&panel.height()==152,"28pt gap and 44pt touch targets");
 panel=placePanel({5,8},{20,20,500,600});check(panel.width()==0&&panel.height()==0,"insufficient roof clearance never flips over building");

 // A triangular roof has no top-left/top-right vertices at its AABB's high
 // corner. Expected screen points are hand-computed with x/z and y/z.
 popupFixture(m);Camera live;live.viewport={0,0,1,1};live.view={1,0,0,0,1,0,0,0,1,0,0,0};live.projection={1,0,0,0,0,1,0,0,0,0,1,1,0,0,0,0};
 auto actual=readRoof(read,{0x7000,21,42},live);
 check(actual&&std::abs(actual->y-.4)<1e-7&&std::abs(actual->x-.5)<1e-7,"visible mesh roof excludes empty box corners and hidden geometry");
 check(std::abs(halfCentimeterPoints(true,2)-25.9842519685)<1e-8,"Air physical half centimeter gap");
 panel=placePanel({590,400},{0,0,1180,600},halfCentimeterPoints(true,2));
 check(std::abs(400-panel.bottom-25.9842519685)<1e-8,"gap measured from panel bottom not center");
 check(placePanel({100,300},{0,0,180,600}).width()==0,"small safe area never shrinks touch targets over model");
 f(0x2602c,20.f);actual=readRoof(read,{0x7000,21,42},live);
 check(actual&&std::abs(actual->y-.45)<1e-7,"zoom distance updates mesh roof");
 f(0x2602c,10.f);f(0x26000,0.f);f(0x26004,1.f);f(0x2600c,-1.f);f(0x26010,0.f);
 actual=readRoof(read,{0x7000,21,42},live);
 check(actual&&std::abs(actual->y-.45)<1e-7,"animated palette rotation updates actual vertices");
 live.viewport={.1,.2,.9,.8};actual=readRoof(read,{0x7000,21,42},live);
 check(actual&&std::abs(actual->y-.47)<1e-7,"mesh uses original world viewport");
 f(0x2602c,-10.f);check(!readRoof(read,{0x7000,21,42},live),"mesh behind camera has no popup");
 popupFixture(m);f(0x24000,std::numeric_limits<float>::infinity());check(!readRoof(read,{0x7000,21,42},live),"invalid vertex fails closed");
 popupFixture(m);m[0xe00c]=UINT32_MAX;check(!readRoof(read,{0x7000,21,42},live),"geoset allocation bounded before conversion");
 popupFixture(m);m[0x2300c]=UINT32_MAX;check(!readRoof(read,{0x7000,21,42},live),"vertex allocation bounded before multiplication");
 popupFixture(m);m[0x23010]=UINT32_MAX-3;check(!readRoof(read,{0x7000,21,42},live),"vertex address overflow rejected");
 popupFixture(m);m[0x21000]=0x00ffffff;check(!readRoof(read,{0x7000,21,42},live),"no visible model has no fabricated roof");
 popupFixture(m);m[0x22010]=1;check(!readRoof(read,{0x7000,21,42},live),"disabled instance geoset excluded");
 popupFixture(m);m[0x7010]++;check(!readRoof(read,{0x7000,21,42},live),"recycled unit invalidates mesh identity");
 // Stable body anchor follows world placement/camera, never animated bones.
 popupFixture(m);live.viewport={0,0,1,1};RoofCache cache;unsigned vertexReads=0;
 auto counted=[&](uint32_t p,uint32_t& v){if(p>=0x24000&&p<0x24024)++vertexReads;return read(p,v);};
 actual=readRoof(counted,{0x7000,21,42},live,&cache);check(actual&&vertexReads==9,"first selection reads immutable vertices once");
 f(0x2602c,20.f);actual=readRoof(counted,{0x7000,21,42},live,&cache);
 check(actual&&std::abs(actual->y-.4)<1e-7&&vertexReads==9,"stable body roof ignores animated effect bones");
 m[0x21010]=0xffffffff;actual=readRoof(counted,{0x7000,21,42},live,&cache);
 check(actual&&std::abs(actual->y-.4)<1e-7,"flashing effect geoset never changes stable roof");
 m[0x21000]=0x00ffffff;actual=readRoof(counted,{0x7000,21,42},live,&cache);
 check(actual&&std::abs(actual->y-.4)<1e-7,"animated body visibility never changes stable roof");
 m[0x21000]=0xffffffff;m[0x21010]=0x00ffffff;
 f(0xe08c,1.f);actual=readRoof(counted,{0x7000,21,42},live,&cache);
 check(actual&&std::abs(actual->y-.35)<1e-7,"stable body roof follows real world translation");
 live.view[10]=-1.;actual=readRoof(counted,{0x7000,21,42},live,&cache);
 check(actual&&std::abs(actual->y-.4)<1e-7,"stable body roof reprojects current camera");live.view[10]=0.;
 m[0x21000]=0x00ffffff;check(!readRoof(counted,{0x7000,21,42},live,&cache),"cached geometry cannot retain hidden geoset");
 popupFixture(m);m[0x23104]=1;m[0x25000]=0x00020100;
 for(unsigned bone=1;bone<=2;++bone)for(unsigned i=0;i<12;++i)f(0x26000+bone*48+i*4,(i==0||i==4||i==8)?1.f:0.f);
 f(0x26000+48+44,10.f);f(0x26000+96+44,10.f);f(0x26000+96+40,1.f);
 actual=readRoof(read,{0x7000,21,42},live);
 check(actual&&std::abs(actual->y-.35)<1e-7,"per-vertex byte indices select correct world skin matrix");
 m[0x22008]=UINT32_MAX-1;check(!readRoof(read,{0x7000,21,42},live),"palette address overflow rejected");
 Lease lease;check(!lease.consume(1,0,state,0).valid,"no implicit request");
 check(lease.offer(8,6,100,state),"bounded request accepted");check(!lease.offer(9,1,100,state),"one request outstanding");
 auto hit=lease.consume(8,200,state,0);check(hit.valid&&hit.slot==6,"fresh request consumed once");check(!lease.consume(8,201,state,0).valid,"replay rejected");
 check(lease.offer(9,1,100,state),"new request");check(!lease.consume(9,851,state,0).valid,"750ms deadline enforced");
 check(lease.offer(10,1,100,state),"new request after expiry");same.cells[1].words[0]=123;check(!lease.consume(10,200,same,0).valid,"stale page rejected on owner");
 check(!lease.offer(11,12,100,state),"invalid slot rejected");
 // Same CCommandButtonData allocation can be rewritten in place. Original
 // 6F35E390 dispatches +4/+8/+c/+10/+14, not layout floats at +168.
 popupFixture(m);state=readState(read);m[0x50008]=0xD000F;
 check(!(readState(read)==state),"same allocation changed order invalidates command lease");
 popupFixture(m);m[0xBA94]=0;m[0xBB90]=0;state=readState(read);
 check(state.valid,"empty militia command slots retain a valid grid");
 Lease empty;check(!empty.offer(100,5,100,state),"empty militia slot cannot accept a command lease");
 popupFixture(m);m[0xB094]=0;state=readState(read);
 check(!empty.offer(101,0,100,state),"hidden original command cannot accept a command lease");
 popupFixture(m);m[0x50000]=0;check(!readState(read).valid,"foreign command data rejected");
 popupFixture(m);m[0xB000]=0;check(!readState(read).valid,"foreign button rejected");
 popupFixture(m);m[0xB190]=UINT32_MAX-7;check(!readState(read).valid,"command data pointer overflow rejected");
 popupFixture(m);m.erase(0x50014);check(!readState(read).valid,"partial command data rejected");
 // Recorded Booty Bay militia: move/stop/hold/attack/patrol and return to
 // work. Empty slots retain valid layout and +138=1 in the original game.
 popupFixture(m);
 for(unsigned i=0;i<12;++i)if(i>4&&i!=10){m[0xB094+i*0x200]=0;m[0xB190+i*0x200]=0;}
 state=readState(read);check(state.valid&&state.count()==6,"militia retains exactly six original commands");
 check(state.cells[10].occupied()&&!state.cells[5].occupied(),"return to work retains original slot ten");
 panel=placePanel({590,400},{0,0,1180,600},28,state.count());
 check(panel.width()==200&&panel.height()==104&&panel.bottom==372,"six commands use two compact rows");
 check(placePanel({590,400},{0,0,1180,600},28,0).width()==0,"empty command page has no panel");
 check(placePanel({590,400},{0,0,1180,600},28,13).width()==0,"command panel count bounded");
 puts("PASS popup grid, identity, geometry and command lease");
}
