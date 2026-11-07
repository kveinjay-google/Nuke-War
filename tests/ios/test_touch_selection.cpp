#include "TouchSelection.h"
#include <cstdio>
#include <cstdlib>
#include <map>
using namespace refrozen::ios;
static void check(bool ok,const char* name){if(!ok){std::printf("FAIL %s\n",name);std::exit(1);}}
int main(){
  std::map<uint32_t,uint32_t> m;
  auto read=[&](uint32_t a,uint32_t& v){auto i=m.find(a);if(i==m.end())return false;v=i->second;return true;};
  check(localSelectionCount(read)==-1,"missing-selection");
  m={{0x6FAB65F4,0x1000},{0x1028,2},{0x1060,0x2000},{0x2034,0x3000},{0x3010,0}};
  check(localSelectionCount(read)==0,"empty-selection");
  m[0x3010]=5;check(localSelectionCount(read)==5,"selected-count");
  m[0x3010]=0xffffffff;check(localSelectionCount(read)==-1,"invalid-count");
  m[0x3010]=5;m[0x1028]=16;check(localSelectionCount(read)==-1,"invalid-slot");
  m[0x1028]=2;m[0x2034]=0;check(localSelectionCount(read)==-1,"null-selection");
  // A 32-bit guest word may start no later than 0xfffffffc. These
  // pointer bounds follow from that address minus the observed field offset.
  for(uint32_t pointer:{0xffffffc9u,0xffffffcau,0xffffffcbu}){
    int calls=0;auto edge=[&](uint32_t a,uint32_t& v){++calls;if(a==0x6FAB65F4)v=0x1000;else if(a==0x1028)v=2;else if(a==0x1060)v=pointer;else v=0;return true;};
    check(localSelectionCount(edge)==-1&&calls==3,"player-word-wrap");
  }
  for(uint32_t pointer:{0xffffffedu,0xffffffeeu,0xffffffefu}){
    int calls=0;auto edge=[&](uint32_t a,uint32_t& v){++calls;if(a==0x6FAB65F4)v=0x1000;else if(a==0x1028)v=2;else if(a==0x1060)v=0x2000;else if(a==0x2034)v=pointer;else v=0;return true;};
    check(localSelectionCount(edge)==-1&&calls==4,"selection-word-wrap");
  }
  // Include the last valid word, with coherent identity on re-reads.
  m={{0x6FAB65F4,0x1000},{0x1028,2},{0x1060,0xffffffc8u},{0xfffffffcu,0xffffffecu}};
  // player+34 and selection+10 alias the same final word here; test each
  // legal endpoint separately rather than invent incompatible memory contents.
  m[0xfffffffcu]=0x3000;m[0x3010]=7;
  check(localSelectionCount(read)==7,"last-valid-player-word");
  m[0x1060]=0x2000;m[0x2034]=0xffffffecu;m[0xfffffffcu]=9;
  check(localSelectionCount(read)==9,"last-valid-selection-word");
  std::puts("PASS selection count and guest word bounds");
}
