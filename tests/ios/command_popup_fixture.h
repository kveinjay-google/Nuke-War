#pragma once
#include <map>
#include <bit>
inline void popupFixture(std::map<uint32_t,uint32_t>& m){
 auto f=[&](uint32_t p,float v){m[p]=std::bit_cast<uint32_t>(v);};
 m={{0x6FAB4F80,0x1000},{0x11b4,0x9000},{0x1214,0x9000},{0x13c8,0x2000},
 {0x6FAB65F4,0x3000},{0x3028,0},{0x3058,0x4000},{0x4034,0x5000},
 {0x5010,1},{0x500c,0x6000},{0x6008,0x7000},{0x6004,0xffffffff},
 {0x7000,0x6F931934},{0x700c,21},{0x7010,42},
 {0x2124,3},{0x2128,4},{0x2154,0x8000}};
 // Original RTTI: CMinimap at +3c0, CPortraitButton at +3f4.
 // The portrait is a valid-looking rectangle trap, never a map source.
 m[0x13f4]=0x28000;m[0x28000]=0x6F9401E4;
 f(0x2812c,.030625f);f(0x28130,.2075f);f(0x28134,.116225f);f(0x28138,.2975f);
 m[0x13c0]=0x27000;m[0x27000]=0x6F94002C;m[0x27054]=0;
 // CMinimap embeds CLayoutFrame at +b4. Its cached +12c is the parent
 // clipping rectangle (full screen on Air), NOT the minimap rectangle.
 f(0x27044,1234.f);
 f(0x2712c,0.f);f(0x27130,0.f);f(0x27134,.6f);f(0x27138,.8f);
 m[0x27108]=1;f(0x270f8,.005f);f(0x270fc,.005f);f(0x27100,.14f);f(0x27104,.14f);
 // Read-only render graph and original world-camera output.
 m[0xf034]=0;m[0xe098]=0;m[0x7028]=0xd000;m[0xd020]=0xe000;m[0xe09c]=0xf000;
 for(unsigned i=0;i<12;++i)f(0xe064+i*4,(i==0||i==4||i==8)?1.f:0.f);
 f(0xe090,10.f);
 for(unsigned i=0;i<3;++i){f(0xf008+i*4,-1.f);f(0xf014+i*4,i==1?3.f:1.f);}
 // Two actual triangles, not a rectangular solid. Only the first is visible.
 m[0xe00c]=2;m[0xe010]=0x20000;m[0xe020]=0x21000;
 m[0x20000]=0x22000;m[0x20004]=0x22100;
 m[0x22008]=0;m[0x2200c]=0x23000;m[0x22010]=0;
 m[0x22108]=0;m[0x2210c]=0x23200;m[0x22110]=0;
 m[0x2300c]=3;m[0x23010]=0x24000;m[0x2304c]=0x25000;m[0x23104]=0;m[0x2311c]=0;
 m[0x2320c]=3;m[0x23210]=0x24200;m[0x2324c]=0;m[0x23304]=0;m[0x2331c]=1;
 m[0x21000]=0xffffffff;m[0x21010]=0x00ffffff;m[0x25000]=0;
 m[0x6facbc68]=0x26000;
 for(unsigned i=0;i<12;++i)f(0x26000+i*4,(i==0||i==4||i==8)?1.f:0.f);
 f(0x2602c,10.f);
 const float triangle[9]={-1,-1,0,1,-1,0,0,2,0};
 for(unsigned i=0;i<9;++i){f(0x24000+i*4,triangle[i]);f(0x24200+i*4,i==7?50.f:triangle[i]);}
 m[0x6facbd40]=0x10000;
 for(unsigned i=0;i<16;++i)f(0x100fc+i*4,(i==0||i==5||i==10||i==11)?1.f:0.f);
 for(unsigned i=0;i<12;++i)f(0x1013c+i*4,(i==0||i==4||i==8)?1.f:0.f);
 f(0x1112c,0.f);f(0x11130,0.f);f(0x11134,.6f);f(0x11138,.8f);
 for(unsigned row=0;row<3;++row){m[0x8000+row*16+4]=4;m[0x8000+row*16+8]=0xa000+row*16;
 for(unsigned col=0;col<4;++col){auto p=0xb000+(row*4+col)*0x200;m[0xa000+row*16+col*4]=p;m[p+0x54]=1;m[p]=0x6F93EBC4;m[p+0x94]=1;
 f(p+0x44,.06f-float(row)*.015f);f(p+0x48,.6f+float(col)*.04f);f(p+0x4c,.07f-float(row)*.015f);f(p+0x50,.63f+float(col)*.04f);
 for(unsigned o=0x168;o<=0x190;o+=4)m[p+o]=o==0x168?row*4+col:0;
 // Pinned original CCommandButton +190 -> CCommandButtonData; first six
 // words hold RTTI, ability, primary/secondary orders and their flags.
 auto data=0x50000+(row*4+col)*0x700;m[p+0x190]=data;
 m[data]=0x6F93C8A4;m[data+4]=0;m[data+8]=0xD0012+row*4+col;
 m[data+0x28]=0;
 const char title[]="Train Peasant";
 for(unsigned i=0;i<sizeof(title);i+=4){uint32_t word=0;for(unsigned j=0;j<4&&i+j<sizeof(title);++j)word|=uint32_t(uint8_t(title[i+j]))<<(j*8);m[data+0x2c+i]=word;}
 m[data+0x58c]=75;m[data+0x590]=20;m[data+0x594]=0;m[data+0x598]=1;
 m[data+12]=0xD0142;m[data+16]=6;m[data+20]=0;
 }}
}
