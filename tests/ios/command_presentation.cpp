#include "CommandPresentation.h"
#include "TouchControlsModel.h"
#include <cstdio>
#include <cstdlib>
#include <map>
using namespace refrozen::ios;
void check(bool value,const char* why){if(!value){std::fprintf(stderr,"FAIL %s\n",why);std::exit(1);}}
int main(){
 std::vector<Rect> avoid={{0,0,1180,46},{10,100,48,48},{10,560,48,48}};
 auto overlaps=[](Point p,double w,double h,Rect r){return p.x+w/2>r.x&&p.x-w/2<r.x+r.w&&p.y+h/2>r.y&&p.y-h/2<r.y+r.h;};
 for(auto size:{44.,78.,150.})for(auto desired:{Point{30,15},Point{34,120},Point{34,580},Point{85,120},Point{800,400}}){
  auto p=avoidReserved(desired,{10,10,1160,800},size,size,avoid,10);
  check(p.has_value(),"legal control position found");
  for(auto r:avoid)check(!overlaps(*p,size+19.99,size+19.99,r),"every control clears original UI with gap");
 }
 auto same=avoidReserved({800,400},{10,10,1160,800},52,52,avoid,10);
 check(same&&same->x==800&&same->y==400,"legal custom position preserved");
 check(!avoidReserved({20,20},{0,0,40,40},52,52,avoid,10),"oversized control never overlaps protected UI");
 auto corner=avoidReserved({50,50},{0,0,200,200},40,40,{{0,0,200,60},{0,0,60,200}},10);
 check(corner&&corner->x==90&&corner->y==90,"multiple obstacles resolved without oscillation");
 std::map<uint32_t,uint32_t> memory;auto read=[&](uint32_t p,uint32_t& v){auto i=memory.find(p);if(i==memory.end())return false;v=i->second;return true;};
 popup::Cell cell;cell.visible=1;cell.words[10]=0x1000;cell.command[0]=0x6F93C8A4;
 memory[0x1028]=0;const char title[]="|cffffcc00Build Farm|r";
 for(unsigned i=0;i<sizeof(title);i+=4){uint32_t word=0;for(unsigned j=0;j<4&&i+j<sizeof(title);++j)word|=uint32_t(uint8_t(title[i+j]))<<(8*j);memory[0x102c+i]=word;}
 memory[0x158c]=80;memory[0x1590]=20;memory[0x1594]=0;memory[0x1598]=0;
 auto info=popup::readCommandInfo(read,cell);
 check(info.name==title&&info.costs[0]==80&&info.costs[1]==20&&info.costs[2]==0,"original title gold lumber copied from descriptor");
 memory[0x1594]=50;memory[0x1598]=5;info=popup::readCommandInfo(read,cell);
 check(info.costs[2]==50&&info.costs[3]==5,"mana and food keep original field order");
 memory[0x1590]=0xffffffff;check(!popup::readCommandInfo(read,cell).costs[1],"negative resource cost stays unavailable");
 memory.erase(0x102c);check(popup::readCommandInfo(read,cell).name.empty(),"partial title cannot escape guest boundary");
 cell.words[10]=0xffffff00;check(popup::readCommandInfo(read,cell).name.empty(),"descriptor arithmetic overflow rejected");
 cell.words[10]=0x1000;memory[0x1028]=2;check(!popup::readCommandInfo(read,cell).costs[0],"unset tooltip type cannot invent zero cost");
 // Original constructors support both tooltip kinds, including free commands.
 memory[0x1028]=1;memory[0x102c]=0;
 for(unsigned i=0;i<4;++i)memory[0x158c+i*4]=0;
 info=popup::readCommandInfo(read,cell);
 check(info.name.empty()&&info.costs[3]==0,"known zero costs remain distinct from missing data");
 for(unsigned i=0;i<96;i+=4)memory[0x102c+i]=0x41414141;
 check(popup::readCommandInfo(read,cell).name.empty(),"unterminated original title rejected");
 memory[0x102c+92]=0x00414141;
 check(popup::readCommandInfo(read,cell).name.size()==95,"last bounded byte terminates original title");
 cell.visible=0;check(!popup::readCommandInfo(read,cell).costs[0],"hidden commands do not expose stale tooltip");cell.visible=1;
 for(auto code:{0x68686f75u,0x6f627572u,0x656d6f77u,0x757a6967u})check(popup::constructionRank(code)==0,"all races prioritize supply buildings");
 for(auto code:{0x68626172u,0x6f626172u,0x65616f6du,0x75736570u})check(popup::constructionRank(code)==1,"all races prioritize production buildings");
 popup::State state;for(unsigned slot:{0u,3u,7u})state.cells[slot]=cell;
 state.cells[0].command[2]=0xD0012;state.cells[3].command[2]=0x68746f77;state.cells[7].command[2]=0x68686f75;
 auto order=popup::displaySlots(state);check(order.size()==3&&order[0]==7&&order[1]==3&&order[2]==0,"common construction first preserving original slot IDs");
 state.cells[1]=cell;state.cells[1].command[2]=0xD0013;
 order=popup::displaySlots(state);check(order[2]==0&&order[3]==1,"unknown commands keep stable original order");
 popup::State worker;
 for(unsigned i:{0u,5u,8u})worker.cells[i]=cell;
 worker.cells[0].command[2]=0xd0012;
 worker.cells[5].command[2]=0xd0039;
 worker.cells[8].command[2]=0xd001b;worker.cells[8].command[4]=0x20;
 auto page=popup::workerPage(worker,true);
 check(page.buildSlot==8&&!page.buildings&&page.slots==std::vector<unsigned>({0,5}),"worker other page excludes build navigation");
 check(!popup::workerPage(worker,false).buildSlot,"nonworker never opens build page");
 for(uint32_t order=0xd001b;order<=0xd001e;++order){worker.cells[8].command[2]=order;
  check(popup::workerPage(worker,true).buildSlot==8,"four racial build orders recognized");}
 worker.cells[8].command[2]=0xd0020;
 check(!popup::workerPage(worker,true).buildSlot,"unrecognized submenu not opened automatically");
 worker.cells[8].command[2]=0xd001b;worker.cells[8].command[4]=0;
 check(!popup::workerPage(worker,true).buildSlot,"build order needs original submenu flag");
 worker.cells[0].command[2]=0x68746f77;worker.cells[5].command[2]=0x68686f75;
 worker.cells[8].command[2]=851976;
 page=popup::workerPage(worker,true);
 check(page.buildings&&page.returnSlot==8&&page.slots==std::vector<unsigned>({5,0}),"building page packs buildings and keeps original cancel navigation");
 worker.cells[0].visible=0;worker.cells[5].visible=0;
 check(!popup::workerPage(worker,true).buildings,"cancel alone never pretends to be construction page");
 auto grid=popup::commandLayout({590,500},{10,40,1170,800},24,12);
 check(grid.columns==4&&grid.frame.width()==412&&grid.frame.height()==340&&grid.frame.bottom==476,"labelled tablet panel reserves frame and text space");
 grid=popup::commandLayout({590,500},{10,40,1170,800},24,12,0,{{10,40,1160,100}});
 check(grid.frame.width()>0&&grid.frame.bottom<=476,"obstacle cannot erase roof clearance");
 grid=popup::commandLayout({400,300},{10,38,830,380},24,12);
 check(grid.columns==6&&grid.frame.height()==236&&grid.frame.bottom==276,"compact screen uses wider rows without covering model");
 grid=popup::commandLayout({400,300},{10,38,830,276},24,12,0,{},80);
 check(grid.columns==6&&grid.frame.width()==684&&grid.frame.height()==236&&grid.frame.bottom==276,"compact close rail included in placement bounds");
 check(popup::commandLayout({400,300},{10,38,650,276},24,12,0,{},80).frame.width()==0,"rail cannot overflow horizontal safe area");
 for(double invalid:{-1.,double(INFINITY),double(NAN)})check(popup::commandLayout({400,300},{10,38,830,380},24,12,0,{},invalid).frame.width()==0,"invalid rail rejected");
 auto hall=popup::commandLayout({590,500},{10,40,1170,800},24,6,44);
 check(hall.columns==3,"six commands form a balanced grid");
 auto shortRow=popup::commandCellFrame(4,6,4);
 check(shortRow.left==112&&shortRow.top==118,"partial row centered inside artwork border");
 check(!popup::overheadVisible(true,false,false)&&popup::overheadVisible(true,true,false)&&
       popup::overheadVisible(true,false,true)&&!popup::overheadVisible(false,true,true),
       "overhead menu defaults to hidden HUD with explicit override");
 grid=popup::commandLayout({35,400},{10,40,1170,800},24,6);
 check(grid.frame.left>=59,"left edge opens toward center");
 grid=popup::commandLayout({1145,400},{10,40,1170,800},24,6);
 check(grid.frame.right<=1121,"right edge opens toward center");
 grid=popup::commandLayout({590,45},{10,40,1170,800},24,6);
 check(grid.frame.width()>0&&grid.frame.top>=69,"top edge opens inward below anchor");
 grid=popup::commandLayout({35,45},{10,40,1170,800},24,6);
 check(grid.frame.left>=59&&grid.frame.top>=40,"corner opens inward within safe frame");
 grid=popup::commandLayout({400,160},{10,38,830,300},24,6);
 check(grid.frame.width()>0&&(grid.frame.right<=376||grid.frame.left>=424),"short viewport fits beside model");
 check(popup::commandLayout({100,45},{10,38,110,90},24,12).frame.width()==0,"undersized viewport hides without clipping");
 std::puts("PASS command presentation and protected placement");
}
