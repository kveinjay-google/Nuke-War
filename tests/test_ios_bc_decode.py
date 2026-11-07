#!/usr/bin/env python3
"""Hand-computed S3TC/DXT vectors, CPU only; no GPU/device acceptance."""
from pathlib import Path
import os,subprocess,sys
TREE=Path(__file__).resolve().parents[1]
ROOT=Path(os.environ.get('REFROZEN_ROOT',TREE))
runtime=Path(os.environ.get('REFROZEN_X86RECOMP',ROOT/'tools/x86recomp'))
header=runtime/'src/runtime/gfx/bc_decode.h'
if not header.exists():print('FAIL BC decoder present');raise SystemExit(1)
out=ROOT/'build/bc-decode-tests';out.mkdir(parents=True,exist_ok=True)
code=r'''
#include "runtime/gfx/bc_decode.h"
#include <array>
#include <cstdio>
#include <cstdlib>
using recomp::gfx::DecodeBC;
static void check(bool ok,const char* name){if(!ok){fprintf(stderr,"FAIL %s\n",name);exit(1);}}
int main(){
 std::array<unsigned char,48> blocks{};std::array<uint32_t,40> dst{};
 // BC1 endpoints red F800 and blue001F, selectors 0,1,2,3 repeated.
 blocks[0]=0;blocks[1]=0xf8;blocks[2]=0x1f;blocks[3]=0;
 for(int i=4;i<8;i++)blocks[i]=0xe4;
 check(DecodeBC(1,4,4,blocks.data(),8,dst.data(),dst.size()),"BC1 decode");
 check(dst[0]==0xffff0000&&dst[1]==0xff0000ff&&dst[2]==0xffaa0055&&dst[3]==0xff5500aa,"BC1 four colors");
 // Reversed endpoints use midpoint and transparent black.
 blocks[0]=0x1f;blocks[1]=0;blocks[2]=0;blocks[3]=0xf8;
 check(DecodeBC(1,4,4,blocks.data(),8,dst.data(),dst.size())&&dst[2]==0xff7f007f&&dst[3]==0,"BC1 transparency");
 // BC2 forces four-color interpolation despite reversed endpoints.
 std::copy_n(blocks.data(),8,blocks.data()+8);
 for(int i=0;i<8;i++)blocks[i]=0x80;
 check(DecodeBC(2,4,4,blocks.data(),16,dst.data(),dst.size()),"BC2 decode");
 check(dst[0]==0x000000ff&&dst[1]==0x88ff0000&&dst[2]==0x005500aa&&dst[3]==0x88aa0055,"BC2 explicit alpha and forced colors");
 // BC3 alpha endpoints 70,0 -> 60,50,40,30,20,10; indices2,3,4,5,6,7,0,1.
 blocks[0]=70;blocks[1]=0;uint64_t bits=0;for(int i=0;i<16;i++)bits|=uint64_t((i+2)%8)<<(3*i);
 for(int i=0;i<6;i++)blocks[2+i]=bits>>(8*i);
 check(DecodeBC(3,4,4,blocks.data(),16,dst.data(),dst.size()),"BC3 decode");
 for(int i=0;i<8;i++){unsigned expected[]={60,50,40,30,20,10,70,0};check((dst[i]>>24)==expected[i],"BC3 seven-step alpha");}
 blocks[0]=0;blocks[1]=50;
 check(DecodeBC(3,4,4,blocks.data(),16,dst.data(),dst.size()),"BC3 inverse decode");
 for(int i=0;i<8;i++){unsigned expected[]={10,20,30,40,0,255,0,50};check((dst[i]>>24)==expected[i],"BC3 five-step alpha");}
 // 5x5: four BC1 blocks, padded block rows; only valid edge pixels written.
 blocks.fill(0);for(int offset:{0,8,24,32}){blocks[offset]=0;blocks[offset+1]=0xf8;}
 dst.fill(0x12345678);
 check(DecodeBC(1,5,5,blocks.data(),24,dst.data(),25),"BC odd extent and pitch");
 for(int i=0;i<25;i++)check(dst[i]==0xffff0000,"BC edge pixels");
 check(dst[25]==0x12345678,"BC destination guard");
 auto before=dst;
 check(!DecodeBC(1,5,5,blocks.data(),15,dst.data(),25)&&dst==before,"BC short pitch rejected");
 check(!DecodeBC(1,5,5,blocks.data(),24,dst.data(),24)&&dst==before,"BC short output rejected");
 check(!DecodeBC(0,4,4,blocks.data(),8,dst.data(),40)&&!DecodeBC(4,4,4,blocks.data(),8,dst.data(),40),"BC invalid format");
 check(!DecodeBC(1,-1,4,blocks.data(),8,dst.data(),40)&&!DecodeBC(1,0,4,blocks.data(),8,dst.data(),40),"BC invalid dimensions");
 check(!DecodeBC(1,4,4,nullptr,8,dst.data(),40)&&!DecodeBC(1,4,4,blocks.data(),8,nullptr,40),"BC null buffers");
 puts("PASS BC1/2/3 hand-computed vectors and bounds");
}
'''
path=out/'decode.cpp';path.write_text(code)
subprocess.run(['xcrun','clang++','-std=c++20','-O2','-flto','-Wall','-Wextra','-Werror','-I'+str(runtime/'src'),str(path),'-o',str(out/'decode')],check=True,timeout=30)
subprocess.run([sys.executable,'-I',str(ROOT/'scripts/ios/run_bounded.py'),'--seconds','10','--threads','8',str(out/'decode')],check=True,timeout=15)
