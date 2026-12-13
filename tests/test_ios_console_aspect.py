#!/usr/bin/env python3
"""Check the pinned console anchor format and centered 4:3 canvas."""
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
out = root / 'build/ios-hud-aspect/console-geometry'
out.mkdir(parents=True, exist_ok=True)
source = out / 'test.cpp'
source.write_text(r'''
#include "ConsoleAspect.h"
#include <cstdio>
#include <cstdlib>
#include <map>

using namespace refrozen::ios::hud;

void check(bool value,const char* message){
 if(!value){std::fprintf(stderr,"FAIL %s\n",message);std::exit(1);}
}
int main(){
 std::map<uint32_t,uint32_t> words{
  {0x2008,0x7000},{0x7000,0x6f97076c},{0x7004,0x3000},
  {0x3008,0x7100},{0x7100,0x6f97076c},{0x7104,0x4000},
  {0x300c,0x7200},{0x7200,0x6f97076c},{0x7204,0x2000},
  {0x5008,0x7300},{0x7300,0x6f970758},{0x7304,0x4000},
 };
 auto read=[&](uint32_t p,uint32_t& value){
  auto it=words.find(p);
  if(it==words.end())return false;
  value=it->second;return true;
 };
 check(descendsFromConsole(read,0x2000,0x4000),"nested relative anchors reach console including cyclic siblings");
 check(!descendsFromConsole(read,0x2000,0x9000),"anchor cycle terminates without matching unrelated frame");
 check(!descendsFromConsole(read,0x5000,0x4000),"absolute point payload is not a parent");
 check(!descendsFromConsole(read,0xfffffff0,0x4000),"invalid layout does not wrap addresses");
 const float k=1760.f/2868;
 const float left=consoleAnchorX(0,0,k,true);
 const float right=.8f+consoleAnchorX(0,8,k,true);
 check(std::abs((right-left)*2868/.8f-1760)<.001f,"wide console has 1760 px canvas");
 check(std::abs((right+left)*.5f-.4f)<.00001f,"console remains centered");
 check(std::abs(consoleAnchorX(.08f,0,k,false)*2868/.8f-176)<.001f,
       "nested command offset scales without a second inset");
 check(consoleAnchorX(.08f,2,1,true)==.08f,"four-by-three preserves original offset");
}
''')
binary = out / 'test'
subprocess.run(['xcrun', 'clang++', '-std=c++20', '-O2', '-Wall', '-Wextra',
                '-Werror', '-fsanitize=address,undefined', '-I' + str(root / 'platform/ios/game'),
                str(source), '-o', str(binary)], check=True, timeout=45)
subprocess.run([sys.executable, '-I', str(root / 'scripts/ios/run_bounded.py'),
                '--seconds', '10', '--threads', '8', str(binary)], check=True, timeout=15)
