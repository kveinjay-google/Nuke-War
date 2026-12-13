#!/usr/bin/env python3
"""Independent displayed-time vectors, not a simulated GPU benchmark."""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
metal = Path(os.environ.get('REFROZEN_METAL_SOURCE', ROOT/'tools/ios-media/.sources/SDL3-3.4.18/src/gpu/metal'))
out = ROOT/'build/ios-performance-plan/presented-timing-test'
out.mkdir(parents=True, exist_ok=True)
fixture = r'''
#include "SDL_nukewar_presented.h"
#include <stdio.h>
#include <stdlib.h>
void check(bool b,const char*s){if(!b){fprintf(stderr,"FAIL %s\n",s);exit(1);}}
int main(void){
 NWPresented t={0}; NWPresentedWindow w={0};
 NWPresentedAdd(&t,false,0,1.0);
 check(t.count==0&&!t.havePrevious,"disabled has no state");
 NWPresentedAdd(&t,true,0,1.0);
 NWPresentedAdd(&t,true,3,1.060);
 NWPresentedAdd(&t,true,1,1.010);
 NWPresentedAdd(&t,true,4,1.100);
 NWPresentedAdd(&t,true,2,1.030);
 check(NWPresentedFlush(&t,&w),"out of order callbacks sorted");
 check(w.intervals==4&&fabs(w.durationMs-100)<1e-8,"four independent intervals total 100ms");
 check(fabs(1000*w.intervals/w.durationMs-40)<1e-8,"display throughput uses elapsed time");
 check(w.histogram[40]==1&&w.histogram[80]==1&&w.histogram[120]==1&&w.histogram[160]==1,"quarter ms histogram upper bounds");
 check(w.gt33==1&&w.gt50==0&&w.gt100==0,"long interval thresholds");
 check(t.count==0&&t.havePrevious,"flush bounded and keeps boundary");
 NWPresentedAdd(&t,true,5,0.0); // Metal's skipped/not-presented result.
 NWPresentedAdd(&t,true,6,1.120);
 check(NWPresentedFlush(&t,&w)&&w.intervals==1&&fabs(w.durationMs-20)<1e-8&&w.skipped==1,"skipped callback is not a displayed frame");
 NWPresentedAdd(&t,true,7,1.140); NWPresentedAdd(&t,true,7,1.150);
 check(!NWPresentedFlush(&t,&w)&&w.invalid>0&&!t.havePrevious,"duplicate id invalidates window");
 NWPresentedAdd(&t,true,8,2.0); NWPresentedAdd(&t,true,9,2.0);
 check(!NWPresentedFlush(&t,&w)&&w.invalid>0,"duplicate time rejected");
 NWPresentedAdd(&t,true,10,NAN); NWPresentedAdd(&t,true,11,INFINITY);
 check(!NWPresentedFlush(&t,&w)&&w.invalid==2,"nonfinite time rejected");
 NWPresentedAdd(&t,true,12,2.0); check(NWPresentedFlush(&t,&w),"valid priming window");
 NWPresentedAdd(&t,true,11,1.9);
 check(!NWPresentedFlush(&t,&w)&&!t.havePrevious,"late previous-window callback rejects continuity");
 NWPresented a={0},b={0};
 NWPresentedAdd(&a,true,0,4);NWPresentedAdd(&b,true,0,1);
 check(NWPresentedFlush(&a,&w)&&NWPresentedFlush(&b,&w),"layer-local drawable ids");
 for(unsigned i=0;i<NW_PRESENTED_CAPACITY+1;++i)NWPresentedAdd(&t,true,i,3.+i*.001);
 check(t.count==NW_PRESENTED_CAPACITY&&sizeof(t)<65536,"fixed storage bound");
 check(!NWPresentedFlush(&t,&w)&&w.overflow==1&&w.intervals==0,"overflow is missing data not success");
 NWPresentedAdd(&t,true,0,10);NWPresentedAdd(&t,true,1,10.2);
 check(NWPresentedFlush(&t,&w)&&w.histogram[NW_PRESENTED_BINS-1]==1&&w.gt100==1,"long frames preserved in overflow bin");
 puts("PASS actual presented timestamp vectors");
}
'''
(out/'fixture.c').write_text(fixture)
def run(seconds, threads, command):
    subprocess.run([sys.executable, '-I', ROOT/'scripts/ios/run_bounded.py', '--seconds', str(seconds),
                    '--threads', str(threads), *command], check=True, timeout=seconds+10)
run(45, 16, ['xcrun', 'clang', '-std=c11', '-O2', '-Wall', '-Wextra', '-Werror',
             '-fsanitize=address,undefined', '-fno-sanitize-recover=all', '-I'+str(metal),
             out/'fixture.c', '-o', out/'test'])
run(10, 8, [out/'test'])
