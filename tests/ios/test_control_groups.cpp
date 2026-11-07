#include "ControlGroups.h"
#include <map>
#include <vector>
#include <cstdio>
#include <cstdlib>
using namespace refrozen::ios::groups;
static void check(bool ok,const char* s){if(!ok){std::printf("FAIL %s\n",s);std::exit(1);}}
struct Fixture {
 std::map<uint32_t,uint32_t> m;uint32_t next=0x10000;
 Fixture(){m={{0x6FAB65F4,0x1000},{0x1028,2},{0x1060,0x2000},{0x2034,0x3000}};list(0x3000,{});for(unsigned i=0;i<10;++i)list(0x3014+i*20,{});}
 void list(uint32_t p,std::vector<uint32_t> units){m[p+16]=units.size();m[p+12]=units.empty()?0:next;for(auto u:units){m[next+8]=u;m[next+4]=next+16;m[u]=0x6F931934;m[u+12]=u/16;m[u+16]=17;next+=16;}if(!units.empty())m[next-12]=0x80000000;}
 bool read(uint32_t p,uint32_t& v){auto i=m.find(p);if(i==m.end())return false;v=i->second;return true;}
 Snapshot get(){return readSnapshot([&](uint32_t p,uint32_t& v){return read(p,v);});}
};
int main(){
 Fixture f;check(f.get().valid&&f.get().mask==0,"empty selection has no group");
 f.list(0x3000,{0x7000,0x8000});check(f.get().valid&&f.get().mask==0,"key intent alone cannot assign group");
 f.list(0x3014,{0x8000,0x7000});check(f.get().mask==1,"group matches unordered full selection");
 f.list(0x3014+9*20,{0x7000,0x8000});check(f.get().mask==513,"all matching groups including ten");
 f.list(0x3000,{0x7000});check(f.get().mask==0,"partial selection is not whole group");
 f.list(0x3014,{0x7000});check(f.get().mask==1,"reassigned group follows actual members");
 f.list(0x3000,{});check(f.get().mask==0,"cancel clears group indicator");
 Fixture bad;bad.list(0x3000,{0x7000});bad.list(0x3014,{0x7000});
 bad.m[0x3010]=257;bool traversed=false;
 auto oversized=readSnapshot([&](uint32_t p,uint32_t& v){if(p==0x300c)traversed=true;return bad.read(p,v);});
 check(!oversized.valid&&!traversed,"selection count bounded");bad.m[0x3010]=1;
 bad.m[0x3024]=257;check(!bad.get().valid,"group count bounded");bad.m[0x3024]=1;
 auto node=bad.m[0x300c];bad.m[node+4]=node;check(!bad.get().valid,"cycle rejected");bad.m[node+4]=0x80000000;
 bad.m[0x7000]=0;check(!bad.get().valid,"non unit rejected");bad.m[0x7000]=0x6F931934;
 bad.m[0x1028]=16;check(!bad.get().valid,"local slot bounded");bad.m[0x1028]=2;
 bad.m[0x2034]=0xfffffff0;check(!bad.get().valid,"guest offset cannot wrap");bad.m[0x2034]=0x3000;
 bad.m.erase(0x7010);check(!bad.get().valid,"generation must be readable");bad.m[0x7010]=17;
 unsigned stateReads=0;auto changed=readSnapshot([&](uint32_t p,uint32_t& v){if(!bad.read(p,v))return false;if(p==0x6FAB65F4&&++stateReads==2)v=0x9999;return true;});check(!changed.valid,"session mutation rejected");
 unsigned headReads=0;auto changedHead=readSnapshot([&](uint32_t p,uint32_t& v){if(!bad.read(p,v))return false;if(p==0x300c&&++headReads==2)v=0;return true;});check(!changedHead.valid,"selection mutation rejected");
 Fixture duplicate;duplicate.list(0x3000,{0x7000,0x7000});check(!duplicate.get().valid,"duplicate unit rejected");
 unsigned identityReads=0;auto recycled=readSnapshot([&](uint32_t p,uint32_t& v){if(!bad.read(p,v))return false;if(p==0x7010&&++identityReads>1)++v;return true;});check(recycled.valid&&recycled.mask==0,"unit generation participates in identity");
 Fixture maximum;std::vector<uint32_t> many;for(unsigned i=0;i<256;++i)many.push_back(0x50000+i*32);maximum.list(0x3000,many);maximum.list(0x3014,many);check(maximum.get().mask==1,"maximum bounded list remains valid");
 check(digitGroup('1')==0&&digitGroup('9')==8&&digitGroup('0')==9&&digitGroup('A')==-1,"digit mapping including zero");
 publish({true,513},1000);check(current(1000)==513&&current(1749)==513,"published owner snapshot visible");
 check(current(1751)==0&&current(999)==0,"stale snapshot hidden");publish({},2000);check(current(2000)==0,"invalid observation clears badge");
 std::puts("PASS original group lists, exact membership, bounds, coherence and snapshot expiry");
}
