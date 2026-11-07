#include "RaceTheme.h"
#include <cassert>
#include <map>
using namespace refrozen::ios;
int main() {
  std::map<uint32_t,uint32_t> memory;
  auto read=[&](uint32_t a,uint32_t& v){auto p=memory.find(a);if(p==memory.end())return false;v=p->second;return true;};
  assert(localPlayerTheme(read)==-1);
  memory[0x6FAB65F4]=0x1000;
  memory[0x1028]=0xFFFF0002; // only low16 bits are the local slot
  memory[0x1060]=0x2000;
  for(unsigned race=1;race<=4;++race){memory[0x2260]=race;assert(localPlayerTheme(read)==int(race-1));}
  for(unsigned bad:{0u,5u,7u,0xffffffffu}){memory[0x2260]=bad;assert(localPlayerTheme(read)==-1);}
  memory[0x1028]=16;assert(localPlayerTheme(read)==-1);
  memory[0x1028]=2;memory[0x1060]=0;assert(localPlayerTheme(read)==-1);
  for(int race=0;race<4;++race){assert(effectiveRaceTheme(true,race,3)==race);assert(effectiveRaceTheme(false,race,3)==3);}
  assert(effectiveRaceTheme(true,-1,3)==0); // unknown must not reuse old Night Elf preference
  assert(effectiveRaceTheme(false,0,99)==0);
}
