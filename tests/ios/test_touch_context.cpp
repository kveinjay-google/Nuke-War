#include "TouchContext.h"
#include <map>
#include <cstdio>
#include <cstdlib>
int main(){
 std::map<uint32_t,uint32_t> m;
 auto read=[&](uint32_t a,uint32_t& v){auto i=m.find(a);if(i==m.end())return false;v=i->second;return true;};
 auto check=[](bool b,const char* s){if(!b){std::printf("FAIL %s\n",s);std::exit(1);}std::printf("ok %s\n",s);};
 using refrozen::ios::contextOrder;
 check(!contextOrder(read,0x5000),"missing state fails closed");
 m={{0x6FAB65F4,0x1000},{0x1028,0},{0x1058,0x2000},{0x2034,0x3000},
 {0x3010,1},{0x300c,0x4000},{0x4008,0x6000},{0x4004,0},
 {0x6000,0x6F931934},{0x6058,0},{0x605c,0},{0x6248,0x10},
 {0x5000,0x6F931934},{0x505c,0x20000},{0x5058,15}};
 auto beforeItem=m;
 // CItem RTTI/vtable and constructor 6F2B754D from the pinned original.
 m[0x3010]=1;m[0x5000]=0x6F9320B4;m[0x6248]=0;m[0x605c]=0;
 check(contextOrder(read,0x5000),"owned hero item tap uses original right pickup");
 check(contextOrder(read,0,true),"owned hero picker matches original right filters");
 m[0x6058]=1;check(!contextOrder(read,0x5000),"foreign hero cannot order item pickup");m[0x6058]=0;
 m[0x3010]=0;check(!contextOrder(read,0x5000),"unselected item retains original selection");m[0x3010]=1;
 m[0x5000]=0x6F9320B8;check(!contextOrder(read,0x5000),"unknown object is not an item");
 m[0x5000]=0x6F9320B4;m[0x4004]=0x4000;check(!contextOrder(read,0x5000),"cyclic item selection fails closed");m[0x4004]=0;
 m=beforeItem;
 check(contextOrder(read,0x5000),"worker mine contextual order");
 m[0x5000]=0x6F92EAF4;check(contextOrder(read,0x5000),"worker destructible original order validation");
 m[0x6248]=0;check(!contextOrder(read,0x5000),"nonworker preserves destructible selection");
 // STRUCTURE bit16 from original IsUnitType(2); right handler validates rally.
 m[0x605c]=0x10000;
 check(contextOrder(read,0,true),"structure resource picker includes trees");
 check(contextOrder(read,0x5000),"structure tree rally uses original command");
 m[0x5000]=0x6F931934;m[0x505c]=0x20000;
 check(contextOrder(read,0x5000),"structure mine rally uses original command");
 m[0x6058]=1;check(!contextOrder(read,0x5000),"unowned structure never sets rally");m[0x6058]=0;
 m[0x605c]=0;
 m[0x5000]=0x6F931934;m[0x505c]=0;m[0x5058]=0;
 check(!contextOrder(read,0x5000),"friendly selects");
 m[0x6248]=0x10;m[0x505c]=0x10000;
 check(contextOrder(read,0x5000),"worker own structure uses original build repair order");
 m[0x6248]=0;check(!contextOrder(read,0x5000),"hero own structure remains selection");
 m[0x6248]=0x10;m[0x505c]=0;

 m[0x5058]=1;check(!contextOrder(read,0x5000),"unknown alliance selects");
 m[0x2038]=0x7000;m[0x7040]=0;m[0x7044]=7;m[0x6FAB7788]=0x8000;
 m[0x801c]=1;m[0x800c]=0x9000;m[0x9000]=0xfffffffe;m[0x9004]=0xa000;m[0xa018]=7;m[0xa078]=1;
 check(contextOrder(read,0x5000),"owned selection enemy order");
 m[0xa078]=3;check(!contextOrder(read,0x5000),"allied selects");
 m[0xa078]=1;m[0xa018]=8;check(!contextOrder(read,0x5000),"stale relation fails closed");
 m[0xa018]=7;m[0x6058]=2;check(!contextOrder(read,0x5000),"unowned selection never orders");
 m[0x6058]=0;m[0x3010]=257;check(!contextOrder(read,0x5000),"bounded selection");
 m[0x3010]=2;m[0x4004]=0x4000;check(!contextOrder(read,0x5000),"cyclic list fails closed");
}
