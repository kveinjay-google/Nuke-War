#!/usr/bin/env python3
"""Completed-command timestamp vectors; does not simulate a GPU benchmark."""
import os
from pathlib import Path
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]
metal=Path(os.environ.get('REFROZEN_METAL_SOURCE',ROOT/'tools/ios-media/.sources/SDL3-3.4.18/src/gpu/metal'))
out=ROOT/'build/ios-performance-plan/metal-timing-test';out.mkdir(parents=True,exist_ok=True)
fixture=r'''
#include "SDL_nukewar_timing.h"
#include <stdio.h>
#include <stdlib.h>
void check(bool b,const char*s){if(!b){fprintf(stderr,"FAIL %s\n",s);exit(1);}}
int main(void){
 NWMetalTiming t={0};NWMetalTimingWindow w={0};
 check(!NWMetalTimingRecord(&t,false,true,false,100,9,1,2,false,&w)&&!t.started,"disabled stays empty");
 check(!NWMetalTimingRecord(&t,true,false,false,100,9,1,2,false,&w)&&!t.started,"unfinished ignored without waiting");
 check(!NWMetalTimingRecord(&t,true,true,true,100,9,1,2,false,&w)&&!t.started,"cancelled ignored");
 check(!NWMetalTimingRecord(&t,true,true,false,100,10,1,1.001,false,&w),"first completion starts window");
 check(!NWMetalTimingRecord(&t,true,true,false,4999999999,11,2,2.002,true,&w),"all no-wait completions included");
 check(NWMetalTimingRecord(&t,true,true,false,5000000100,12,0,0,false,&w),"five-second completion window");
 check(w.firstFrame==10&&w.lastFrame==12&&w.completed==3&&w.valid==2&&w.invalid==1&&w.present==1,"completion frame and validity attribution");
 check(fabs(w.gpuMs-3.)<.000001&&w.end-w.start==5000000000ull,"GPU timestamp units");
 check(!NWMetalTimingRecord(&t,true,true,false,5000000200,13,NAN,2,false,&w),"NaN rejected");
 check(NWMetalTimingRecord(&t,true,true,false,10000000100,14,3,2,false,&w),"next completion window");
 check(w.completed==2&&w.valid==0&&w.invalid==2&&w.gpuMs==0&&w.firstFrame==13&&w.lastFrame==14,"invalid never becomes zero GPU success");
 check(t.window.completed==0,"reported counters reset");puts("PASS completed Metal timestamp aggregation");
}
'''
(out/'fixture.c').write_text(fixture)
def run(seconds,threads,args):
 subprocess.run([sys.executable,'-I',ROOT/'scripts/ios/run_bounded.py','--seconds',str(seconds),'--threads',str(threads),*args],check=True,timeout=seconds+10)
run(45,16,['xcrun','clang','-std=c11','-O2','-Wall','-Wextra','-Werror','-fsanitize=address,undefined','-fno-sanitize-recover=all','-I'+str(metal),out/'fixture.c','-o',out/'test'])
run(10,8,[out/'test'])
