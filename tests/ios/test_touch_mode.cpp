#include "TouchSelection.h"
#include <cstdio>
#include <cstdlib>
#include <map>
using namespace refrozen::ios;
static void check(bool ok,const char* name){if(!ok){std::printf("FAIL %s\n",name);std::exit(1);}}
int main(){
  std::map<uint32_t,uint32_t> m={{0x6FAB4F80,0x1000},{0x11b4,0x2000},{0x1214,0x2000}};
  auto read=[&](uint32_t a,uint32_t& v){auto i=m.find(a);if(i==m.end())return false;v=i->second;return true;};
  check(normalSelectionMode(read),"normal-mode");
  m[0x11b4]=0x3000;check(!normalSelectionMode(read),"other-mode");m[0x11b4]=0x2000;
  m[0x1214]=0;check(!normalSelectionMode(read),"missing-normal");m[0x1214]=0x2000;
  m[0x11b4]=0;check(!normalSelectionMode(read),"missing-active");m[0x11b4]=0x2000;
  for(uint32_t invalid:{0u,0xfffffff0u}){
    m[0x6FAB4F80]=invalid;check(!normalSelectionMode(read),"invalid-ui");
  }m[0x6FAB4F80]=0x1000;
  for(uint32_t invalid:{0xfffffde9u,0xfffffdebu}){
    int calls=0;auto wrap=[&](uint32_t a,uint32_t& v){++calls;v=a==0x6FAB4F80?invalid:0x2000;return true;};
    check(!normalSelectionMode(wrap)&&calls==1,"ui-read-wrap");
  }
  for(int failed=1;failed<=6;failed++){
    int calls=0;auto fail=[&](uint32_t a,uint32_t& v){return ++calls!=failed&&read(a,v);};
    check(!normalSelectionMode(fail),"read-failure");
  }
  for(uint32_t changed:{0x6FAB4F80u,0x11b4u,0x1214u}){
    std::map<uint32_t,int> calls;
    auto changing=[&](uint32_t a,uint32_t& v){if(!read(a,v))return false;if(a==changed&&++calls[a]==2)v+=4;return true;};
    check(!normalSelectionMode(changing),"changed-snapshot");
  }
  std::puts("PASS normal mode snapshot");
}
