#pragma once
#include "command_popup_fixture.h"
inline void inventoryFixture(std::map<uint32_t,uint32_t>& m){
 popupFixture(m);
 m[0x1210]=0x9004;m[0x9004]=0x6F935DEC;
 auto f=[&](uint32_t p,float v){m[p]=std::bit_cast<uint32_t>(v);};
 m[0x13c4]=0x30000;m[0x30148]=0x31000;m[0x31000]=0x6F93EEAC;m[0x31090]=1;
 m[0x3112c]=6;m[0x31130]=0x32000;m[0x71f8]=0x40000;
 // Original CGameUI world frame differs from CLayoutFrame. +3fc is
 // CChatEditBar: retain a valid-looking trap so wrong-object reads fail.
 m[0x13bc]=0x35000;f(0x3512c,.16f);f(0x35130,0);f(0x35134,.6f);f(0x35138,.8f);
 m[0x13fc]=0x34000;m[0x34054]=0;f(0x34044,1234);
 for(unsigned i=0;i<6;++i){const auto b=0x33000+i*0x200;
  m[0x32000+i*8]=0x73746f70+i;m[0x32004+i*8]=b;m[b+0x54]=1;
  f(b+0x44,.12f-(i/2)*.035f);f(b+0x48,.42f+(i%2)*.04f);
  f(b+0x4c,.15f-(i/2)*.035f);f(b+0x50,.45f+(i%2)*.04f);
  m[0x40070+i*12]=5+i;m[0x40074+i*12]=50+i;
 }
}
